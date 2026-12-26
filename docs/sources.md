# Source-recovery: resources log

Findings from the 2026-12-20 research session. Verified = I opened it; claimed = taken from a search
snippet or a subagent summary. Update this file when something is verified or ruled out.

## Patrologia Graeca (PG), Greek OCR
- Paper: Vidal-Gorène & Kindt, *The Patrologia Graeca Corpus* (LREC 2026), https://arxiv.org/abs/2603.09470.
  Greek columns only; YOLO layout + line detection + CRNN fine-tuned on PG pages; **CER 1.05%** on a
  30-page test set (Tesseract 11.57%, Transkribus 19th-c. Greek 6.14%). No Latin OCR rate reported. (claimed, summary)
- Repo: https://github.com/calfa-co/Patrologia-Graeca. CC BY 4.0. **33 volumes** of aligned OCR text so far
  (PG003, 005, 006, 008, 009, 016_3, 021, 042, 067, 071, 073, 087_1, 101, 107, 109, 112, 113, 118, 121-126,
  134, 139, 146, 148, 151, 153, 155, 157, 158). `models/` holds only `REG-YOLOv12s.pt` (layout detector, 19 MB; verified via gh api), no text-recognition weights. Page markers
  "from the PDF", not confirmed to equal Migne columns. (claimed)
- Zenodo: https://zenodo.org/records/15780625 (PG.zip, 47.8 MB, Sketch Engine XML); tagged V3
  https://zenodo.org/records/19915273; ground truth https://zenodo.org/records/20008699. (claimed)
- Searchable corpus: https://www.gregoriproject.com
- Open Patrologia Graeca (Perseus/OGL): https://sites.tufts.edu/perseusupdates/?p=801 (not checked)

## Patrologia Latina (PL)
- No open OCR corpus found on Zenodo/GitHub.
- Internet Archive full set (Tesseract 5 OCR, ~2.7 GB, noisy): https://archive.org/details/patrologia-latina_1-221
- Corpus Corporum (Zurich): https://mlat.uzh.ch (already used on 32 quotes)
- Leipzig Open Greek and Latin: reported to hold an XML PL (not verified).
- Patrologia Latina Database: commercial, subscription.

## Kraken models (HTRMoPo; list with `kraken list --recognition --language lat|grc`)
- Kraken 7.1.1 at `~/.venvs/ocr/bin/kraken` (not on PATH; `find_kraken()` in scripts/recovery/migne.py).
- CATMuS-Print (Fondue large) downloaded at `~/Library/Application Support/htrmopo/d96caf7a-.../`. Chosen on
  2026-10-31 for Calmet from its description (16th c.+ print), never benchmarked. Douay-Rheims fine-tunes in
  `~/Data/21.03-facsimiles/kraken-spike/models/`.
- Polytonic Greek print models (CC-BY-4.0, trained on 3,351 editions, mixed Greek/Latin lines):
  zenodo 22232480, 22232579, 23999544.
- Arabic models (Apache-2.0): zenodo 20642057, 21788403, 21788405, 21788410, 24602222 (for later).
- No model found trained on 19th-c. Latin print / Migne PL.
- OCR of 19th-c. classical commentaries (Ciaconna, Kraken): https://arxiv.org/abs/2110.06817

## Open questions
- (answered) PG repo models/ has the layout YOLO only, no recogniser; it could help split Greek/Latin columns.
- Does a PG-trained model read PL type (same Migne press)?

## OCR model benchmark, 2026-12-20 (scripts/recovery/experiments/ocr_bench.py)
7 real PG pages (scans from the Scholarios image host; page mapping verified because the site's own OCR of the page
contains the quote's Greek). Score = mean best fuzzy match of the quote's hand-verified text inside the page OCR
(accents stripped; 1.0 = perfect; capped below 1 where a quote straddles a column or page break).

| model | Latin (Migne's Latin column) | Greek |
|---|---|---|
| catmus-print-fondue-large | 0.85 | 0.33 |
| greek-acdc (zenodo 22232480, 23 MB) | 0.84 | 0.83 |
| greek-ppocr (zenodo 22232579) | 0.84 | 0.83 |
| greek-cllg (zenodo 23999544) | 0.84 | 0.83 |

Clean pages (quote wholly on the page): all Greek models 0.94-0.95 on BOTH Latin and Greek; CATMuS 0.94-0.95 Latin, 0.30-0.47 Greek.
Caveats: n=7; Latin here is PG's Latin column, not PL; metric is forgiving (no accents); one default segmenter
(`segment -bl`) for all. Next: repeat on real PL pages; check column reading order; fine-tune only if needed.

### PL benchmark attempt (2026-12-20): NOT valid yet
Three failures, none about the models: (1) archive.org `page/nK.png` returns a ~260 KB placeholder when throttled
(use >= 4 s pacing + size/md5 checks); (2) some items' `_djvu.txt` has no form-feed page breaks (e.g.
patrologiaecurs240unkngoog: whole book = one "leaf"), so text-search-to-leaf mapping gives leaf 0 = Google disclaimer
page; (3) leaf index in `_djvu.txt` is not always the image index. A PL page scored 0.3 on every model because the
image was the disclaimer page. Possible fixes: archive.org full-text-search API (returns page indexes), item's
`_hocr_searchtext.txt.gz`, or hand-picked page numbers from the user.
Possible data note: quote #485 (`PL.23.327`) matched a scan page headed *De viris illustribus*, cols 641-642 of PL 23.

## Location findings (2026-12-20, while seeding the pilot)
- la.wikisource `prop=extracts` is empty for Patrologia pages; use wikitext (`prop=revisions`). Fixed in fetch.py.
- Migne columns appear as bare inline numbers only on some pages (De Abraham, PL 14: 72 markers, cols 281-352, header
  "Patrologia Latina/14"). Cassian *De incarnatione Christi* (PL 50) has none. `markers.py` fails closed (needs a run of >=5).
- Only 3 of the 783 are la.wikisource + PL with a `migne` ref, and none has markers, so the marker method is untested against
  hand-verified refs. Where a text has no markers the column must come from the Migne page (PG: Scholarios; PL: OCR).
- mlat.uzh.ch (Corpus Corporum) is a JS app (BaseX interface), not plain HTML; needs its API.
- augustinus.it letters: `https://www.augustinus.it/latino/lettere/lettera_054_testo.htm` (latin-1), clean Latin with
  paragraph numbering "1. 1." (chapter. section); no Migne columns. Augustine citations (54:1:1) map to this directly.
- Pilot composition (67): Irenaeus 10, Augustine ~14 (Letters 6, Handbook 3, Tractates, Holy Virginity...), Dionysius of Corinth 4
  (via Eusebius HE), creeds/councils ~11, then singletons.

## Fine-tuned model: PL 44 Latin print (2026-12-21)
- Model: `~/Data/24.01-migne-patrologia/models/pl44_polytonic_ft.safetensors` (checkpoints `models/pl44alto/`), use with `kraken ... segment -bl ocr -m <path>`.
- Recipe: start from acdc_tau090, `ketos -d cpu --workers 4 train -f alto -i <base> --resize union -r 1e-4 --schedule constant -B 8 -q early`; data = 4,666 train / 264 val lines (leaves 100-199; 4,530 Vision=Tesseract agreed + 400 DeepSeek-transcribed), built by `build_dataset.py` then `build_alto_dataset.py`. Resumed to epoch 6 (val char acc 98.9%; checkpoints in `models/pl44alto2/`), ~14 min/epoch on CPU.
- Word agreement vs DeepSeek text (`scripts/eval_leaf.py`): leaf 333 0.959 (base 0.802), leaf 400 0.951 (0.841); trained-on leaves 100/200: 0.930/0.969 (0.797/0.841).
- Pitfall: training on `-f path` rectangle crops reached 97% val but scored 0.59 on leaf 333 (inference uses baseline polygons). Always train from ALTO with Kraken's polygons.
- Not tested: Greek retention (PL44 has no real Greek; the base model's 'Greek' hits were Latin misread); the base model may have lost Greek capacity on a Latin-only set.

## Fine-tuned model: Latin + Greek (2026-12-27)
- Model: `~/Data/24.01-migne-patrologia/models/migne_la_grc.safetensors` (epoch 3 of `models/greek/`). Use for volumes with Greek; the Latin-only `pl44_polytonic_ft` is what PL44's `assembled/` came from.
- Recipe: start from `pl44_polytonic_ft`, `ketos -d cpu --workers 4 train -f xml -u NFD --resize union -r 5e-5 --schedule constant -B 8 -q fixed -N 4`; data = Calfa PG V1 task2 (42 train pages, 2,579 lines total) + the 95 PL44 ALTO training pages. About 35 min/epoch on CPU.
- Greek, 8 held-out Calfa pages: char 98.7%, word 93.1% (PL44 Latin model: 54.0% / 3.1%). Latin retention: leaf 333 0.959, leaf 400 0.952 (before: 0.959 / 0.951).
- Output is NFD (decomposed) Greek; normalise to NFC downstream. The codec is NFD, so always train with `-u NFD`.
- Small test set (8 pages); not yet checked on a full PG volume.

## Calfa PG ground truth (found 2026-12-26)
- Zenodo 20008699, CC-BY 4.0; paper arXiv 2603.09470 (Vidal-Gorene and Kindt, LREC 2026); raw OCR: github.com/calfa-co/Patrologia-Graeca; corpus: zenodo.org/records/15780625.
- V1 fetched to `~/Data/24.01-migne-patrologia/external/calfa-pg-v1/x/` (md5 checked): task1 = 50 pages with region labels (col_greek, col_latin, footnotes, titles); task2 = 50 pages, PAGE XML with baselines, 2,579 hand-corrected lines (2,350 Greek, 108k chars), trainable with `ketos train -f page`. V2 (304 pages, 406 MB) not fetched.
- Paper: YOLO layout + CRNN, 445 pages / 11,096 lines; CER 1.05%, WER 4.69% on 30 test pages (Tesseract grc 11.6/39.7, Transkribus 6.1/14.8). OCRs only Greek columns and titles; footnotes are detected but dropped. No model weights found.

Project log (volume table, PL 44 run, results): [log.md](log.md).
