"""Generate deterministic fictional sprint and operational data, no third-party data."""
import csv
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

SPRINTS = [
    {"id": "S1", "name": "Base observável", "start": 1, "end": 10,
     "goal": "Disponibilizar dados validados e indicadores básicos de execução.",
     "goal_result": "Atingido: ingestão, validação e KPIs disponíveis; detalhamento de alertas reordenado."},
    {"id": "S2", "name": "Triagem acionável", "start": 11, "end": 20,
     "goal": "Identificar violações de SLA e oferecer triagem segura sem acionamento real.",
     "goal_result": "Atingido: triagem e alertas dry-run; ajuste não planejado de cancelamentos incorporado."},
    {"id": "S3", "name": "Visibilidade gerencial", "start": 21, "end": 30,
     "goal": "Entregar painel gerencial, exportação e trilha de qualidade reproduzível.",
     "goal_result": "Atingido: painel, exportação e testes; exportação avançada permanece no backlog."},
]
# ID, title, story, acceptance, effort, priority, component
ITEMS = [
    ("P01","Ingestão de execuções","Como analista, quero carregar eventos para monitorar pipelines.","CSV determinístico, IDs exclusivos e esquema validado.",5,1,"Ingestão"),
    ("P02","Validação de qualidade","Como engenheiro, quero evitar registros inválidos.","Rejeitar status, SLA, duração e duplicidade inválidos.",3,2,"Qualidade"),
    ("P03","Indicadores de operação","Como gestor, quero visualizar volume e cumprimento de SLA.","Separar cancelamentos e calcular sucesso e SLA sobre execuções elegíveis.",5,3,"Operação"),
    ("P04","Classificação de ocorrências","Como analista, quero distinguir falhas, atrasos e cancelamentos.","Classificar cada execução sem acionar serviços externos.",5,4,"Operação"),
    ("P05","Fila de triagem dry-run","Como analista, quero priorizar ocorrências sem executar reparos.","Gerar recomendações somente leitura, classificadas por severidade.",5,5,"Operação"),
    ("P06","Métricas de fluxo","Como Scrum Team, queremos inspecionar a entrega.","Velocity, throughput, cycle time e WIP calculados respeitando carry-over.",3,6,"Gestão"),
    ("P07","Trilha de impedimentos","Como Scrum Master, quero visualizar bloqueios.","Relacionar impedimentos a PBIs e contabilizar duração.",5,7,"Gestão"),
    ("P08","Tratamento de cancelamentos","Como gestor, quero evitar classificar cancelamento como falha.","Cancelamentos excluídos do denominador de sucesso e SLA.",3,8,"Qualidade"),
    ("P09","Dashboard de Sprints","Como stakeholder, quero inspecionar evolução e objetivos.","Filtros por Sprint, burndown, burnup, velocidade e indicadores.",5,9,"Gestão"),
    ("P10","Exportar itens para Azure Boards","Como PO, quero importar backlog no processo Scrum.","CSV Work Item Type, Title, Description e Acceptance Criteria sem IDs.",3,10,"Gestão"),
    ("P11","Testes automatizados","Como engenheiro, quero garantir regressão dos indicadores.","Testes dos casos com carry-over, cancelamentos, nulos e integridade.",5,11,"Qualidade"),
    ("P12","Documentação e entrega","Como stakeholder, quero reproduzir e revisar as evidências.","README, fontes, relatório e artefatos de testes reproduzíveis.",3,12,"Gestão"),
    ("P13","Exportação avançada de relatórios","Como gestor, quero agendar PDF semanal.","Exportação automática de PDF em serviço externo.",2,13,"Gestão"),
    ("P14","Conector seguro de eventos","Como engenheiro, quero conectar uma fonte de laboratório autorizada.","Autenticação, gestão de segredos e teste de integração autorizada.",8,14,"Ingestão"),
    ("P15","Análise de tendência de capacidade","Como Scrum Team, queremos avaliar tendência em mais ciclos.","Estudar indicadores com amostra maior e validar limitações.",3,15,"Gestão"),
]
# Sprint, ID, added on workday (0 = planning), first day in progress, done day (0 = unfinished).
# Days are relative to each simulated sprint. Carry-over retains original start for cycle time.
ALLOC = [
    ("S1","P01",0,1,3),("S1","P02",0,3,5),("S1","P03",0,5,8),("S1","P04",0,8,0),
    ("S2","P04",0,1,3),("S2","P05",0,2,5),("S2","P06",0,4,7),("S2","P07",0,6,10),("S2","P08",5,5,9),
    ("S3","P09",0,1,3),("S3","P10",0,3,5),("S3","P11",0,4,8),("S3","P12",0,7,9),("S3","P13",0,9,0),
]
BLOCKERS = [
    {"id":"IMP-01","item":"P04","sprint":"S1","start_day":9,"end_day":10,"description":"Regra de cancelamento não acordada","action":"Facilitar alinhamento com PO e especialista; P04 retorna ao backlog."},
    {"id":"IMP-02","item":"P05","sprint":"S2","start_day":3,"end_day":4,"description":"Critério de prioridade divergente","action":"Workshop de critérios de triagem e exemplo de aceite."},
    {"id":"IMP-03","item":"P09","sprint":"S3","start_day":2,"end_day":3,"description":"Rótulos do painel ambíguos","action":"Revisar unidade e interpretação com stakeholders fictícios."},
    {"id":"IMP-04","item":"P13","sprint":"S3","start_day":9,"end_day":None,"description":"Dependência de serviço externo não autorizado","action":"Reordenar no backlog; não simular implantação."},
]
JOBS = [("ingest_orders",25),("validate_quality",12),("refresh_finance",35),
        ("load_customers",20),("build_sales_mart",30),("publish_bi",15)]


def write_csv(name, fields, rows):
    with (DATA/name).open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(fields)
        writer.writerows(rows)


def main():
    DATA.mkdir(exist_ok=True)
    (DATA/"sprints.json").write_text(json.dumps(SPRINTS, ensure_ascii=False, indent=2)+"\n",encoding="utf-8")
    (DATA/"impediments.json").write_text(json.dumps(BLOCKERS, ensure_ascii=False, indent=2)+"\n",encoding="utf-8")
    write_csv("backlog.csv", ["id","title","story","acceptance","points","priority","component"], ITEMS)
    write_csv("allocations.csv", ["sprint","item","added_day","start_day","done_day"], ALLOC)
    # Deterministic synthetic data only; never used for security tokens.
    rng = random.Random(2026)  # nosec B311
    rows=[]
    for si, sprint in enumerate(SPRINTS):
        for day in range(1,11):
            for j,(job,sla) in enumerate(JOBS):
                draw=rng.random()
                status="CANCELLED" if draw<.055 else "FAILED" if draw<(.20-si*.025) else "SUCCEEDED"
                duration=max(1, round(sla*rng.uniform(.52,1.30-si*.055),2))
                category = {"CANCELLED":"manual_cancel","FAILED":rng.choice(["upstream","transient","data_quality"]),"SUCCEEDED":""}[status]
                rows.append((f"{sprint['id']}-{day:02d}-{j+1:02d}",sprint['id'],day,job,status,duration,sla,category))
    write_csv("job_runs.csv",["run_id","sprint","day","pipeline","status","duration_min","sla_min","error_class"],rows)
    print(f"Generated {len(ITEMS)} PBIs, {len(ALLOC)} sprint allocations, {len(rows)} synthetic executions.")


if __name__=="__main__":
    main()
