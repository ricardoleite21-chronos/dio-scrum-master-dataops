"""Read-only Agile DataOps dashboard and original practice assessments."""
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

import pandas as pd
import streamlit as st
from src.model import load_data, sprint_metrics, sprint_series, ops_metrics, triage, blocker_metrics, backlog_status
from src.quiz import load_questions, score

st.set_page_config(page_title="Agile DataOps Command Center",page_icon="📊",layout="wide")
st.title("Agile DataOps Command Center")
st.caption("Portfólio DIO · Scrum Master Certification · Simulação de projeto e dados fictícios")
d=load_data()
tabs=st.tabs(["Entrega ágil","Operações & triagem","Backlog do produto","Prática PSM I"])
with st.sidebar:
    st.header("Escopo da análise")
    sprint_id=st.selectbox("Sprint", [s["id"] for s in d["sprints"]],
                           format_func=lambda x: next(f"{s['id']} · {s['name']}" for s in d["sprints"] if s["id"]==x))
    st.caption("Dias úteis relativos (1–10). Sem integração corporativa ou ações remotas.")
sprint=next(s for s in d["sprints"] if s["id"]==sprint_id)
m=sprint_metrics(d,sprint_id)
series=pd.DataFrame(sprint_series(d,sprint_id)).set_index("day")
runs=[r for r in d["runs"] if r["sprint"]==sprint_id]

def pct(value):
    return "N/D" if value is None else f"{value:.2f}%"

with tabs[0]:
    st.subheader(sprint["name"])
    st.write(sprint["goal"])
    st.success(sprint["goal_result"])
    cols=st.columns(4)
    cols[0].metric("Pontos concluídos",m["completed_points"])
    cols[1].metric("Escopo final (pontos)",m["scope_points"])
    cols[2].metric("Entrega do plano inicial",pct(m["planned_completion_pct"]))
    cols[3].metric("Itens concluídos",m["throughput"])
    c1,c2=st.columns(2)
    with c1:
        st.subheader("Burndown")
        st.line_chart(series[["remaining","ideal_remaining"]].rename(columns={"remaining":"Restante","ideal_remaining":"Referência inicial"}),color=["#007C83","#99AABA"])
    with c2:
        st.subheader("Burnup")
        st.line_chart(series[["scope","done"]].rename(columns={"scope":"Escopo","done":"Concluído"}),color=["#8197AC","#007C83"])
    st.caption("A linha ideal usa apenas o plano inicial; mudanças de escopo ficam visíveis no burnup.")
    c1,c2=st.columns(2)
    with c1:
        st.subheader("Pontos por Sprint")
        trends=pd.DataFrame([sprint_metrics(d,s["id"]) for s in d["sprints"]]).set_index("sprint")
        st.bar_chart(trends[["initial_points","completed_points"]].rename(columns={"initial_points":"Plano inicial","completed_points":"Concluído"}),color=["#A7B6C6","#007C83"],stack=False)
    with c2:
        st.subheader("WIP diário")
        st.line_chart(series[["wip"]],color="#C78334")
        st.metric("Cycle time médio (dias úteis)",m["cycle_time_mean_days"] if m["cycle_time_mean_days"] is not None else "N/D")
    b=blocker_metrics(d,sprint_id)
    st.subheader("Impedimentos")
    st.write(f"{b['open']} em aberto ao final · {b['item_days_blocked']} item-dias bloqueados")
    st.dataframe(pd.DataFrame([x for x in d["blockers"] if x["sprint"]==sprint_id]),hide_index=True)
    st.caption("Indicadores são complementares, não exigências do Scrum ou metas individuais.")

with tabs[1]:
    st.subheader("Saúde dos pipelines")
    o=ops_metrics(runs)
    cols=st.columns(4)
    cols[0].metric("Execuções",o["runs"])
    cols[1].metric("Sucesso",pct(o["success_pct"]))
    cols[2].metric("Cumprimento SLA",pct(o["sla_pct"]))
    cols[3].metric("Cancelamentos",o["cancelled"])
    st.caption("Sucesso e SLA excluem cancelamentos. Falhas contam como não atendimento de SLA; atraso é execução concluída após o limite.")
    jobs=pd.DataFrame([{**ops_metrics([r for r in runs if r["pipeline"]==name]),"pipeline":name} for name in sorted({r["pipeline"] for r in runs})])
    st.bar_chart(jobs.set_index("pipeline")[["sla_pct"]],color="#007C83")
    selected=st.multiselect("Classificação da triagem",["FALHA","ATRASO","CANCELAMENTO"],default=["FALHA","ATRASO","CANCELAMENTO"])
    queue=pd.DataFrame([r for r in triage(runs) if r["classification"] in selected])
    st.dataframe(queue,hide_index=True)
    st.download_button("Exportar triagem (CSV)",queue.to_csv(index=False).encode("utf-8"),"triage.csv","text/csv")
    st.info("Dry-run: recomendações apenas. Não reexecuta, cancela, repara ou acessa pipelines reais.")

with tabs[2]:
    st.subheader("Product Backlog")
    st.write("Product Goal: criar um centro de controle local que permita inspecionar entregas e riscos de execução com dados confiáveis.")
    current=backlog_status(d)
    filter_state=st.multiselect("Estado no fechamento do cenário",["Done","Reordenar","Backlog"],default=["Done","Reordenar","Backlog"])
    st.dataframe(pd.DataFrame([i for i in current if i["state"] in filter_state]),hide_index=True)
    rows=[a for a in d["allocations"] if a["sprint"]==sprint_id]
    st.subheader(f"Sprint Backlog · {sprint_id}")
    st.caption("Dia 0 = planejamento. Dia 0 na conclusão = não concluído nesta Sprint.")
    st.dataframe(pd.DataFrame(rows),hide_index=True)
    path=ROOT/"templates/azure-boards-import.csv"
    if path.exists():
        st.download_button("CSV de importação Azure Boards",path.read_bytes(),"azure-boards-import.csv","text/csv")

with tabs[3]:
    st.subheader("Simulados autorais")
    st.caption("Estudo independente. Não contém questões oficiais da DIO ou Scrum.org e não concede credencial PSM I.")
    group=st.selectbox("Simulado",["Fundamentos","Cenários"])
    questions=load_questions(group)
    answers={}
    with st.form("practice_"+group):
        for q in questions:
            answers[q["id"]]=st.radio(q["id"]+" · "+q["prompt"],list(range(len(q["options"]))),
                                       format_func=lambda i,q=q:q["options"][i],key=q["id"],index=None)
        submitted=st.form_submit_button("Corrigir simulado")
    if submitted:
        if any(a is None for a in answers.values()):
            st.warning("Responda todas as questões.")
        else:
            correct=score(questions,answers)
            st.metric("Resultado de prática",f"{correct}/{len(questions)}")
            for q in questions:
                st.write(("✓ " if answers[q["id"]]==q["answer"] else "✗ ")+q["id"]+" — "+q["explanation"])
