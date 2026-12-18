import copy
import csv
import pytest
from src.model import load_data, validate, sprint_metrics, sprint_series, ops_metrics, triage, backlog_status, azure_csv, blocker_metrics
from src.quiz import load_questions, score


@pytest.fixture
def data():
    return load_data()


def test_counts(data):
    assert len(data["items"])==15 and len(data["runs"])==180
    assert len(data["sprints"])==3 and len(data["allocations"])==14


@pytest.mark.parametrize("sid,initial,scope,done,throughput",[
    ("S1",18,18,13,3),("S2",18,21,21,5),("S3",18,18,16,4)])
def test_sprint_points(data,sid,initial,scope,done,throughput):
    m=sprint_metrics(data,sid)
    assert (m["initial_points"],m["scope_points"],m["completed_points"],m["throughput"])==(initial,scope,done,throughput)


def test_carryover(data):
    assert sprint_metrics(data,"S1")["unfinished_items"]==1
    assert sprint_metrics(data,"S2")["carried_in"]==1
    assert sprint_metrics(data,"S2")["cycle_time_mean_days"]==4.8  # (6+4+4+5+5)/5; carry-over begins in S1
    assert sum(sprint_metrics(data,s)["completed_points"] for s in ["S1","S2","S3"])==50


def test_scope_change(data):
    series=sprint_series(data,"S2")
    assert series[4]["scope"]==18 and series[5]["scope"]==21
    assert sprint_metrics(data,"S2")["planned_completion_pct"]==100
    assert series[-1]["remaining"]==0


@pytest.mark.parametrize("sid",["S1","S2","S3"])
def test_burndown_reconciliation(data,sid):
    series=sprint_series(data,sid)
    assert len(series)==11 and all(p["scope"]-p["done"]==p["remaining"] for p in series)
    assert series[-1]["remaining"]==sprint_metrics(data,sid)["remaining_points"]
    assert all(p["wip"]>=0 for p in series)


def test_backlog(data):
    status=backlog_status(data)
    assert sum(i["state"]=="Done" for i in status)==12
    assert sum(i["state"]=="Reordenar" for i in status)==1
    assert sum(i["state"]=="Backlog" for i in status)==2


def test_cancelled_not_failure():
    r=[{"status":"FAILED","duration_min":5,"sla_min":10},{"status":"CANCELLED","duration_min":1,"sla_min":10},
       {"status":"SUCCEEDED","duration_min":11,"sla_min":10},{"status":"SUCCEEDED","duration_min":10,"sla_min":10}]
    m=ops_metrics(r)
    assert m["eligible"]==3 and m["failed"]==1
    assert m["success_pct"]==66.67 and m["sla_pct"]==33.33


def test_empty_rate():
    assert ops_metrics([])["sla_pct"] is None
    assert ops_metrics([{"status":"CANCELLED"}])["success_pct"] is None


def test_triage_read_only(data):
    queue=triage(data["runs"])
    assert queue and all(r["mode"]=="DRY_RUN" and r["classification"]!="OK" for r in queue)
    assert queue[0]["severity"]=="Alta"
    assert all(r["severity"]=="Informativo" for r in queue if r["classification"]=="CANCELAMENTO")


def test_impediments(data):
    assert blocker_metrics(data,"S3")=={"open":1,"item_days_blocked":4}


@pytest.mark.parametrize("field,val",[("status","OTHER"),("duration_min",-5),("duration_min",float("nan")),("sla_min",0),("day",99)])
def test_invalid_runs(data,field,val):
    data["runs"][0][field]=val
    with pytest.raises(ValueError):
        validate(data)


def test_duplicate_runs(data):
    data["runs"].append(copy.deepcopy(data["runs"][0]))
    with pytest.raises(ValueError,match="duplicate run"):
        validate(data)


def test_duplicate_allocation(data):
    data["allocations"].append(copy.deepcopy(data["allocations"][0]))
    with pytest.raises(ValueError):
        validate(data)


def test_completed_item_reallocated(data):
    data["allocations"].append({"sprint":"S3","item":"P01","added_day":0,"start_day":1,"done_day":2})
    with pytest.raises(ValueError,match="completed item"):
        validate(data)


def test_orphan_blocker(data):
    data["blockers"][0]["item"]="absent"
    with pytest.raises(ValueError,match="invalid impediment"):
        validate(data)


def test_azure_export(data,tmp_path):
    path=tmp_path/"import.csv"
    azure_csv(data,path)
    with path.open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==15 and all(r["Work Item Type"]=="Product Backlog Item" for r in rows)
    assert "ID" not in rows[0] and "State" not in rows[0]


@pytest.mark.parametrize("group",["Fundamentos","Cenários"])
def test_quiz(group):
    q=load_questions(group)
    assert len(q)==10 and len({x["id"] for x in q})==10
    assert all(len(x["options"])==4 and 0<=x["answer"]<4 for x in q)
    assert score(q,{x["id"]:x["answer"] for x in q})==10
    assert score(q,{x["id"]:(x["answer"]+1)%4 for x in q})==0


def test_quiz_partial_rejected():
    with pytest.raises(ValueError):
        score(load_questions("Cenários"),{})


def test_quiz_invalid_rejected():
    q=load_questions("Fundamentos")
    with pytest.raises(ValueError):
        score(q,{x["id"]:6 for x in q})
