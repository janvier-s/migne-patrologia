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

## Migne project log (2026-12-21)
- Volume table (`scripts/volumes.py` -> `docs/volume-table.json`): 183/221 PL volumes have an open archive.org candidate;
  38 not found by title search (incl. 6, 9, 13, 17, 18, 22, 24, 26-36, ...). Archive `volume` metadata is unreliable
  (e.g. patrologiaecurs240unkngoog is not PL 26): verify each volume from its page headers (TOMUS ...).
- Download per volume: official file endpoint, no throttling (unlike reader page URLs):
  `https://archive.org/download/<id>/<id>_jp2.zip` (~300 MB, processed JP2, ~506 leaves at 1942x3011 for PL 44) and
  `<id>_djvu.txt`. PL 44 = `patrologiaecur44mign`, header "TOMUS XLIV", stored in `~/Data/24.01-migne-patrologia/archive-items/PL44/`.
- Archive's own OCR (djvu.txt) is badly garbled ("aniiiia in liomiiie") and has no page separators -> do not use for locating.
- Kraken (7.1.1, `~/.venvs/ocr/bin/kraken`): ~27 s/page on CPU (16 s baseline segmentation + 11 s recognition for ~118 lines);
  `-d mps` and `-B` batch size do not help. Parallelise by process (8 cores). ALTO (`-a`) gives line boxes + word confidence (WC).
- Layout: PL leaf = two columns side by side, header line = left column no. | running title | right column no.
  Default reading order interleaves columns line by line -> reorder from ALTO coordinates (`scripts/ocrlib.py`).
- The Greek model hallucinates Greek letters on Latin small-caps headers and returns empty text for the corner digits.
  Corner crops fed to the segmenter find no lines (tiny images); read header numbers via the page ALTO's corner line boxes instead.
- Column numbers: infer by voting across leaves (leaf k carries columns 2k+d, 2k+d+1): `ocrlib.infer_columns`.

## PL 44 end-to-end result (2026-12-21)
- 508 leaves OCR'd with the Greek polytonic model (zenodo 22232480), 4 parallel workers, ~2 h, 0 failures
  (`scripts/ocr_volume.py`). Mean line confidence 0.94. Assembled with `scripts/assemble.py` into
  `~/Data/24.01-migne-patrologia/ocr/PL44/assembled/{pages.jsonl,column_index.json}`: 507/508 leaves get Migne column numbers
  (leaf 0 = cover). Numbering offsets: leaf k -> columns (2k-9, 2k-8) early, (2k-13, 2k-12) after a gap (unnumbered inserts),
  and a short run of 7 leaves at the end with a different offset (not yet examined: probably indexes).
- Column numbers: Kraken models cannot read the corner numerals; Tesseract (`--psm 7`, digits whitelist) on the tight corner crop gets
  ~60% exact, voting across leaves (`ocrlib.infer_columns`) fixed 12/12 test leaves; leaf 333 header checked by eye: 653 | LIBER PRIMUS | 654.
- Text quality: usable for locating, not for transcription: character errors such as "Raptismatis", "nonnlli", "scd" (CER est. 5-8%).
  Next lever: fine-tune on corrected PL lines.
- Check against the hand-verified data: quote #509 (`PL.44.653`, Contra Julianum) is found at leaf 333, lines 49-50 of the RIGHT
  column = col 654, not 653. Either the recorded ref is one column off or cites the leaf's first column. For the accuracy review.
- Disk: see `du` of `~/Data/24.01-migne-patrologia/`; the jp2 zip is re-downloadable (`archive.org/download/<id>/<id>_jp2.zip`).
- ALTO files for PL44 are archived as ocr/PL44/alto.tar.gz (extract to re-run assemble.py).
