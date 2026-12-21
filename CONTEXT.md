# Pipeline: one Migne volume, from scan to fine-tune data

Run from this folder. `DATA` = `~/Data/24.01-migne-patrologia`; `V` = volume id, e.g. `PL44`. Status is what exists on disk under `DATA`. Each stage's output is the next stage's input.

## 1. Locate and fetch
- Reads: archive.org search. Runs: `scripts/volumes.py` (table), then download `https://archive.org/download/<id>/<id>_jp2.zip` and `_djvu.txt`.
- Writes: `docs/volume-table.json`; `DATA/archive-items/V/`.
- Check: a person confirms the header "TOMUS ..." on a page matches the volume (archive `volume` metadata is unreliable). Test: `scripts/test_volumes.py`.

## 2. OCR
- Reads: `DATA/archive-items/V/*_jp2` leaves. Runs: `scripts/ocr_volume.py` (Kraken, ALTO output, 4 parallel workers); `scripts/vision_boxes.swift` (Apple Vision line boxes).
- Writes: `DATA/ocr/V/` ALTO (archived as `alto.tar.gz`), `DATA/ocr/V/vision/*.json`, `run.log`.
- Check: leaf count equals ALTO count, 0 failures in `run.log`.

## 3. Assemble columns
- Reads: ALTO from stage 2. Runs: `scripts/read_corners.py` (corner digits via Tesseract), `scripts/ocrlib.py` (parse, split header, vote column numbers), `scripts/assemble.py`.
- Writes: `DATA/ocr/V/assembled/pages.jsonl`, `column_index.json`. **Stable interface** (keys `leaf, columns, header, text.left/right/full, mean_conf`).
- Check: share of leaves with column numbers (PL 44: 507/508); spot-check a header by eye. Tests: `scripts/test_ocrlib.py`, `test_assemble.py`, `test_read_corners.py`.

## 4. Label disputed lines (in progress, owned by the fine-tune session)
- Reads: Kraken lines, Vision boxes, Tesseract-lat. Runs: `scripts/agree.py` (pair and classify lines), `scripts/build_labels.py`, `scripts/make_sheets.py`.
- Writes: `DATA/ocr/V/lines/`, `labels_*.jsonl`, `sheets/` and `sheets/out/` (transcriptions).
- Check: transcriptions reviewed against sheets. Test: `scripts/test_agree.py`.

## 5. Build fine-tune set
- Reads: labels and line crops. Runs: `scripts/build_dataset.py`, then `ketos` fine-tune from the Greek model.
- Writes: ketos train/val set under `DATA/ocr/V/`.
- Check: CER on held-out lines beats the Kraken baseline (79% on leaf 333; Apple Vision 91%).

Scripts import each other by flat name (`ocrlib`, `agree`, `ocr_volume`): run from `scripts/` or with it on the path.
