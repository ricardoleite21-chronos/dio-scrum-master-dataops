from pathlib import Path
from streamlit.testing.v1 import AppTest

APP=Path(__file__).resolve().parents[1]/"dashboard/app.py"


def test_dashboard_initial_render():
    app=AppTest.from_file(str(APP),default_timeout=60).run()
    assert not app.exception
    assert app.title[0].value=="Agile DataOps Command Center"
    assert any(m.label=="Pontos concluídos" and m.value=="13" for m in app.metric)


def test_dashboard_sprint_switch_and_filters():
    app=AppTest.from_file(str(APP),default_timeout=60).run()
    app.sidebar.selectbox[0].set_value("S2").run()
    assert not app.exception
    assert any(m.label=="Pontos concluídos" and m.value=="21" for m in app.metric)
    app.multiselect[0].set_value(["FALHA"]).run()
    assert not app.exception
    dataframes=[x.value for x in app.dataframe]
    queue=next(x for x in dataframes if "classification" in x.columns)
    assert set(queue["classification"])=={"FALHA"}


def test_dashboard_quiz_correction():
    app=AppTest.from_file(str(APP),default_timeout=60).run()
    from src.quiz import load_questions
    for radio,q in zip(app.radio,load_questions("Fundamentos")):
        radio.set_value(q["answer"])
    app.button[0].click().run()
    assert not app.exception
    assert any(m.label=="Resultado de prática" and m.value=="10/10" for m in app.metric)
