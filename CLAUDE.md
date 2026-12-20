# 24.01 migne-patrologia

Digitize Migne's Patrologia Latina (221 vols) and Graeca: source scans, OCR with Kraken, index pages/columns.
- Scans/OCR live in `~/Data/24.01-migne-patrologia/` (`scans/<series><vol>/`, `ocr/`). One volume at a time: disk is limited,
  delete a volume's full-res scans once its OCR is verified.
- Resources and findings: `docs/sources.md`. Kraken is at `~/.venvs/ocr/bin/kraken` (not on PATH).
- OCR model: polytonic Greek print model zenodo 22232480 read Migne Latin AND Greek well on PG pages (0.94-0.95); CATMuS fails on Greek.
- Do not use the Archive.org reader/downloader userscript or scrape reader pages; use item download endpoints.
- Consumer: quote-recovery pipeline in `10-19-websites/12-catechesis/12.02-traditionapostolique` (scripts/recovery).
