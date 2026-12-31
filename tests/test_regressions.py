"""Additional regressions for the CLI quiz."""
import runpy
import sys

import pytest

from src.quiz import load_questions


def test_unknown_question_set_rejected():
    with pytest.raises(ValueError, match="Unknown question set"):
        load_questions("invalid")


def test_cli_quiz_reprompts_and_scores(monkeypatch, capsys):
    questions = load_questions("Cenários")
    responses = iter(["invalid", str((questions[0]["answer"] + 1) % 4 + 1)]
                     + [str(q["answer"] + 1) for q in questions[1:]])
    monkeypatch.setattr(sys, "argv", ["quiz", "--group", "Cenários"])
    monkeypatch.setattr("builtins.input", lambda _: next(responses))
    monkeypatch.delitem(sys.modules, "src.quiz", raising=False)
    runpy.run_module("src.quiz", run_name="__main__")
    output = capsys.readouterr().out
    assert "Resultado de prática: 9/10" in output
    assert questions[0]["id"] + " Rever" in output
    assert questions[-1]["id"] + " Correta" in output
    assert questions[0]["explanation"] in output
