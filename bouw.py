#!/usr/bin/env python3
"""Bouwt data.js voor de quiz uit ../einbuergerungstest-baden-wuerttemberg-quiz/questions.json.

Moeilijkheid (d) is een inschatting vanuit het perspectief van een Nederlander die in
Nederland is opgegroeid:
  4 = zeer moeilijk  : losse feiten die je niet kunt afleiden (bv. wie benoemt de ministers,
                       hoe lang duurt de Landtag-periode, welke kleuren heeft de BW-vlag)
  3 = moeilijk       : Duitse bijzonderheden (Bundesrat, Bundesländer van de ex-DDR, 5%-Hürde,
                       jaartallen, Duitse ambtelijke begrippen) - soms te raden, vaak niet
  2 = gemiddeld      : kan je afleiden of weet je half
  1 = makkelijk      : antwoord is vrijwel altijd uit de vraag af te leiden of algemene kennis
Pas de lijsten hieronder aan en draai het script opnieuw om data.js te vernieuwen.
"""
import json, re, pathlib

HIER = pathlib.Path(__file__).parent
BRON = HIER.parent / "einbuergerungstest-baden-wuerttemberg-quiz" / "questions.json"
UITLEG = HIER / "uitleg.json"   # gemaakt door importeer_uitleg.py; eigen leerteksten, niet van BAMF

def ids(prefix, nums):
    return {f"{prefix}-{n:03d}" if prefix == "de" else f"{prefix}-{n:02d}" for n in nums}

NIVEAU4 = ids("de", [58, 59, 66, 70, 85, 86, 140, 184, 186, 298, 300]) | ids("bw", [1, 3, 4, 5])

NIVEAU3 = ids("de", [
    24, 38, 40, 44, 49, 57, 65, 67, 73, 75, 81, 83, 84, 87, 89, 90, 91, 93, 102, 117,
    129, 130, 150, 169, 173, 174, 176, 192, 195, 197, 200, 201, 210, 211, 213, 218,
    237, 238, 241, 253, 254, 257, 259, 261, 266, 275, 282, 283,
]) | ids("bw", [2, 6, 8, 10])

NIVEAU2 = ids("de", [
    2, 6, 9, 11, 18, 19, 21, 25, 26, 29, 32, 35, 37, 39, 48, 50, 54, 55, 56, 60, 62, 63,
    68, 69, 72, 80, 82, 92, 96, 98, 99, 100, 103, 105, 106, 107, 109, 110, 113, 115, 116,
    120, 121, 122, 123, 126, 127, 132, 136, 138, 144, 151, 162, 163, 164, 165, 166, 178,
    180, 181, 183, 188, 189, 194, 198, 199, 202, 204, 205, 207, 208, 209, 215, 216, 217,
    219, 220, 230, 234, 236, 239, 240, 242, 243, 244, 247, 255, 256, 258, 260, 263, 264,
    265, 268, 269, 270, 273, 274, 276, 280, 285, 286, 291, 294, 296, 297,
]) | ids("bw", [7, 9])


def niveau(qid):
    if qid in NIVEAU4: return 4
    if qid in NIVEAU3: return 3
    if qid in NIVEAU2: return 2
    return 1


def thema(q):
    if q["scope"] == "state": return "Baden-Württemberg"
    n = q["number"]
    if n <= 130: return "Staat & Politik"
    if n <= 150: return "Justiz"
    if n <= 220: return "Geschichte & DDR"
    if n <= 240: return "Europa & Nachbarn"
    return "Gesellschaft & Alltag"


def main():
    d = json.load(open(BRON, encoding="utf-8"))
    uitleg = json.load(open(UITLEG, encoding="utf-8")) if UITLEG.exists() else {}
    uit = []
    for q in d["questions"]:
        tekst = re.sub(r"^\d{3}\.\s+", "", q["question"])  # 'de-184' en 'de-206' beginnen met een stray nummer
        vraag_img = [{"p": i["path"], "c": i["credit"]} for i in q["images"] if i["role"] == "question"]
        optie_credit = {}
        for i in q["images"]:
            if i["role"] == "option":
                optie_credit[i["path"]] = i["credit"]
        opts = []
        for o in q["options"]:
            e = {"i": o["id"], "t": o["text"]}
            if o["image"]:
                e["img"] = o["image"]
                e["c"] = optie_credit.get(o["image"], "")
            opts.append(e)
        uit.append({
            "id": q["id"], "n": q["number"], "sc": q["scope"], "th": thema(q),
            "q": tekst, "o": opts, "a": q["correct_option_id"],
            "qi": vraag_img, "d": niveau(q["id"]),
            "x": uitleg.get(q["id"], ""),
        })
    tel = {k: sum(1 for x in uit if x["d"] == k) for k in (1, 2, 3, 4)}
    js = "window.QUIZ_DATA = " + json.dumps(uit, ensure_ascii=False, separators=(",", ":")) + ";\n"
    (HIER / "data.js").write_text(js, encoding="utf-8")
    print(f"{len(uit)} vragen geschreven; niveau-verdeling: {tel}; met uitleg: {sum(1 for x in uit if x['x'])}")


if __name__ == "__main__":
    main()
