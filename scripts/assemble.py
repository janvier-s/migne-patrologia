"""Turn a volume's per-leaf ALTO files into column-ordered pages with Migne column numbers and an index."""
import json
from pathlib import Path

from ocrlib import infer_columns, order_columns, parse_alto, split_header


def assemble_leaf(leaf: int, alto_xml: str, cols) -> dict:
    W, H, lines = parse_alto(alto_xml)
    header, body = split_header(lines, W, H)
    pg = order_columns(body, W, H, header_band=0.0)
    confs = [l.conf for l in body if l.text.strip()]
    return {
        "leaf": leaf,
        "columns": {"left": cols[0] if cols else None, "right": cols[1] if cols else None},
        "header": " ".join(l.text for l in sorted(header, key=lambda l: l.x) if l.text),
        "text": {k: [l.text for l in pg[k]] for k in ("left", "right", "full")},
        "mean_conf": round(sum(confs) / len(confs), 3) if confs else None,
        "n_lines": len(confs),
    }


def column_index(pages: list[dict]) -> dict[int, int]:
    idx = {}
    for p in pages:
        for side in ("left", "right"):
            c = p["columns"][side]
            if c is not None:
                idx[c] = p["leaf"]
    return idx


def build_volume(jp2_dir: Path, alto_dir: Path, out_dir: Path, first: int, last: int) -> list[dict]:
    from read_corners import read_corners
    obs = read_corners(jp2_dir, alto_dir, first, last)
    cols = infer_columns(obs, range(first, last + 1))
    pages = [assemble_leaf(k, (alto_dir / f"{k:04d}.alto.xml").read_text(), cols[k])
             for k in range(first, last + 1) if (alto_dir / f"{k:04d}.alto.xml").exists()]
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "pages.jsonl").write_text("\n".join(json.dumps(p, ensure_ascii=False) for p in pages) + "\n")
    (out_dir / "column_index.json").write_text(json.dumps({str(c): l for c, l in sorted(column_index(pages).items())}, indent=0))
    return pages


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("jp2_dir"); ap.add_argument("alto_dir"); ap.add_argument("out_dir")
    ap.add_argument("--first", type=int, required=True); ap.add_argument("--last", type=int, required=True)
    a = ap.parse_args()
    pages = build_volume(Path(a.jp2_dir), Path(a.alto_dir), Path(a.out_dir), a.first, a.last)
    known = sum(1 for p in pages if p["columns"]["left"] is not None)
    print(f"{len(pages)} pages, {known} with column numbers")
