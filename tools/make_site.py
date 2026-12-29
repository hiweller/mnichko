"""Assemble the website in _site/: the page, its audio, and what a phone needs to install it and run it offline."""
import json, os, re, shutil, subprocess, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = ROOT + "/_site"
run = lambda *a: subprocess.run([sys.executable, *a], check=True)
shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(ROOT + "/web", OUT)
run(ROOT + "/tools/build.py", ROOT + "/content/sheet.csv", OUT + "/index.html")
run(ROOT + "/tools/bundle_clips.py", ROOT + "/audio", OUT + "/clips.json")
h = open(OUT + "/index.html", encoding="utf-8").read()


def get(url):
    ua = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/140.0 Safari/537.36"}
    return urllib.request.urlopen(urllib.request.Request(url, headers=ua), timeout=60).read()


# Fonts travel with the site, so handwriting cards work offline too. Only the Latin and Cyrillic parts are needed.
link = re.search(r'<link rel="stylesheet" href="(https://fonts.googleapis.com/[^"]+)">', h)
css, fonts = "", []
os.makedirs(OUT + "/fonts")
for name, block in re.findall(r"/\* ([\w-]+) \*/\s*(@font-face \{.*?\})", get(link[1].replace("&amp;", "&")).decode(), re.S):
    if name in ("latin", "cyrillic"):
        url = re.search(r"url\((https://[^)]+)\)", block)[1]
        if url not in fonts:
            fonts.append(url)
            open(f"{OUT}/fonts/{fonts.index(url)}.woff2", "wb").write(get(url))
        css += block.replace(url, f"fonts/{fonts.index(url)}.woff2") + "\n"
assert fonts, "no fonts found"
h = h.replace(link[0], "<style>\n" + css + "</style>")
h = re.sub(r'<link rel="preconnect"[^>]*>', "", h)
h = h.replace("</title>", """</title>
<meta name="robots" content="noindex">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="icon-192.png">
<meta name="theme-color" content="#1b4f9e">
<script>window.STANDALONE=true</script>""", 1)
open(OUT + "/index.html", "w", encoding="utf-8").write(h)
sw = open(OUT + "/sw.js", encoding="utf-8").read()
open(OUT + "/sw.js", "w", encoding="utf-8").write(sw.replace("__VERSION__", str(int(time.time()))).replace("__FONTS__", json.dumps([f"fonts/{i}.woff2" for i in range(len(fonts))])))
