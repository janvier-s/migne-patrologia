"""Build the PL volume table from archive.org: which volumes have an open (non-lending) scan, how big."""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

UA = "migne-volume-table/0.1 (research tool)"


def parse_volumes(s) -> list[int]:
    if not s or not isinstance(s, str):
        return []
    out = []
    for part in re.split(r"[;,]", s):
        part = part.strip().lstrip("v. ").strip()
        m = re.fullmatch(r"(\d+)\s*-\s*(\d+)", part)
        if m and int(m.group(2)) >= int(m.group(1)):
            out += list(range(int(m.group(1)), int(m.group(2)) + 1))
        elif re.match(r"\d+", part):
            out.append(int(re.match(r"\d+", part).group()))
    return sorted(set(out))


def is_latina(title: str) -> bool:
    t = title.lower()
    return "latina" in t and not re.search(r"gr(ae|æ)ca", t)


def rank(cands: list[dict]) -> list[dict]:
    return sorted(cands, key=lambda c: (c["restricted"], -(c.get("imagecount") or 0), len(c["volumes"])))


def _json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return json.loads(urllib.request.urlopen(req, timeout=90).read())


def search_all(rows=1000):
    q = 'title:(patrologiae cursus completus) AND mediatype:texts'
    fl = "&".join(f"fl[]={f}" for f in ("identifier", "title", "volume", "imagecount", "access-restricted-item", "year"))
    url = f"https://archive.org/advancedsearch.php?q={urllib.parse.quote(q)}&{fl}&rows={rows}&output=json"
    return _json(url)["response"]["docs"]


def build() -> dict:
    cands = []
    for d in search_all():
        title = d["title"] if isinstance(d["title"], str) else " ".join(d["title"])
        if not is_latina(title):
            continue
        vols = parse_volumes(d.get("volume") if isinstance(d.get("volume"), str) else None)
        cands.append({"id": d["identifier"], "title": title[:90], "volumes": vols, "imagecount": int(d.get("imagecount") or 0),
                      "restricted": bool(d.get("access-restricted-item")), "year": d.get("year")})
    table = {v: [] for v in range(1, 222)}
    for c in cands:
        if 0 < len(c["volumes"]) <= 6:
            for v in c["volumes"]:
                if v in table:
                    table[v].append(c)
    return {str(v): rank(cs) for v, cs in table.items()}


if __name__ == "__main__":
    t = build()
    out = Path(__file__).resolve().parents[1] / "docs/volume-table.json"
    out.write_text(json.dumps(t, indent=1))
    have = [v for v, cs in t.items() if any(not c["restricted"] for c in cs)]
    only_lent = [v for v, cs in t.items() if cs and all(c["restricted"] for c in cs)]
    none = [v for v, cs in t.items() if not cs]
    print(f"open: {len(have)}  lending-only: {len(only_lent)}  none found: {len(none)}", file=sys.stderr)
