"""Validated synthetic data and reproducible Scrum/operations metrics."""
from __future__ import annotations

import csv
import json
from pathlib import Path
from statistics import mean
import math

ROOT = Path(__file__).resolve().parents[1]


def _csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_data(directory=None):
    path=Path(directory) if directory else ROOT/"data"
    sprints=json.loads((path/"sprints.json").read_text(encoding="utf-8"))
    items=_csv(path/"backlog.csv")
    allocations=_csv(path/"allocations.csv")
    runs=_csv(path/"job_runs.csv")
    blockers=json.loads((path/"impediments.json").read_text(encoding="utf-8"))
    for x in items:
        x["points"],x["priority"]=int(x["points"]),int(x["priority"])
    for x in allocations:
        for k in ("added_day","start_day","done_day"):
            x[k]=int(x[k])
    for x in runs:
        x["day"]=int(x["day"])
        x["duration_min"],x["sla_min"]=float(x["duration_min"]),float(x["sla_min"])
    data={"sprints":sprints,"items":items,"allocations":allocations,"runs":runs,"blockers":blockers}
    validate(data)
    return data


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(d):
    sprints={s["id"]:s for s in d["sprints"]}
    ids=[s["id"] for s in d["sprints"]]
    require(len(sprints)==len(ids) and ids,"duplicate or empty sprint list")
    previous=0
    for s in d["sprints"]:
        require(s["start"]==previous+1 and s["end"]-s["start"]==9,"non-contiguous sprint")
        previous=s["end"]
    items={i["id"]:i for i in d["items"]}
    require(len(items)==len(d["items"]) and items,"duplicate or empty PBI")
    require(len({i["priority"] for i in d["items"]})==len(items),"duplicate priority")
    require(all(i["points"]>0 and i["priority"]>0 and i["acceptance"].strip() for i in items.values()),"invalid PBI")
    pairs=set()
    finished=set()
    for a in sorted(d["allocations"],key=lambda a:sprints.get(a["sprint"],{}).get("start",0)):
        key=(a["sprint"],a["item"])
        require(a["sprint"] in sprints and a["item"] in items and key not in pairs,"invalid/duplicate allocation")
        require(a["item"] not in finished,"completed item selected again")
        require(0<=a["added_day"]<=10 and max(1,a["added_day"])<=a["start_day"]<=10,"invalid start/add day")
        require(a["done_day"]==0 or a["start_day"]<=a["done_day"]<=10,"invalid completion day")
        pairs.add(key)
        if a["done_day"]:
            finished.add(a["item"])
    seen=set()
    for r in d["runs"]:
        require(r["run_id"] not in seen and r["run_id"],"duplicate run ID")
        seen.add(r["run_id"])
        require(r["sprint"] in sprints and 1<=r["day"]<=10,"invalid run day/sprint")
        require(r["status"] in {"SUCCEEDED","FAILED","CANCELLED"},"invalid status")
        require(math.isfinite(r["duration_min"]) and math.isfinite(r["sla_min"]) and r["duration_min"]>=0 and r["sla_min"]>0,"invalid duration/SLA")
        correct_error = {"SUCCEEDED":{""},"FAILED":{"upstream","transient","data_quality"},"CANCELLED":{"manual_cancel"}}
        require(r["error_class"] in correct_error[r["status"]],"inconsistent error class")
    blocker_ids=set()
    for b in d["blockers"]:
        require(b["id"] not in blocker_ids and (b["sprint"],b["item"]) in pairs,"invalid impediment")
        blocker_ids.add(b["id"])
        allocation=next(a for a in d["allocations"] if (a["sprint"],a["item"])==(b["sprint"],b["item"]))
        require(allocation["start_day"]<=b["start_day"]<=10 and (b["end_day"] is None or b["start_day"]<=b["end_day"]<=10),"invalid impediment interval")
        require(not allocation["done_day"] or (b["end_day"] is not None and b["end_day"]<=allocation["done_day"]),"completed item with unresolved impediment")
    return True


def ratio(n,d):
    return round(100*n/d,2) if d else None


def sprint_metrics(d, sprint_id):
    s=next(s for s in d["sprints"] if s["id"]==sprint_id)
    p={i["id"]:i["points"] for i in d["items"]}
    rows=[a for a in d["allocations"] if a["sprint"]==sprint_id]
    planned=[a for a in rows if a["added_day"]==0]
    completed=[a for a in rows if a["done_day"]]
    startmap={x["id"]:x["start"] for x in d["sprints"]}
    cycle=[]
    for a in completed:
        start=min(startmap[b["sprint"]]+b["start_day"]-1 for b in d["allocations"] if b["item"]==a["item"])
        cycle.append(s["start"]+a["done_day"]-start)
    initial=sum(p[a["item"]] for a in planned)
    complete=sum(p[a["item"]] for a in completed)
    scope=sum(p[a["item"]] for a in rows)
    done_planned=sum(p[a["item"]] for a in completed if a["added_day"]==0)
    return {"sprint":sprint_id,"initial_points":initial,"scope_points":scope,"completed_points":complete,
            "planned_completed_points":done_planned,"planned_completion_pct":ratio(done_planned,initial),
            "added_points":scope-initial,"remaining_points":scope-complete,
            "throughput":len(completed),"cycle_time_mean_days":round(mean(cycle),2) if cycle else None,
            "carried_in":sum(any(b["item"]==a["item"] and startmap[b["sprint"]]<s["start"] for b in d["allocations"]) for a in rows),
            "unfinished_items":len(rows)-len(completed)}


def sprint_series(d,sprint_id):
    p={i["id"]:i["points"] for i in d["items"]}
    rows=[a for a in d["allocations"] if a["sprint"]==sprint_id]
    base=sum(p[a["item"]] for a in rows if a["added_day"]==0)
    series=[]
    for day in range(11):
        scope=sum(p[a["item"]] for a in rows if a["added_day"]<=day)
        complete=sum(p[a["item"]] for a in rows if 0<a["done_day"]<=day)
        wip=sum(a["start_day"]<=day and (not a["done_day"] or a["done_day"]>day) for a in rows)
        series.append({"day":day,"scope":scope,"done":complete,"remaining":scope-complete,
                       "ideal_remaining":round(base*(10-day)/10,2),"wip":wip})
    return series


def backlog_status(d):
    done={a["item"] for a in d["allocations"] if a["done_day"]}
    selected={a["item"] for a in d["allocations"]}
    return [{**i,"state":"Done" if i["id"] in done else "Reordenar" if i["id"] in selected else "Backlog"}
            for i in sorted(d["items"],key=lambda x:x["priority"])]


def classify(r):
    if r["status"]=="CANCELLED":
        return "CANCELAMENTO", "Informativo", "Verificar motivo; não tratar como falha."
    if r["status"]=="FAILED":
        action={"upstream":"Verificar dependência e evidências.","transient":"Avaliar retry com política aprovada; não executar.",
                "data_quality":"Abrir análise de qualidade; não reprocessar automaticamente."}[r["error_class"]]
        return "FALHA", "Alta", action
    if r["duration_min"]>r["sla_min"]:
        return "ATRASO", "Média", "Analisar duração e tendência do pipeline."
    return "OK", "Nenhuma", "Sem ação."


def ops_metrics(rows):
    eligible=[r for r in rows if r["status"]!="CANCELLED"]
    success=[r for r in eligible if r["status"]=="SUCCEEDED"]
    met=sum(r["duration_min"]<=r["sla_min"] for r in success)
    return {"runs":len(rows),"eligible":len(eligible),"cancelled":len(rows)-len(eligible),
            "failed":len(eligible)-len(success),"succeeded":len(success),"sla_met":met,
            "success_pct":ratio(len(success),len(eligible)),"sla_pct":ratio(met,len(eligible))}


def triage(rows):
    result=[]
    for r in rows:
        kind,severity,action=classify(r)
        if kind!="OK":
            result.append({**r,"classification":kind,"severity":severity,"recommendation":action,"mode":"DRY_RUN"})
    order={"Alta":0,"Média":1,"Informativo":2}
    return sorted(result,key=lambda r:(order[r["severity"]],r["run_id"]))


def blocker_metrics(d,sprint_id):
    open_count=0
    days=0
    for b in d["blockers"]:
        if b["sprint"]==sprint_id:
            open_count += b["end_day"] is None
            days += (b["end_day"] or 10)-b["start_day"]+1
    return {"open":open_count,"item_days_blocked":days}


def azure_csv(d,path):
    with Path(path).open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f)
        w.writerow(["Work Item Type","Title","Description","Acceptance Criteria"])
        for i in backlog_status(d):
            w.writerow(["Product Backlog Item",i["title"],f"{i['id']} — {i['story']}",i["acceptance"]])
