"""Cross-check a volume's OCR against Apple Vision on random leaves outside the training range.
Usage: python verify_ocr.py <vol> <alto_dir> [n_leaves] [train_first train_last]. Reports per-leaf line agreement (fold-equal or >=0.97 similar)."""
import json, os, random, sys, difflib
from agree import pair_lines, classify, fold
from ocrlib import parse_alto
DATA = os.path.expanduser("~/Data/24.01-migne-patrologia")
vol, alto = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 30
lo, hi = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (100, 199)
random.seed(7)
leaves = random.sample([k for k in range(20, 490) if not lo <= k <= hi], n)
rows = []; bad = []
for k in sorted(leaves):
    W, H, lines = parse_alto(open(f"{alto}/{k:04d}.alto.xml").read())
    vis = json.load(open(f"{DATA}/ocr/PL{vol}/vision/patrologiaecur{vol}mign_{k:04d}.json"))
    pr = pair_lines([l for l in lines if len(l.text) > 10], vis, W, H)
    c = [classify(l.text, v["t"]) for l, v, s in pr]
    ok = sum(x != "differ" for x in c); rows.append((k, len(c), ok))
    bad += [(k, l.text, v["t"]) for (l, v, s), x in zip(pr, c) if x == "differ"]
tot = sum(r[1] for r in rows); ok = sum(r[2] for r in rows)
print(f"{len(leaves)} leaves, {tot} paired lines, agree {ok/tot:.3f}")
print("worst leaves:", sorted(((round(o/t, 2), k) for k, t, o in rows if t))[:5])
random.shuffle(bad)
json.dump([{"leaf": k, "ocr": a, "vision": b} for k, a, b in bad[:100]], open(f"{DATA}/ocr/PL{vol}/verify_disputed.json", "w"), ensure_ascii=False, indent=0)
print(len(bad), "disputed lines; sample saved to verify_disputed.json")
