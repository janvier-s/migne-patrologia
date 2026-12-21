"""ALTO training set that keeps Kraken's own line polygons (the path/png set trains on rectangles and fails at inference).
Reuses the labels chosen by build_dataset.py. Usage: python build_alto_dataset.py <vol>  (needs ocr/PL<vol>/dataset/{train,val}/*.gt.txt)"""
import glob, json, os, shutil, sys, tarfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from agree import pair_lines
from ocrlib import parse_alto
DATA = os.path.expanduser("~/Data/24.01-migne-patrologia")
vol = sys.argv[1]; base = f"{DATA}/ocr/PL{vol}"; NS = "http://www.loc.gov/standards/alto/ns-v4#"
ET.register_namespace("", NS)
tar = tarfile.open(f"{base}/alto.tar.gz")
shutil.rmtree(f"{base}/dataset_alto", ignore_errors=True)
for sp in ("train", "val"):
    os.makedirs(f"{base}/dataset_alto/{sp}")
    by_leaf = defaultdict(dict)
    for g in glob.glob(f"{base}/dataset/{sp}/*.gt.txt"):
        n, i = os.path.basename(g)[:-7].split("_"); by_leaf[int(n)][int(i)] = open(g).read().strip()
    nl = 0
    for n, labs in sorted(by_leaf.items()):
        raw = tar.extractfile(f"{n:04d}.alto.xml").read().decode()
        W, H, lines = parse_alto(raw)
        vis = json.load(open(f"{base}/vision/patrologiaecur{vol}mign_{n:04d}.json"))
        pairs = [p for p in pair_lines([l for l in lines if len(l.text) > 10], vis, W, H) if p[1]["w"] * W >= 0.9 * p[0].w]
        # build_labels numbers lines by position in the unfiltered pair list; redo that numbering
        allp = pair_lines([l for l in lines if len(l.text) > 10], vis, W, H)
        keep = {}
        for i, (k, v, s) in enumerate(allp):
            if i in labs and v["w"] * W >= 0.9 * k.w: keep[(k.x, k.y)] = labs[i]
        root = ET.fromstring(raw)
        for tl in list(root.iter(f"{{{NS}}}TextLine")):
            key = (int(float(tl.get("HPOS"))), int(float(tl.get("VPOS"))))
            parent = next(p for p in root.iter() if tl in list(p))
            if key not in keep: parent.remove(tl); continue
            for s in tl.findall(f"{{{NS}}}String"): tl.remove(s)
            ET.SubElement(tl, f"{{{NS}}}String", {"CONTENT": keep[key]}); nl += 1
        ET.ElementTree(root).write(f"{base}/dataset_alto/{sp}/{n:04d}.xml", encoding="utf-8", xml_declaration=True)
    print(sp, len(by_leaf), "pages", nl, "lines")
