"""Original practice questions, not official DIO/Scrum.org exam items."""
import argparse
import json
from src.model import ROOT


def load_questions(group):
    questions=json.loads((ROOT/"05-practice-assessments/questions.json").read_text(encoding="utf-8"))
    selected=[q for q in questions if q["set"]==group]
    if not selected:
        raise ValueError("Unknown question set")
    return selected


def score(questions,answers):
    expected={q["id"] for q in questions}
    if set(answers)!=expected:
        raise ValueError("Answer every question exactly once")
    if any(type(answers[q["id"]]) is not int or not 0<=answers[q["id"]]<len(q["options"]) for q in questions):
        raise ValueError("Invalid option")
    return sum(answers[q["id"]]==q["answer"] for q in questions)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--group", choices=["Fundamentos","Cenários"], default="Fundamentos")
    args=parser.parse_args()
    questions=load_questions(args.group)
    answers={}
    for q in questions:
        print("\n"+q["prompt"])
        for i,option in enumerate(q["options"],1):
            print(f"{i}. {option}")
        while True:
            entry=input("Resposta (1–4): ")
            if entry in {"1","2","3","4"}:
                answers[q["id"]]=int(entry)-1
                break
    print(f"Resultado de prática: {score(questions,answers)}/{len(questions)}")
    for q in questions:
        print(q["id"],"Correta" if answers[q["id"]]==q["answer"] else "Rever",q["explanation"])


if __name__=="__main__":
    main()
