"""Make a Bulgarian audio clip for every card, choice and single word that has none yet.

Usage: python3 make_clips.py <index.html> <voice.onnx> <out-dir>
Voice: Piper "dimitar" (bg_BG, medium, CC0), huggingface.co/rhasspy/piper-voices. Needs piper-tts, numpy, ffmpeg.
Clips are named after their text (audio/котарак.mp3). A recording saved under the same name
is kept, so real recordings replace these one at a time. bundle_clips.py packs them for the page.
"""
import json, os, re, subprocess, sys
import numpy as np
from piper_tts import PiperVoice, SynthesisConfig

VOW = "aɐəeiouɪɛɔʊ"
ACUTE = "\u0301"
LONE = {"а": "ˈa", "е": "ˈe", "и": "ˈi", "о": "ˈo", "у": "ˈu", "ъ": "ˈə", "ю": "jˈu", "я": "jˈa", "ѝ": "ˈi"}
SAMPLE = "Здравей! Много се радвам да те видя. Котката пак е яла от маслото."


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"""[.,!?;:"'„“”«»—–\-]""", " ", s.lower())).strip()


def page(path):
    h = open(path, encoding="utf-8").read()
    data = json.JSONDecoder().raw_decode(h, h.index("const DATA=") + 11)[0]
    gloss = json.JSONDecoder().raw_decode(h, h.index("const GLOSS=") + 12)[0]
    return data, gloss


def texts(data, gloss):
    out = {norm(SAMPLE): SAMPLE}
    for r in data:
        t = r["bulgarian"]
        if r["type"] == "letter":
            out[t.split()[-1]] = t.split()[-1]
            continue
        slots = [s.split("=")[0].strip() for s in r["slot_options"].split("|") if s]
        if r["slot_options"].startswith("#"):  # every single word of a section
            slots = [w["bulgarian"] for w in data if w["type"] == "word" and w["topic"] == r["slot_options"][1:].strip().lower()]
        for x in [t.replace("___", s) for s in slots] + slots if slots else [t]:
            out[norm(x)] = x
    for w in gloss:
        out.setdefault(norm(w), w)
    return out


def stress(ph, word, gloss):
    """Move the stress to where the glossary puts it; espeak often guesses wrong."""
    g = gloss.get(word)
    ph = ph.replace("ː", "").replace("ˌ", "")
    if not g or ACUTE not in g[0]:
        return ph
    n = sum(c in "аеиоуъюя" for c in g[0][: g[0].index(ACUTE)])
    p, seen, out = ph.replace("ˈ", ""), 0, ""
    if sum(c in VOW for c in p) != sum(c in "аеиоуъюя" for c in word):
        print("  vowel count differs, kept as is:", word, ph)
        return ph
    for c in p:
        if c in VOW:
            seen += 1
            c = "ˈ" + c.replace("ɐ", "a") if seen == n else "ɐ" if c == "a" and seen > n else c
        out += c
    return out


def phonemes(voice, text, gloss):
    if text in LONE:
        return LONE[text] + "."
    if len(text) == 1:
        text = {"й": "и кратко", "ь": "ер малък"}.get(text, text + "ъ")
    out = []
    for part in re.findall(r"[^.!?]+[.!?]*", text):
        end = re.search(r"[.!?]*$", part).group()[:1] or "."
        words = re.findall(r"[\u0400-\u04ff-]+", part.lower())
        ph = "".join("".join(x) for x in voice.phonemize(" ".join(words))).split()
        if len(ph) != len(words):
            ph = ["".join("".join(x) for x in voice.phonemize(w)) for w in words]
        ph = [stress(p, w, gloss) for p, w in zip(ph, words)]
        if len(words) > 1:  # small words lean on the next one
            for i, w in enumerate(words[:-1]):
                if w == "в":
                    ph[i] = "f" if words[i + 1][0] in "кпстфхцчшщ" else "v"
                elif w in ("от", "до", "на", "ли", "да", "се"):
                    ph[i] = ph[i].replace("ˈ", "")
        out.append(" ".join(ph) + end)
    return " ".join(out)


def synth(voice, ph, slow):
    ids = voice.phonemes_to_ids(list(ph))
    a = voice.phoneme_ids_to_audio(ids, SynthesisConfig(length_scale=slow, noise_scale=0.4, noise_w_scale=0.3))
    a = np.asarray(a[0] if isinstance(a, tuple) else a, dtype=np.float32).squeeze()
    loud = np.where(np.abs(a) > 0.02 * np.abs(a).max())[0]
    a = a[max(0, loud[0] - 400): loud[-1] + 1800]
    a = a / np.abs(a).max() * 0.85
    a[-600:] *= np.linspace(1, 0, 600)
    return np.concatenate([np.zeros(2200, "f"), a, np.zeros(1500, "f")])


def write(a, sr, path):
    pcm = (a * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-", "-b:a", "40k", path], input=pcm, check=True)


if __name__ == "__main__":
    data, gloss = page(sys.argv[1])
    voice = PiperVoice.load(sys.argv[2])
    out = sys.argv[3]
    todo = {k: t for k, t in texts(data, gloss).items() if not os.path.exists(f"{out}/{k}.mp3")}
    for k, t in todo.items():
        ph = phonemes(voice, t, gloss)
        write(synth(voice, ph, 1.7 if len(k) == 1 else 1.12), voice.config.sample_rate, f"{out}/{k}.mp3")
    print(len(todo), "clips made")
