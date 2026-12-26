# Migne project log

Dated findings and results. Reference material (sources, models, benchmarks) is in [sources.md](sources.md).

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
- 2026-12-21: fine-tune done. Path/png set failed at inference (0.59 leaf 333); ALTO-polygon set gives 0.955 (base 0.802), leaf 400 0.922 (0.841). Details in sources.md.
- 2026-12-21: resumed fine-tune to epoch 6: leaf 333 0.959, leaf 400 0.951. Promoted as pl44_polytonic_ft.
- 2026-12-26: PL44 re-OCR with pl44_polytonic_ft (ALTO in ocr/PL44/alto_ft.tar.gz, 508/508 leaves). `assembled/` now from it (old kept as assembled_greek-base): column_index identical (996/996), mean_conf 0.925 -> 0.965, 507/508 leaves with column numbers. The fine-tuned model reads corner numerals as short text instead of leaving empty boxes, so `ocrlib.corner_boxes` now accepts lines of <=5 chars. Side effect: running heads now include the noisy corner digits ("cU3 LIBER PRIMUS. 251").
- 2026-12-27: Greek fine-tune on Calfa PG V1 + PL44 lines: Greek word acc 93.1% (was 3.1%), Latin unchanged. Promoted as migne_la_grc. Targeted Latin fine-tune (+443 AI-labelled lines) gave only +0.9 pt on the 30-leaf Vision check (73.5 -> 74.4%); not promoted.
