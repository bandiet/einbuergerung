#!/usr/bin/env python3
"""Maakt web/: de quiz als installeerbare web-app (beginscherm-icoon, werkt offline) om online te zetten.
Bron blijft index.html. Draai opnieuw na elke wijziging (en na `python3 bouw.py` bij nieuwe vragen).
Alles staat platgeslagen in één map (geen submappen) en de foto's zijn verkleind tot JPEG, zodat het
uploadvak van Cloudflare het in één keer aankan."""
import hashlib, json, pathlib, shutil, subprocess

HIER = pathlib.Path(__file__).parent
UIT = HIER / "web"
ICOON = HIER.parent / "iPhone" / "EinbuergerungTrainer" / "Assets.xcassets" / "AppIcon.appiconset" / "icon.png"

if UIT.exists():
    shutil.rmtree(UIT)
UIT.mkdir(parents=True)

FOTOS = {"de-055-01", "de-070-01", "de-181-01", "de-216-01", "de-235-01"}    # echte foto's: als JPEG scheelt veel
data = (HIER / "data.js").read_text(encoding="utf-8")
for png in sorted((HIER / "images").glob("*.png")):
    if png.stem in FOTOS:
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "78", "-Z", "1200", str(png), "--out", str(UIT / (png.stem + ".jpg"))],
                       check=True, capture_output=True)
        data = data.replace(f"images/{png.name}", f"{png.stem}.jpg")
    else:
        shutil.copy(png, UIT / png.name)
        data = data.replace(f"images/{png.name}", png.name)
assert "images/" not in data
(UIT / "data.js").write_text(data, encoding="utf-8")
for naam, px in [("apple-touch-icon.png", 180), ("icon-192.png", 192), ("icon-512.png", 512)]:
    subprocess.run(["sips", "-z", str(px), str(px), str(ICOON), "--out", str(UIT / naam)], check=True, capture_output=True)

html = (HIER / "index.html").read_text(encoding="utf-8")
kop = '''<title>Einbürgerungstest Trainer</title>
<meta name="description" content="Oefenquiz voor de Einbürgerungstest (Baden-Württemberg), met de moeilijkste vragen eerst.">
<meta name="theme-color" content="#f4f5f7" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#14171b" media="(prefers-color-scheme: dark)">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="icon" type="image/png" href="icon-192.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Einbürgerung">
<meta name="apple-mobile-web-app-status-bar-style" content="default">'''
assert "<title>Einbürgerungstest Trainer</title>" in html
html = html.replace("<title>Einbürgerungstest Trainer</title>", kop)
registratie = '''<script>
window.__DEPLOY__ = true;
if ("serviceWorker" in navigator) { window.addEventListener("load", function () { navigator.serviceWorker.register("sw.js").catch(function () {}); }); }
</script>
</body>'''
assert "</body>" in html
html = html.replace("</body>", registratie)
(UIT / "index.html").write_text(html, encoding="utf-8")

(UIT / "manifest.webmanifest").write_text(json.dumps({
    "name": "Einbürgerungstest Trainer", "short_name": "Einbürgerung", "lang": "nl",
    "start_url": "./", "scope": "./", "display": "standalone",
    "background_color": "#14171b", "theme_color": "#14171b",
    "icons": [
        {"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
}, indent=2, ensure_ascii=False), encoding="utf-8")

alle = sorted(p.name for p in UIT.iterdir() if p.is_file())                                   # alles wat nu in web/ staat
bestanden = [f for f in alle if f not in ("index.html", "_headers", "sw.js")]                  # _headers wordt niet uitgeserveerd; / dekt index.html
versie = hashlib.sha256(b"".join((UIT / f).read_bytes() for f in alle)).hexdigest()[:10]       # verandert dus ook als alleen index.html verandert
(UIT / "sw.js").write_text(f'''// Maakt de quiz offline bruikbaar. De versie hieronder verandert vanzelf bij elke nieuwe bouw.
const CACHE = "einbuerg-{versie}";
const BESTANDEN = {json.dumps(["./"] + bestanden, indent=1)};
self.addEventListener("install", (e) => {{
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(BESTANDEN)).then(() => self.skipWaiting()));
}});
self.addEventListener("activate", (e) => {{
  e.waitUntil(caches.keys()
    .then((keys) => Promise.all(keys.filter((k) => k.startsWith("einbuerg-") && k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
}});
self.addEventListener("fetch", (e) => {{
  if (e.request.method !== "GET") return;
  e.respondWith(caches.match(e.request, {{ ignoreSearch: true }}).then((hit) => hit || fetch(e.request)));
}});
''', encoding="utf-8")

# Het uploadvak van Cloudflare geeft .js en .webmanifest geen bestandstype; een service worker eist JavaScript.
(UIT / "_headers").write_text(
    "/\n  Cache-Control: no-cache\n"
    "/sw.js\n  Cache-Control: no-cache\n  Content-Type: text/javascript; charset=utf-8\n"
    "/data.js\n  Content-Type: text/javascript; charset=utf-8\n"
    "/manifest.webmanifest\n  Cache-Control: no-cache\n  Content-Type: application/manifest+json\n",
    encoding="utf-8")
totaal = sum(p.stat().st_size for p in UIT.rglob("*") if p.is_file())
print(f"web/ klaar: {len(list(UIT.iterdir()))} bestanden, {totaal/1e6:.1f} MB, cacheversie {versie}")
