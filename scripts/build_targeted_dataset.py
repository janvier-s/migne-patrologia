"""Add agent-transcribed targeted lines (select_targeted.py sheets_t) to the ALTO training set, with the existing
dataset_alto lines as the base. Usage: python build_targeted_dataset.py <vol> <alto_dir>
Writes ocr/PL<vol>/dataset_alto2/{train,val}: val is copied unchanged (held-out leaves never get targeted lines)."""
import glob, json, os, shutil, sys
import xml.etree.ElementTree as ET
DATA = os.path.expanduser("~/Data/24.01-migne-patrologia"); NS = "http://www.loc.gov/standards/alto/ns-v4#"
ET.register_namespace("", NS)
vol, alto = sys.argv[1], sys.argv[2]; base = f"{DATA}/ocr/PL{vol}"
idx = json.load(open(f"{base}/sheets_t/index.json")); lab = {}
for f in glob.glob(f"{base}/sheets_t/out/sheet*.json"):
    s = os.path.basename(f)[:-5]
    try: out = json.load(open(f))
    except Exception: continue
    for e in idx.get(s, []):
        t = (out.get(f"{e['n']:02d}") or "").strip()
        if t and "[?]" not in t: lab.setdefault(e["leaf"], {})[(e["x"], e["y"])] = t
dst = f"{base}/dataset_alto2"; shutil.rmtree(dst, ignore_errors=True); shutil.copytree(f"{base}/dataset_alto/val", f"{dst}/val")
shutil.copytree(f"{base}/dataset_alto/train", f"{dst}/train"); n = 0
for leaf, d in lab.items():
    root = ET.fromstring(open(f"{alto}/{leaf:04d}.alto.xml", encoding="utf-8", errors="ignore").read())
    for tl in list(root.iter(f"{{{NS}}}TextLine")):
        key = (int(float(tl.get("HPOS"))), int(float(tl.get("VPOS"))))
        parent = next(p for p in root.iter() if tl in list(p))
        if key not in d: parent.remove(tl); continue
        for s in tl.findall(f"{{{NS}}}String"): tl.remove(s)
        ET.SubElement(tl, f"{{{NS}}}String", {"CONTENT": d[key]}); n += 1
    ET.ElementTree(root).write(f"{dst}/train/{leaf:04d}_t.xml", encoding="utf-8", xml_declaration=True)
print(n, "targeted lines on", len(lab), "leaves added")
