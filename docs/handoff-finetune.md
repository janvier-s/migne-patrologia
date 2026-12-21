# Handoff: fine-tune Kraken on PL 44 lines (2026-12-21)

Goal: a Kraken recognition model for Migne PL print that beats the Greek polytonic model (acdc_tau090, ~79% word agreement on Latin leaf 333) so whole volumes can be OCR'd locally at zero token cost.

## State
- PL44 (`patrologiaecur44mign`): scans `~/Data/24.01-migne-patrologia/archive-items/PL44/` (do NOT delete; user has not approved), Kraken ALTO in `ocr/PL44/alto.tar.gz`, Apple Vision line boxes `ocr/PL44/vision/*.json`.
- `scripts/build_labels.py 44 100 199` already ran: `ocr/PL44/labels_100_199.jsonl` (9,992 lines; Vision vs Tesseract-Latin agree on 4,530) and crops in `ocr/PL44/lines/`.
- `scripts/make_sheets.py` made 20 contact sheets (400 disputed lines) in `ocr/PL44/sheets/`. An opencode2/DeepSeek agent (session 52c1af8f-de29-4e7e-a488-e99036bf5cf6) writes `sheets/out/sheetNN.json` (~2.5 min each). Its first sheet matched the images. A background waiter exists in the old session; just poll `ls ocr/PL44/sheets/out | wc -l` for 20.
- `scripts/build_dataset.py 44 <labels.jsonl>` writes `ocr/PL44/dataset/{train,val}` (png + .gt.txt; val = leaves with leaf % 20 == 7).
- Findings: word agreement with DeepSeek on leaf 333: Apple Vision 91%, Tesseract-lat 87% (lat traineddata in `~/Data/24.01-migne-patrologia/tessdata`), Kraken Greek model 79%.

## To do
1. Wait for 20 sheet files (or use what exists if the agent has stalled for >15 min). Spot-check ~20 agent lines against the line images; report any systematic error.
2. `~/.venvs/ocr/bin/python scripts/build_dataset.py 44 ~/Data/24.01-migne-patrologia/ocr/PL44/labels_100_199.jsonl`.
3. Fine-tune with `~/.venvs/ocr/bin/ketos train` (see `ketos train --help`): start from `~/Library/Application Support/htrmopo/b259db77-*/acdc_tau090.mlmodel` (`-i`, `--resize union`, format-type path, small lrate ~1e-4, early stop). Model/checkpoints to `~/Data/24.01-migne-patrologia/models/`. User fine-tuned Douay-Rheims models the same way: see `~/Data/21.03-facsimiles/kraken-spike/models/` for precedent. CPU only, 8 cores, 16 GB; run long jobs with nohup and poll.
4. Evaluate on held-out leaves (val) and on leaf 333 vs the DeepSeek text `ocr/PL44/deepseek-test/out/leaf333.txt` (word agreement script: compare Latin words ≥3 letters, fold æ/œ/j/ſ). Compare to the 79% baseline. Also re-OCR leaves 333 and 400 for Greek-bearing pages if any, to check Greek is not lost.
5. If better, record the model path, numbers and recipe in `docs/sources.md`, commit scripts + docs in this repo (message ends with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`), then mail the Migne ICM session (`orca_session_id:e6c580f0-f5bd-4d5d-9161-e91d90094221`, orchestration send) that the fine-tune stages are committed.

## Rules
- Answer briefly; keep context lean (no whole logs; grep/head). No LLM tokens for bulk OCR. One volume at a time; do not download another volume or delete PL44 scans without the user's OK.
- Do not use Archive.org reader pages or the Tampermonkey downloader.
- Do not move scripts (the ICM audit proposes none); `ocr/PL44/assembled/{pages.jsonl,column_index.json}` keys must stay stable (12.02 will read them).
- The user is asleep/away; work autonomously, report concisely at the end.
