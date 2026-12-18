"""Regenerate versioned JSON reporting and a CSV for optional Azure Boards import."""
import json
from src.model import ROOT, load_data, sprint_metrics, sprint_series, ops_metrics, triage, blocker_metrics, backlog_status, azure_csv


def main():
    d=load_data()
    out=ROOT/"outputs"
    out.mkdir(exist_ok=True)
    sprints=[]
    for s in d["sprints"]:
        sid=s["id"]
        sprints.append({**s,**sprint_metrics(d,sid),"series":sprint_series(d,sid),
                        "operations":ops_metrics([r for r in d["runs"] if r["sprint"]==sid]),
                        "impediments":blocker_metrics(d,sid)})
    summary={"data_origin":"synthetic, deterministic, no company or cloud connections",
             "sprints":sprints,"total_operations":ops_metrics(d["runs"]),
             "backlog":backlog_status(d),"triage":triage(d["runs"])}
    (out/"metrics.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    azure_csv(d,ROOT/"templates/azure-boards-import.csv")
    for s in sprints:
        print(s["id"],"scope",s["scope_points"],"done",s["completed_points"],"SLA",s["operations"]["sla_pct"])
    print("PASS: data validated and reports generated.")


if __name__=="__main__":
    main()
