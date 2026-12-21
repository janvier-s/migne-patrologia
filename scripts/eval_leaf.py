"""Word agreement of a Kraken model vs a reference text on one leaf. Usage: python eval_leaf.py <model.mlmodel> <leaf> <ref.txt>
Words >=3 letters, folded (ae/oe/j/long-s); score = share of reference words found in the OCR word multiset."""
import re, subprocess, sys, tempfile, collections
from pathlib import Path
KRAKEN = Path.home() / ".venvs/ocr/bin/kraken"
JP2 = Path.home() / "Data/24.01-migne-patrologia/archive-items/PL44/patrologiaecur44mign_jp2"

def words(s):
    s = s.lower().replace("æ", "ae").replace("œ", "oe").replace("ſ", "s").replace("j", "i")
    return [w for w in re.findall(r"[a-z]+", s) if len(w) >= 3]

def agreement(ocr, ref):
    a, r = collections.Counter(words(ocr)), words(ref)
    hit = 0
    for w in r:
        if a[w] > 0: a[w] -= 1; hit += 1
    return hit / max(len(r), 1)

if __name__ == "__main__":
    model, leaf, ref = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    img = sorted(JP2.glob(f"*_{leaf:04d}.jp2"))[0]
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "o.txt"
        subprocess.run([str(KRAKEN), "-i", str(img), str(out), "segment", "-bl", "ocr", "-m", model], check=True, capture_output=True)
        txt = out.read_text()
    print(f"leaf {leaf} word agreement {agreement(txt, open(ref).read()):.3f}")
