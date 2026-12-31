"""Local read-only Agile DataOps dashboard: FastAPI, escaped HTML, SVG and CSV."""
from csv import DictWriter
from html import escape
from io import StringIO
from typing import Annotated, Literal
from urllib.parse import urlencode

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, Response

from src.model import ROOT, load_data, sprint_metrics, sprint_series, ops_metrics, triage, blocker_metrics, backlog_status
from src.quiz import load_questions, score
from src.visual import chart

app = FastAPI(title="Agile DataOps Command Center", docs_url=None, redoc_url=None, openapi_url=None)
CLASSES = ["FALHA", "ATRASO", "CANCELAMENTO"]
STATES = ["Done", "Reordenar", "Backlog"]
Sprint = Literal["S1", "S2", "S3"]
Group = Literal["Fundamentos", "Cenários"]
CSS = """*{box-sizing:border-box}body{margin:0;background:#F4F7FA;color:#172D47;font:15px system-ui,sans-serif}
header{background:#142D47;color:white;padding:25px 4%}main{max-width:1400px;margin:auto;padding:20px 4% 50px}
h1{margin:0;font-size:30px}h2{color:#142D47;margin-top:28px}h3{color:#142D47}p,small{line-height:1.55}
nav{display:flex;gap:16px;flex-wrap:wrap;margin:12px 0}a{color:#087E89}header a{color:white}
.filters,.section,.card{background:white;border:1px solid #DCE5EC;border-radius:12px;padding:18px;margin:12px 0}
.filters{display:flex;flex-wrap:wrap;gap:20px;align-items:center}fieldset{border:0;margin:0;padding:0}
legend{font-weight:600}label{display:inline-block;margin-right:10px}select,button{font:inherit;padding:9px;border:1px solid #A7B6C6;border-radius:7px}
button,.button{background:#087E89;color:white;border:0;font-weight:600;padding:10px 15px;border-radius:7px;text-decoration:none}
.cards,.charts{display:grid;grid-template-columns:repeat(auto-fit,minmax(215px,1fr));gap:12px}.charts{grid-template-columns:repeat(auto-fit,minmax(390px,1fr))}
.card{margin:0}.card strong{color:#087E89;font-size:26px;display:block}svg{width:100%;height:auto}
.scroll{overflow:auto}table{width:100%;border-collapse:collapse;font-size:13px}th,td{text-align:left;padding:8px;border-bottom:1px solid #E5EDF2}
th{background:#EAF2F5}tr:nth-child(even){background:#F8FAFC}.good{color:#087E89}.notice{padding:12px;border-left:4px solid #CC9146;background:#FFF6E9}
.quiz{margin:15px 0} .quiz label{display:block;padding:5px} @media(max-width:640px){.charts{grid-template-columns:1fr}}
"""


@app.middleware("http")
async def secure_headers(request, call_next):
    response = await call_next(request)
    response.headers["Content-Security-Policy"] = "default-src 'none'; style-src 'unsafe-inline'; img-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    return response


def pct(value):
    return "N/D" if value is None else f"{value:.2f}%"


def choices(values, allowed):
    if any(v not in [*allowed, ""] for v in values):
        raise HTTPException(422, "Filtro inválido")
    return [v for v in allowed if v in values]


def cards(values):
    return '<div class="cards">' + "".join(f'<div class="card"><small>{escape(label)}</small><strong>{escape(str(value))}</strong></div>' for label, value in values) + "</div>"


def table(rows, columns):
    if not rows:
        return '<p class="notice">Nenhum registro para este filtro.</p>'
    headers = "".join(f"<th>{escape(label)}</th>" for _, label in columns)
    body = "".join("<tr>" + "".join(f"<td>{escape(str(row.get(key, '') if row.get(key) is not None else 'N/D'))}</td>" for key, _ in columns) + "</tr>" for row in rows)
    return f'<div class="scroll"><table><thead><tr>{headers}</tr></thead><tbody>{body}</tbody></table></div>'


def select(name, values, selected):
    return f'<select name="{name}">' + "".join(f'<option value="{escape(value)}"{" selected" if value == selected else ""}>{escape(value)}</option>' for value in values) + "</select>"


def checkboxes(name, allowed, selected):
    hidden = f'<input type="hidden" name="{name}" value="">'
    return hidden + "".join(f'<label><input type="checkbox" name="{name}" value="{escape(value)}"{" checked" if value in selected else ""}> {escape(value)}</label>' for value in allowed)


def quiz_html(group, sprint, result=None, error=None):
    questions = load_questions(group)
    out = ['<section class="section" id="quiz"><h2>Prática PSM I — Simulados autorais</h2><p>Estudo independente. Não contém questões oficiais nem concede credencial PSM I.</p>',
           f'<form action="/#quiz"><input type="hidden" name="sprint" value="{sprint}">{select("group", ["Fundamentos", "Cenários"], group)} <button>Selecionar simulado</button></form>',
           f'<form method="post" action="/quiz#quiz"><input type="hidden" name="group" value="{group}"><input type="hidden" name="sprint" value="{sprint}">']
    if error:
        out.append(f'<p class="notice">{escape(error)}</p>')
    for q in questions:
        out.append(f'<fieldset class="quiz"><legend>{escape(q["id"])} · {escape(q["prompt"])}</legend>')
        for i, option in enumerate(q["options"]):
            checked = " checked" if result is not None and result[q["id"]] == i else ""
            out.append(f'<label><input type="radio" name="{escape(q["id"])}" value="{i}"{checked}> {escape(option)}</label>')
        out.append("</fieldset>")
    out.append("<button>Corrigir simulado</button></form>")
    if result is not None:
        out.append(f'<h3 class="good">Resultado de prática: {score(questions, result)}/{len(questions)}</h3>')
        for q in questions:
            mark = "✓" if result[q["id"]] == q["answer"] else "✗"
            out.append(f'<p>{mark} {escape(q["id"])} — {escape(q["explanation"])}</p>')
    return "".join(out) + "</section>"


def page(sprint, group, classifications, states, result=None, error=None):
    d = load_data()
    s = next(v for v in d["sprints"] if v["id"] == sprint)
    m = sprint_metrics(d, sprint)
    series = sprint_series(d, sprint)
    runs = [r for r in d["runs"] if r["sprint"] == sprint]
    o = ops_metrics(runs)
    b = blocker_metrics(d, sprint)
    cycle = m["cycle_time_mean_days"]
    trends = [sprint_metrics(d, v["id"]) for v in d["sprints"]]
    jobs = [{"pipeline": name, **ops_metrics([r for r in runs if r["pipeline"] == name])} for name in sorted({r["pipeline"] for r in runs})]
    queue = [r for r in triage(runs) if r["classification"] in classifications]
    backlog = [r for r in backlog_status(d) if r["state"] in states]
    export = escape("/triage.csv?" + urlencode([("sprint", sprint), *[("classification", v) for v in ["", *classifications]]]))
    parts = [f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Agile DataOps Command Center</title><style>{CSS}</style></head><body>',
             '<header><h1>Agile DataOps Command Center</h1><p>Portfólio DIO · Scrum Master Certification · Dados fictícios · V2</p><nav><a href="#delivery">Entrega ágil</a><a href="#ops">Operações &amp; triagem</a><a href="#backlog">Backlog do produto</a><a href="#quiz">Prática PSM I</a></nav></header><main>',
             f'<form class="filters" action="/"><input type="hidden" name="group" value="{group}"><label>Sprint {select("sprint", ["S1", "S2", "S3"], sprint)}</label><fieldset><legend>Classificação da triagem</legend>{checkboxes("classification", CLASSES, classifications)}</fieldset><fieldset><legend>Estado do backlog</legend>{checkboxes("state", STATES, states)}</fieldset><button>Aplicar filtros</button></form>',
             f'<section class="section" id="delivery"><h2>Entrega ágil · {escape(s["name"])}</h2><p>{escape(s["goal"])}</p><p class="good">{escape(s["goal_result"])}</p>',
             cards([("Pontos concluídos", m["completed_points"]), ("Escopo final (pontos)", m["scope_points"]), ("Entrega do plano inicial", pct(m["planned_completion_pct"])), ("Itens concluídos", m["throughput"]), ("Cycle time médio (dias úteis)", cycle if cycle is not None else "N/D")]),
             '<div class="charts">',
             chart("Burndown", series, "day", [("remaining", "Restante"), ("ideal_remaining", "Referência inicial")]),
             chart("Burnup", series, "day", [("scope", "Escopo"), ("done", "Concluído")]),
             chart("Pontos por Sprint", trends, "sprint", [("initial_points", "Plano inicial"), ("completed_points", "Concluído")], "bar"),
             chart("WIP diário", series, "day", [("wip", "Trabalho em progresso")]), '</div>',
             '<p>A linha ideal usa apenas o plano inicial; mudanças de escopo ficam visíveis no burnup. Story points não são meta individual.</p>',
             f'<h3>Impedimentos</h3><p>{b["open"]} em aberto ao final · {b["item_days_blocked"]} item-dias bloqueados</p>',
             table([r for r in d["blockers"] if r["sprint"] == sprint], [("item", "PBI"), ("description", "Impedimento"), ("action", "Ação"), ("start_day", "Início"), ("end_day", "Fim")]), "</section>",
             '<section class="section" id="ops"><h2>Operações &amp; triagem</h2>',
             cards([("Execuções", o["runs"]), ("Sucesso", pct(o["success_pct"])), ("Cumprimento SLA", pct(o["sla_pct"])), ("Cancelamentos", o["cancelled"])]),
             '<p>Sucesso e SLA excluem cancelamentos; falhas contam como não atendimento de SLA.</p>',
             chart("SLA por pipeline", jobs, "pipeline", [("sla_pct", "SLA %")], "bar", 100),
             table(queue, [("run_id", "Execução"), ("pipeline", "Pipeline"), ("classification", "Classificação"), ("severity", "Severidade"), ("recommendation", "Recomendação"), ("mode", "Modo")]),
             f'<p><a class="button" href="{export}">Exportar triagem (CSV)</a></p><p class="notice">Dry-run: recomendações apenas. Não acessa ou executa pipelines reais.</p></section>',
             '<section class="section" id="backlog"><h2>Product Backlog</h2><p>Product Goal: criar um centro de controle local que permita inspecionar entregas e riscos de execução com dados confiáveis.</p>',
             table(backlog, [("id", "PBI"), ("title", "Título"), ("priority", "Prioridade"), ("points", "Pontos"), ("state", "Estado"), ("story", "História"), ("acceptance", "Aceite")]),
             f'<h3>Sprint Backlog · {sprint}</h3>', table([r for r in d["allocations"] if r["sprint"] == sprint], [("item", "PBI"), ("added_day", "Adição"), ("start_day", "Início"), ("done_day", "Conclusão")]),
             '<p>Dia 0: planejamento ou não concluído nesta Sprint (coluna respectiva).</p><p><a class="button" href="/azure-boards.csv">CSV de importação Azure Boards</a></p></section>',
             quiz_html(group, sprint, result, error), '</main></body></html>']
    return "".join(parts)


@app.get("/", response_class=HTMLResponse)
def home(sprint: Sprint = "S1", group: Group = "Fundamentos",
         classification: Annotated[list[str], Query()] = CLASSES, state: Annotated[list[str], Query()] = STATES):
    return page(sprint, group, choices(classification, CLASSES), choices(state, STATES))


@app.post("/quiz", response_class=HTMLResponse)
async def submit_quiz(request: Request):
    form = await request.form(max_fields=32, max_files=0)
    sprint, group = form.get("sprint"), form.get("group")
    if sprint not in ["S1", "S2", "S3"] or group not in ["Fundamentos", "Cenários"]:
        raise HTTPException(422, "Simulado inválido")
    questions = load_questions(group)
    if any(len(form.getlist(q["id"])) != 1 or form.get(q["id"]) not in {"0", "1", "2", "3"} for q in questions):
        return page(sprint, group, CLASSES, STATES, error="Responda todas as questões com opções válidas.")
    result = {q["id"]: int(form[q["id"]]) for q in questions}
    return page(sprint, group, CLASSES, STATES, result=result)


@app.get("/triage.csv")
def export_triage(sprint: Sprint = "S1", classification: Annotated[list[str], Query()] = CLASSES):
    selected = choices(classification, CLASSES)
    rows = [r for r in triage(load_data()["runs"]) if r["sprint"] == sprint and r["classification"] in selected]
    fields = ["run_id", "sprint", "day", "pipeline", "status", "duration_min", "sla_min", "error_class", "classification", "severity", "recommendation", "mode"]
    output = StringIO()
    writer = DictWriter(output, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
    return Response(output.getvalue(), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=triage.csv"})


@app.get("/azure-boards.csv")
def export_azure():
    return Response((ROOT / "templates/azure-boards-import.csv").read_bytes(), media_type="text/csv",
                    headers={"Content-Disposition": "attachment; filename=azure-boards-import.csv"})
