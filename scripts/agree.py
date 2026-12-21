"""Match Kraken ALTO lines with Apple Vision lines by box overlap and keep the lines where both agree."""
import json, re, sys, tarfile, difflib
from ocrlib import parse_alto

def fold(s):
    s = s.lower().replace("æ", "ae").replace("œ", "oe").replace("ſ", "s").replace("j", "i").replace("v", "u")
    return re.sub(r"[^a-z0-9]", "", s)

def iou(a, b):
    ax2, ay2, bx2, by2 = a[0] + a[2], a[1] + a[3], b[0] + b[2], b[1] + b[3]
    iw = min(ax2, bx2) - max(a[0], b[0]); ih = min(ay2, by2) - max(a[1], b[1])
    if iw <= 0 or ih <= 0: return 0.0
    i = iw * ih
    return i / (a[2] * a[3] + b[2] * b[3] - i)

def pair_lines(kraken, vision, W, H, min_iou=0.4):
    """kraken: [Line]; vision: [{t,x,y,w,h}] normalised. Returns [(Line, vision_dict, iou)] best match per Kraken line."""
    out = []
    for k in kraken:
        kb = (k.x / W, k.y / H, k.w / W, k.h / H)
        best = max(vision, key=lambda v: iou(kb, (v["x"], v["y"], v["w"], v["h"])), default=None)
        if best is None: continue
        s = iou(kb, (best["x"], best["y"], best["w"], best["h"]))
        if s >= min_iou: out.append((k, best, s))
    return out

def classify(k_text, v_text, thresh=0.97):
    if k_text == v_text: return "exact"
    fk, fv = fold(k_text), fold(v_text)
    if fk and fk == fv: return "folded"
    if fk and difflib.SequenceMatcher(None, fk, fv).ratio() >= thresh: return "near"
    return "differ"

if __name__ == "__main__":
    import collections
    tar = tarfile.open(sys.argv[1]); vdir = sys.argv[2]; leaves = [int(x) for x in sys.argv[3:]]
    c = collections.Counter()
    for n in leaves:
        W, H, lines = parse_alto(tar.extractfile(f"{n:04d}.alto.xml").read().decode())
        v = json.load(open(f"{vdir}/patrologiaecur44mign_{n:04d}.json"))
        for k, vv, s in pair_lines([l for l in lines if len(l.text) > 10], v, W, H):
            c[classify(k.text, vv["t"])] += 1
    print(dict(c))
