#!/usr/bin/env python3
"""Leest een JSON-bestand met uitleg per vraag (gemaakt met ChatGPT) en schrijft uitleg.json.

Gebruik:  python3 -I importeer_uitleg.py <pad naar einbuergerungstest-baden-wuerttemberg-2026.json>

Het bestand wordt streng gecontroleerd tegen de officiële vragen in ../einbuergerungstest-baden-wuerttemberg-quiz:
alle 310 vragen moeten voorkomen en vraagtekst, antwoordopties en juiste antwoord moeten overeenkomen.
Alleen de uitleg wordt overgenomen. De uitleg is een eigen leertekst en niet van BAMF."""
import json, pathlib, re, sys

HIER = pathlib.Path(__file__).parent
BRON = HIER.parent / "einbuergerungstest-baden-wuerttemberg-quiz" / "questions.json"


def norm(s):
    return re.sub(r"[^a-z0-9äöüß]+", "", re.sub(r"^\d+\.\s*", "", s).lower())


def main(pad):
    theirs = json.load(open(pad, encoding="utf-8"))["questions"]
    mine = {q["id"]: q for q in json.load(open(BRON, encoding="utf-8"))["questions"]}
    uit, fouten = {}, []
    for t in theirs:
        qid = f"de-{t['officialNumber']:03d}" if t["category"] == "allgemein" else f"bw-{t['officialNumber']:02d}"
        m = mine.get(qid)
        if m is None:
            fouten.append(f"{qid}: bestaat niet in de officiële vragen"); continue
        if norm(t["question"]) != norm(m["question"]):
            fouten.append(f"{qid}: andere vraagtekst")
        if [norm(x) for x in t["options"]] != [norm(o["text"]) for o in m["options"]]:
            fouten.append(f"{qid}: andere antwoordopties")
        if t["correctAnswerIndex"] != m["correct_option_index"]:
            fouten.append(f"{qid}: ander juist antwoord ({t['correctAnswerIndex']} tegenover {m['correct_option_index']})")
        tekst = " ".join(t["explanation"].split())
        if not tekst:
            fouten.append(f"{qid}: lege uitleg")
        uit[qid] = tekst
    ontbreekt = sorted(set(mine) - set(uit))
    if ontbreekt:
        fouten.append(f"ontbreekt: {ontbreekt[:5]}… ({len(ontbreekt)})")
    if fouten:
        print("AFGEBROKEN, dit klopt niet:"); [print(" -", f) for f in fouten[:20]]; sys.exit(1)
    (HIER / "uitleg.json").write_text(json.dumps(uit, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
    lengtes = sorted(len(v) for v in uit.values())
    print(f"{len(uit)} uitleggen geschreven (lengte {lengtes[0]}–{lengtes[-1]} tekens, mediaan {lengtes[len(lengtes)//2]})")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
