"""HTTP and rendering regressions for the complete read-only dashboard."""
import csv
from io import StringIO
from xml.etree import ElementTree

import pytest
from fastapi.testclient import TestClient

from dashboard.app import app, pct
from src.model import load_data
from src.quiz import load_questions
from src.visual import chart, render_preview

client = TestClient(app)


def test_dashboard_initial_render():
    r = client.get("/")
    assert r.status_code == 200
    for label in ["Agile DataOps Command Center", "Pontos concluídos", "Burndown", "Burnup", "Pontos por Sprint", "WIP diário", "Cycle time médio", "Impedimentos", "SLA por pipeline", "Product Backlog", "Simulados autorais"]:
        assert label in r.text
    assert "<strong>13</strong>" in r.text
    assert "Dry-run" in r.text
    assert r.headers["x-content-type-options"] == "nosniff"
    assert "default-src 'none'" in r.headers["content-security-policy"]


def test_dashboard_sprint_switch_and_filters():
    r = client.get("/?sprint=S2&classification=FALHA&state=Done")
    assert r.status_code == 200 and "<strong>21</strong>" in r.text
    assert 'value="FALHA" checked' in r.text and 'value="ATRASO" checked' not in r.text
    assert 'value="Done" checked' in r.text and 'value="Backlog" checked' not in r.text
    csv_response = client.get("/triage.csv?sprint=S2&classification=FALHA")
    rows = list(csv.DictReader(StringIO(csv_response.text)))
    assert rows and {row["classification"] for row in rows} == {"FALHA"}
    assert {row["mode"] for row in rows} == {"DRY_RUN"}
    assert "attachment" in csv_response.headers["content-disposition"]


def test_empty_filters_return_empty_table_and_header_only_csv():
    r = client.get("/?sprint=S3&classification=&state=")
    assert r.status_code == 200 and "Nenhum registro para este filtro." in r.text
    exported = client.get("/triage.csv?sprint=S3&classification=")
    assert exported.status_code == 200
    assert not list(csv.DictReader(StringIO(exported.text)))


@pytest.mark.parametrize("path", ["/?sprint=S9", "/?group=Outro", "/?classification=INVALID", "/?state=INVALID", "/triage.csv?classification=UNKNOWN"])
def test_invalid_filters_rejected(path):
    assert client.get(path).status_code == 422


def test_azure_board_export():
    response = client.get("/azure-boards.csv")
    assert response.status_code == 200
    rows = list(csv.DictReader(StringIO(response.content.decode("utf-8-sig"))))
    assert len(rows) == 15
    assert all(r["Work Item Type"] == "Product Backlog Item" for r in rows)
    assert "ID" not in rows[0]


@pytest.mark.parametrize("group", ["Fundamentos", "Cenários"])
def test_dashboard_quiz_correction(group):
    questions = load_questions(group)
    valid = {q["id"]: str(q["answer"]) for q in questions}
    r = client.post("/quiz", data={"sprint": "S2", "group": group, **valid})
    assert r.status_code == 200 and "Resultado de prática: 10/10" in r.text
    assert questions[0]["explanation"].replace("&", "&amp;")[:30] in r.text
    wrong = {q["id"]: str((q["answer"]+1)%4) for q in questions}
    r = client.post("/quiz", data={"sprint": "S3", "group": group, **wrong})
    assert "Resultado de prática: 0/10" in r.text and "✗" in r.text


def test_incomplete_quiz_returns_feedback():
    r = client.post("/quiz", data={"sprint": "S1", "group": "Fundamentos"})
    assert r.status_code == 200 and "Responda todas as questões" in r.text
    assert "Resultado de prática:" not in r.text


def test_invalid_quiz_selection():
    assert client.post("/quiz", data={"sprint": "S9", "group": "Fundamentos"}).status_code == 422


def test_svg_and_no_data():
    ElementTree.fromstring(render_preview(load_data()))
    empty = chart("Teste <seguro>", [], "day", [("a", "A")])
    ElementTree.fromstring(empty)
    assert "Sem dados" in empty and "&lt;seguro&gt;" in empty
    assert pct(None) == "N/D"
