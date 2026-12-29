"""Build the app page.

In the sheet only bulgarian, english and topic are needed. A missing id, type or
active is filled in here. A new topic name makes a new section. active=no hides a row.
corrections.csv changes a sheet row only while the sheet still has the old wording,
so later edits in the sheet always win.

Usage: python3 build.py <sheet.csv> <out.html>
Reads template.html, added-words.csv and glossary.txt from this folder. Rows in
the sheet win over added-words.csv when both have the same id, so the added
words can be moved into the sheet later without changing anything here.
"""
import csv, json, os, re, sys, time, unicodedata

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "content")
KEEP = ["id", "bulgarian", "english", "topic", "type", "slot_options", "tip", "active", "stress"]
ACUTE = "\u0301"


def rows(path):
    with open(path, encoding="utf-8") as f:
        return [tidy(r) for r in csv.DictReader(f) if (r.get("bulgarian") or "").strip()]


TOPICS = {"greetings & zoom": "greetings", "the cat": "cat", "texting & shopping": "texting",
          "first words": "words", "sound it out": "soundalikes"}


FIRST = os.path.join(HERE, "first-seen.csv")


def month(key, seen={}):
    """A row without a topic goes into a section for the month it first appeared, kept in first-seen.csv."""
    if not seen and os.path.exists(FIRST):
        with open(FIRST, encoding="utf-8") as f:
            seen.update(csv.reader(f))
    if key not in seen:
        seen[key] = "added " + time.strftime("%B %Y").lower()
        with open(FIRST, "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(seen.items())
    return seen[key]


def tidy(r):
    bg = r["bulgarian"] = unicodedata.normalize("NFC", re.sub(r"_{2,}", "___", r["bulgarian"].strip()))
    if not (r.get("id") or "").strip():
        r["id"] = "X:" + bg.lower()
    if not (r.get("type") or "").strip():
        r["type"] = "template" if "___" in bg else "phrase" if " " in bg else "word"
    t = (r.get("topic") or "").strip().lower() or month(r["id"])
    r["topic"] = TOPICS.get(t, t)
    return r


def main():
    sheet, out = sys.argv[1:3]
    added = rows(os.path.join(HERE, "added-words.csv"))
    seen, data, gloss = set(), [], {}
    main_rows = [r for r in rows(sheet) if (r.get("english") or "").strip()]
    with open(os.path.join(HERE, "corrections.csv"), encoding="utf-8") as f:
        fix = {r["id"]: r for r in csv.DictReader(f)}
    for r in main_rows:
        c = fix.get(r["id"])
        if c and c["old_bulgarian"] == r["bulgarian"]:
            r.update({k: c[k] for k in ("bulgarian", "english", "tip", "active")} | ({"topic": c["topic"]} if c["topic"] else {}))
    # Once the sheet holds the added words (it has row S01), the sheet alone decides what is in the app.
    # The same rule and the same row clean-up are in template.html, for updating from inside the app.
    whole = any(r["id"] == "S01" for r in main_rows)
    for r, extra in [(r, 0) for r in main_rows] + [(r, 1) for r in ([] if whole else added)]:
        if r["id"] not in seen:
            seen.add(r["id"])
            data.append({k: (r.get(k) or "").strip() for k in KEEP} | ({"x": 1} if extra else {}))
    for r in added:
        for w in (r["stressed"] or "").split():
            en = r["english"] if " " not in r["stressed"] else "part of " + r["english"]
            if r["type"] == "word":
                gloss[w.replace(ACUTE, "").lower()] = [w.lower(), en]
    with open(os.path.join(HERE, "glossary.txt"), encoding="utf-8") as f:
        for line in f:
            if line.strip() and not line.startswith("#"):
                p = line.strip().split("|")
                p[0] = p[0].lower()
                gloss.setdefault(p[0].replace(ACUTE, ""), p)
    # Optional "stress" column: the stressed vowel as a capital, such as котарАк
    for d in data:
        for w in re.findall(r"[\u0400-\u04ff]+(?:-[\u0400-\u04ff]+)*", d["stress"]):
            at = [i for i, c in enumerate(w) if c in "АЕИОУЪЮЯ"]
            if at:
                k = w.lower()
                old = gloss.get(k, [k, d["english"] if d["type"] == "word" else ""])
                gloss[k] = [k[: at[-1] + 1] + ACUTE + k[at[-1] + 1:]] + list(old[1:])
    text = " ".join(d["bulgarian"] + " " + re.sub(r"=[^|]*", " ", d["slot_options"]) for d in data if d["type"] != "letter")
    words = {w.lower() for w in re.findall(r"[\u0400-\u04ff]+(?:-[\u0400-\u04ff]+)*", text)}
    missing = sorted(words - set(gloss))
    if missing:
        print("WARNING, no meaning/stress for:", ", ".join(missing))
    for w, g in gloss.items():
        if sum(c in "аеиоуъюя" for c in w) > 1 and ACUTE not in g[0]:
            print("WARNING, no stress on:", w)
        if len(g) > 2 and not any(d["bulgarian"].lower() == g[2] for d in data):
            print("WARNING, base word has no card:", w, g[2])
    js = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
    with open(os.path.join(HERE, "template.html"), encoding="utf-8") as f:
        html = f.read()
    html = html.replace("__DATA__", js(data)).replace("__GLOSS__", js(gloss)).replace("__FIX__", js(fix)).replace("__BUILT__", str(int(time.time() * 1000)))
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"wrote {out}: {len(data)} cards, {len(gloss)} lookup words")


if __name__ == "__main__":
    main()
