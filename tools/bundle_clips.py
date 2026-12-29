"""Pack audio/*.mp3 into clips.json for the page. Usage: python3 bundle_clips.py <audio-dir> <clips.json>"""
import base64, glob, json, os, sys
d = {os.path.basename(f)[:-4]: base64.b64encode(open(f, "rb").read()).decode() for f in sorted(glob.glob(sys.argv[1] + "/*.mp3"))}
json.dump(d, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(d), "clips,", os.path.getsize(sys.argv[2]) // 1024, "KB")
