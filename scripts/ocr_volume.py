"""OCR a range of leaves of one downloaded volume with Kraken, in parallel, resumable. Output: one ALTO file per leaf.

usage: python3 ocr_volume.py <jp2_dir> <out_dir> --first 100 --last 111 [--workers 4] [--model PATH]
"""
import argparse
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

KRAKEN = Path.home() / ".venvs/ocr/bin/kraken"
DEFAULT_MODEL = Path.home() / "Library/Application Support/htrmopo/b259db77-357e-5104-a692-fb5b48b69de2/acdc_tau090.mlmodel"


def leaf_path(jp2_dir: Path, k: int) -> Path:
    hits = sorted(jp2_dir.glob(f"*_{k:04d}.jp2"))
    if not hits:
        raise FileNotFoundError(f"leaf {k} not in {jp2_dir}")
    return hits[0]


def ocr_leaf(args) -> tuple[int, str]:
    jp2_dir, out_dir, k, model = args
    out = Path(out_dir) / f"{k:04d}.alto.xml"
    if out.exists():
        return k, "skip"
    tmp = out.with_suffix(".part")
    r = subprocess.run([str(KRAKEN), "-a", "-i", str(leaf_path(Path(jp2_dir), k)), str(tmp), "segment", "-bl", "ocr", "-m", str(model)],
                       capture_output=True, text=True)
    if r.returncode != 0 or not tmp.exists():
        return k, "FAIL " + r.stderr[-200:]
    tmp.rename(out)  # only complete files count as done
    return k, "ok"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("jp2_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--first", type=int, required=True)
    ap.add_argument("--last", type=int, required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--model", default=str(DEFAULT_MODEL))
    a = ap.parse_args(argv)
    Path(a.out_dir).mkdir(parents=True, exist_ok=True)
    jobs = [(a.jp2_dir, a.out_dir, k, a.model) for k in range(a.first, a.last + 1)]
    with ProcessPoolExecutor(a.workers) as ex:
        for k, status in ex.map(ocr_leaf, jobs):
            print(k, status, flush=True)


if __name__ == "__main__":
    main()
