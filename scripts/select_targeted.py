"""Pick lines the fine-tuned model probably gets wrong (words missing from a Latin lexicon), half footnote-size, and make
contact sheets for transcription. Usage: python select_targeted.py <vol> <alto_dir> <n_footnote> <n_body> [per_sheet]
Lexicon = Tesseract lat wordlist + words seen >=3 times in the volume's own OCR (names, rare forms). Words folded (ae/oe/j/v)."""
import collections, json, os, random, re, statistics, subprocess, sys, tempfile, shutil
from PIL import Image, ImageDraw
from ocrlib import parse_alto
DATA = os.path.expanduser("~/Data/24.01-migne-patrologia")
vol, alto, nfn, nbody = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); per = int(sys.argv[5]) if len(sys.argv) > 5 else 20
base = f"{DATA}/ocr/PL{vol}"; PAD = 6
def fold(w): return w.lower().replace("æ", "ae").replace("œ", "oe").replace("ſ", "s").replace("j", "i").replace("v", "u")
def toks(s): return [fold(w) for w in re.findall(r"[^\W\d_]{3,}", s)]
d = tempfile.mkdtemp(); subprocess.run(["combine_tessdata", "-u", f"{DATA}/tessdata/lat.traineddata", f"{d}/lat."], capture_output=True)
subprocess.run(["dawg2wordlist", f"{d}/lat.lstm-unicharset", f"{d}/lat.lstm-word-dawg", f"{d}/wl.txt"], capture_output=True, check=True)
lex = {fold(w.strip()) for w in open(f"{d}/wl.txt", encoding="utf-8")}; shutil.rmtree(d)
leaves = {}; cnt = collections.Counter()
for f in sorted(os.listdir(alto)):
    if f.endswith(".alto.xml"):
        n = int(f[:4]); W, H, ls = parse_alto(open(f"{alto}/{f}", encoding="utf-8", errors="ignore").read()); leaves[n] = (W, H, ls)
        for l in ls: cnt.update(toks(l.text))
lex |= {w for w, c in cnt.items() if c >= 3}
held = lambda n: 100 <= n <= 199 or n % 20 == 7 or n in (333, 400)
fn, body = [], []
for n, (W, H, ls) in leaves.items():
    if held(n) or n < 10 or n > 497: continue
    txt = [l for l in ls if len(l.text) > 10 and l.y > 0.1 * H]
    if len(txt) < 10: continue
    med = statistics.median(l.h for l in txt)
    for l in txt:
        oov = [w for w in toks(l.text) if w not in lex]
        if oov: (fn if l.h < 0.8 * med else body).append((n, l, oov))
print(f"lexicon {len(lex)}; flagged footnote lines {len(fn)}, body lines {len(body)}")
rnd = random.Random(3); rnd.shuffle(fn); rnd.shuffle(body)
pick = fn[:nfn] + body[:nbody]; rnd.shuffle(pick)
os.makedirs(f"{base}/lines_t", exist_ok=True); os.makedirs(f"{base}/sheets_t/out", exist_ok=True); index = {}; cands = []
pages = {}
for s in range(0, len(pick), per):
    chunk = pick[s:s + per]; ims = []; ent = []
    for i, (n, l, oov) in enumerate(chunk):
        W, H, _ = leaves[n]
        if n not in pages: pages[n] = Image.open(f"{DATA}/archive-items/PL{vol}/patrologiaecur{vol}mign_jp2/patrologiaecur{vol}mign_{n:04d}.jp2")
        im = pages[n].crop((max(0, l.x - PAD), max(0, l.y - PAD), min(W, l.x + l.w + PAD), min(H, l.y + l.h + PAD)))
        name = f"{n:04d}_{l.x}_{l.y}.png"; im.save(f"{base}/lines_t/{name}"); ims.append(im.convert("L"))
        ent.append({"n": i + 1, "img": name, "leaf": n, "x": l.x, "y": l.y, "ocr": l.text, "oov": oov})
    Wd = max(i.width for i in ims) + 90; Hd = sum(i.height + 8 for i in ims)
    sh = Image.new("L", (Wd, Hd), 255); dr = ImageDraw.Draw(sh); y = 0
    for e, im in zip(ent, ims):
        dr.text((4, y + im.height // 2 - 5), f"#{e['n']:02d}", fill=0); sh.paste(im, (80, y)); y += im.height + 8
    k = s // per; sh.save(f"{base}/sheets_t/sheet{k:02d}.png"); index[f"sheet{k:02d}"] = ent
json.dump(index, open(f"{base}/sheets_t/index.json", "w"), ensure_ascii=False, indent=1)
print(len(index), "sheets,", len(pick), "lines")
