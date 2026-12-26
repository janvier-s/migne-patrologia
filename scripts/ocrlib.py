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


def order_columns(lines: list[Line], page_w: int, page_h: int, header_band: float = HEADER_BAND) -> dict[str, list[Line]]:
    out = {"header": [], "left": [], "right": [], "full": []}
    for l in lines:
        if not l.text.strip():
            continue
        if l.y < header_band * page_h:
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
    votes = {}  # leaf -> offsets suggested by its left and right numbers (two independent readings)
    for k, pair in obs.items():
        if not pair:
            continue
        l, r = pair
        ds = ([l - 2 * k] if l is not None else []) + ([r - 1 - 2 * k] if r is not None else [])
        if ds:
            votes[k] = ds
    out = {}
    for t in leaves:
        weight, count = defaultdict(float), defaultdict(int)
        for k, ds in votes.items():
            if abs(k - t) <= window:
                for d in ds:
                    weight[d] += 1.0 / (1 + abs(k - t))
                    count[d] += 1
        good = [d for d in weight if count[d] >= min_votes]
        if not good:
            out[t] = None
            continue
        d = max(good, key=weight.get)
        out[t] = (2 * t + d, 2 * t + d + 1)
    return out


CORNER_ZONE = 450      # px from the page edge where a column number may sit
CORNER_MAX_W = 130     # column numbers are narrow
CORNER_MAX_CHARS = 5   # empty (Greek base model) or a short misread numeral (fine-tuned model)
CORNER_BAND = 0.10     # and in the top 10%
HEADER_TOL = 35        # px a header line may stray from the (tilted) row between the two corner boxes


def corner_boxes(lines: list[Line], page_w: int, page_h: int):
    """The (left, right) empty narrow lines in the top corners: Migne's column numbers, unread by text models."""
    def pick(cands):
        return min(cands, key=lambda l: l.y) if cands else None
    top = [l for l in lines if len(l.text.strip()) <= CORNER_MAX_CHARS and l.w <= CORNER_MAX_W and l.y < CORNER_BAND * page_h]
    left = pick([l for l in top if l.x < CORNER_ZONE])
    right = pick([l for l in top if l.x + l.w > page_w - CORNER_ZONE])
    return left, right


def split_header(lines: list[Line], page_w: int, page_h: int) -> tuple[list[Line], list[Line]]:
    """Running head = lines near the row joining the two corner boxes (follows page tilt); the rest is body."""
    left, right = corner_boxes(lines, page_w, page_h)
    if not (left and right):
        return [], list(lines)
    (x0, y0), (x1, y1) = (left.x + left.w / 2, left.y + left.h / 2), (right.x + right.w / 2, right.y + right.h / 2)
    header, body = [], []
    for l in lines:
        cx, cy = l.x + l.w / 2, l.y + l.h / 2
        row_y = y0 + (y1 - y0) * (cx - x0) / (x1 - x0) if x1 != x0 else y0
        (header if abs(cy - row_y) <= HEADER_TOL else body).append(l)
    return header, body
