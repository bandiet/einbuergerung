#!/usr/bin/env python3
"""Maakt artifact/index.html: dezelfde quiz als index.html, maar als pagina-fragment (zonder
<html>/<head>/<body>) en met data.js ingebakken. De afbeeldingen worden apart meegepubliceerd."""
import pathlib, re

HIER = pathlib.Path(__file__).parent
html = (HIER / "index.html").read_text(encoding="utf-8")
data = (HIER / "data.js").read_text(encoding="utf-8").replace("</", "<\\/")

titel = re.search(r"<title>.*?</title>", html, re.S).group(0)
stijl = re.search(r"<style>.*?</style>", html, re.S).group(0)
body = re.search(r"<body>(.*?)</body>", html, re.S).group(1)
body = body.replace('<script src="data.js"></script>', "<script>" + data + "</script>")
assert "<script>window.QUIZ_DATA" in body

uit = HIER / "artifact"
uit.mkdir(exist_ok=True)
(uit / "index.html").write_text(titel + "\n" + stijl + "\n" + body.strip() + "\n", encoding="utf-8")
print("artifact/index.html:", round((uit / "index.html").stat().st_size / 1024), "KB")
