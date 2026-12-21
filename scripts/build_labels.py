"""Per-line training candidates: crop each Kraken line, read it with Apple Vision (box match) and Tesseract-Latin (crop),
classify agreement. Usage: python build_labels.py <vol> <first> <last>   (run with the ocr venv python)"""
import json, os, subprocess, sys, tarfile, tempfile
from multiprocessing import Pool
from PIL import Image
from agree import pair_lines, classify, fold
from ocrlib import parse_alto

DATA = os.path.expanduser("~/Data/24.01-migne-patrologia")
TESSDATA = DATA + "/tessdata"
PAD = 6

def tess_line(img):
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        img.convert("L").save(f.name)
        r = subprocess.run(["tesseract", f.name, "-", "-l", "lat", "--psm", "7"], capture_output=True, text=True,
                           env={**os.environ, "TESSDATA_PREFIX": TESSDATA})
    return " ".join(r.stdout.split())

def do_leaf(args):
    vol, n = args
    base = f"{DATA}/ocr/PL{vol}"
    tar = tarfile.open(f"{base}/alto.tar.gz")
    W, H, lines = parse_alto(tar.extractfile(f"{n:04d}.alto.xml").read().decode())
    vis = json.load(open(f"{base}/vision/patrologiaecur{vol}mign_{n:04d}.json"))
    page = Image.open(f"{DATA}/archive-items/PL{vol}/patrologiaecur{vol}mign_jp2/patrologiaecur{vol}mign_{n:04d}.jp2")
    out_dir = f"{base}/lines"; os.makedirs(out_dir, exist_ok=True)
    rows = []
    for i, (k, v, s) in enumerate(pair_lines([l for l in lines if len(l.text) > 10], vis, W, H)):
        # Vision line must cover the Kraken line width, else it was cut short
        if v["w"] * W < 0.9 * k.w: continue
        crop = page.crop((max(0, k.x - PAD), max(0, k.y - PAD), min(W, k.x + k.w + PAD), min(H, k.y + k.h + PAD)))
        name = f"{n:04d}_{i:03d}.png"; crop.save(f"{out_dir}/{name}")
        t = tess_line(crop)
        rows.append({"img": name, "leaf": n, "vision": v["t"], "tess": t, "kraken": k.text,
                     "vt": classify(v["t"], t), "vk": classify(v["t"], k.text)})
    return rows

if __name__ == "__main__":
    vol, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    with Pool(6) as p: res = p.map(do_leaf, [(vol, n) for n in range(a, b + 1)])
    out = f"{DATA}/ocr/PL{vol}/labels_{a}_{b}.jsonl"
    with open(out, "w") as f:
        for r in res:
            for x in r: f.write(json.dumps(x, ensure_ascii=False) + "\n")
    import collections
    print(collections.Counter(x["vt"] for r in res for x in r))
