"""Training set for ketos: agreed lines (label = Vision text) + agent-transcribed lines. Usage: python build_dataset.py <vol> <labels.jsonl>"""
import json, os, shutil, sys, glob
DATA = os.path.expanduser("~/Data/24.01-migne-patrologia")
vol, labels = sys.argv[1], sys.argv[2]; base = f"{DATA}/ocr/PL{vol}"
rows = [json.loads(l) for l in open(labels)]
gt = {}  # img -> (text, source)
for r in rows:
    if r["vt"] in ("exact", "folded", "near"): gt[r["img"]] = (r["vision"], "agree")
idx = json.load(open(f"{base}/sheets/index.json")) if os.path.exists(f"{base}/sheets/index.json") else {}
for f in glob.glob(f"{base}/sheets/out/sheet*.json"):
    s = os.path.basename(f)[:-5]
    try: out = json.load(open(f))
    except Exception: continue
    for e in idx.get(s, []):
        t = out.get(f"{e['n']:02d}")
        if t and "[?]" not in t: gt[e["img"]] = (t.strip(), "agent")
ds = f"{base}/dataset"; shutil.rmtree(ds, ignore_errors=True)
for sp in ("train", "val"): os.makedirs(f"{ds}/{sp}")
n = {"train": 0, "val": 0, "agree": 0, "agent": 0}
for img, (t, src) in gt.items():
    leaf = int(img[:4]); sp = "val" if leaf % 20 == 7 else "train"
    shutil.copy(f"{base}/lines/{img}", f"{ds}/{sp}/{img}")
    open(f"{ds}/{sp}/{img[:-4]}.gt.txt", "w").write(t); n[sp] += 1; n[src] += 1
print(n)
