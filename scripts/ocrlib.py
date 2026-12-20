"""Column-aware handling of Kraken ALTO output for Migne pages, and column-number inference across leaves."""
import xml.etree.ElementTree as ET
from collections import defaultdict
from dataclasses import dataclass

NS = {"a": "http://www.loc.gov/standards/alto/ns-v4#"}
HEADER_BAND = 0.07   # top 7% of the page = running head (column numbers + title)
FULL_WIDTH = 0.6     # a body line wider than this fraction of the page is not split by column


@dataclass(frozen=True)
class Line:
    x: int
    y: int
    w: int
    h: int
    text: str
    conf: float


def parse_alto(xml: str) -> tuple[int, int, list[Line]]:
    root = ET.fromstring(xml)
    page = root.find(".//a:Page", NS)
    lines = []
    for tl in root.iterfind(".//a:TextLine", NS):
        words = [s for s in tl.iterfind("a:String", NS) if s.get("CONTENT")]
        confs = [float(s.get("WC")) for s in words if s.get("WC")]
        lines.append(Line(int(float(tl.get("HPOS"))), int(float(tl.get("VPOS"))), int(float(tl.get("WIDTH"))),
                          int(float(tl.get("HEIGHT"))), " ".join(s.get("CONTENT") for s in words),
                          sum(confs) / len(confs) if confs else 0.0))
    return int(page.get("WIDTH")), int(page.get("HEIGHT")), lines


def order_columns(lines: list[Line], page_w: int, page_h: int) -> dict[str, list[Line]]:
    out = {"header": [], "left": [], "right": [], "full": []}
    for l in lines:
        if not l.text.strip():
            continue
        if l.y < HEADER_BAND * page_h:
            out["header"].append(l)
        elif l.w > FULL_WIDTH * page_w:
            out["full"].append(l)
        else:
            out["left" if l.x + l.w / 2 < page_w / 2 else "right"].append(l)
    out["header"].sort(key=lambda l: l.x)
    for k in ("left", "right", "full"):
        out[k].sort(key=lambda l: l.y)
    return out


def infer_columns(obs: dict, leaves, window: int = 12, min_votes: int = 3) -> dict:
    """Each leaf carries two consecutive columns (2k+d, 2k+d+1). Vote on the offset d from the noisy header
    numbers of nearby leaves; leaves without enough agreeing neighbours stay None (fail closed)."""
    votes = {}
    for k, pair in obs.items():
        if not pair:
            continue
        l, r = pair
        d = (l - 2 * k) if l is not None else ((r - 1 - 2 * k) if r is not None else None)
        if d is not None:
            votes[k] = d
    out = {}
    for t in leaves:
        weight, count = defaultdict(float), defaultdict(int)
        for k, d in votes.items():
            if abs(k - t) <= window:
                weight[d] += 1.0 / (1 + abs(k - t))
                count[d] += 1
        good = [d for d in weight if count[d] >= min_votes]
        if not good:
            out[t] = None
            continue
        d = max(good, key=weight.get)
        out[t] = (2 * t + d, 2 * t + d + 1)
    return out
