# Downloadable Exam Packs

Store optional modular study packs (2–5 MB max per file, `.json` or `.json.gz`) in this folder and register each one in the `packs` array of `../notices.json`.

Required manifest entry fields:
```json
{
  "id": "eps_topik_ch1_10_v1",
  "examType": "eps_topik",
  "version": 1,
  "path": "packs/eps_topik_ch1_10_v1.json.gz",
  "sha256": "<lowercase sha256 hex>",
  "sizeBytes": 123456
}
```

CI (`scripts/validate.py`) verifies the file exists, matches `sha256`, and matches `sizeBytes` before deploying.

*Copyright reminder: only host original content you own or have permission to redistribute.*
