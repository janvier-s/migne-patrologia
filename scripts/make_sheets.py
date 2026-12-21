"""Contact sheets of disputed lines for an agent to transcribe. Usage: python make_sheets.py <vol> <labels.jsonl> <n_sheets> [per_sheet]"""
import json, os, random, sys
from PIL import Image, ImageDraw
from agree import fold
import difflib
DATA = os.path.expanduser("~/Data/24.01-migne-patrologia")
vol, labels, nsheets = sys.argv[1], sys.argv[2], int(sys.argv[3]); per = int(sys.argv[4]) if len(sys.argv) > 4 else 20
base = f"{DATA}/ocr/PL{vol}"; rows = [json.loads(l) for l in open(labels)]
cand = [r for r in rows if r["vt"] == "differ" and r["tess"] and
        0.7 <= difflib.SequenceMatcher(None, fold(r["vision"]), fold(r["tess"])).ratio() < 0.97]
random.Random(1).shuffle(cand); cand = cand[: nsheets * per]
out = f"{base}/sheets"; os.makedirs(out, exist_ok=True); index = {}
for s in range(nsheets):
    chunk = cand[s * per:(s + 1) * per]
    if not chunk: break
    ims = [Image.open(f"{base}/lines/{r['img']}").convert("L") for r in chunk]
    W = max(i.width for i in ims) + 90; H = sum(i.height + 8 for i in ims)
    sheet = Image.new("L", (W, H), 255); d = ImageDraw.Draw(sheet); y = 0
    for n, (r, im) in enumerate(zip(chunk, ims)):
        d.text((4, y + im.height // 2 - 5), f"#{n+1:02d}", fill=0); sheet.paste(im, (80, y)); y += im.height + 8
    sheet.save(f"{out}/sheet{s:02d}.png")
    index[f"sheet{s:02d}"] = [{"n": n + 1, "img": r["img"], "vision": r["vision"], "tess": r["tess"]} for n, r in enumerate(chunk)]
json.dump(index, open(f"{out}/index.json", "w"), ensure_ascii=False, indent=1)
print(len(index), "sheets,", sum(map(len, index.values())), "lines")
