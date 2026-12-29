"""Turn files in recordings/ into clips. A recording named котарак.m4a replaces audio/котарак.mp3."""
import glob, os, subprocess, unicodedata
from make_clips import norm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRIM = "silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.05"
for f in glob.glob(ROOT + "/recordings/*"):
    stem, ext = os.path.splitext(os.path.basename(f))
    if ext.lower() not in (".m4a", ".mp3", ".wav", ".aac", ".ogg", ".webm", ".mp4"):
        continue
    key = norm(unicodedata.normalize("NFC", stem))
    # trim both ends, even out the volume, and leave a moment of quiet first so phones don't clip the start
    chain = f"{TRIM},areverse,{TRIM},areverse,loudnorm=I=-18:TP=-2,adelay=100:all=1"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vn", "-af", chain, "-ar", "22050", "-ac", "1", "-b:a", "48k", f"{ROOT}/audio/{key}.mp3"], check=True)
    print("recording:", key)
