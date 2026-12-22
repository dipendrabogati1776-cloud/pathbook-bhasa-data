# Pathbook Bhasa — Static Data & Notices Feed

Public, zero-cost static JSON repository powering **Pathbook Bhasa**'s exam notices and future downloadable study packs across **Korean (`EPS-TOPIK`, `TOPIK I`)**, **Japanese (`JLPT`, `NAT-TEST`, `JFT-Basic`)**, and **IELTS**.

Hosted on **GitHub Pages** so reads cost **\$0 Firestore reads** (cached on-device for 12 hours).

## One-Time GitHub Setup
1. Push this repository to a **public** GitHub repo (e.g. `pathbook-bhasa-data`).
2. Open **GitHub → Settings → Pages → Build and deployment → Source** and choose **GitHub Actions**.
3. Push to `main` (or trigger **Actions → Validate and Deploy to GitHub Pages → Run workflow**).
4. Copy the live URL:
   ```
   https://<your-username>.github.io/<repo-name>/notices.json
   ```
5. Paste that URL into **Firebase Console → Remote Config → `content_manifest_url`** → **Publish changes**.

## Adding or Updating a Notice
1. Edit `notices.json` (each item requires `id`, `title`, `summary`, `date` as `YYYY-MM-DD`, `url` starting with `https://`, and `language` in `ko | ja | en | all`).
2. Validate locally:
   ```bash
   python3 scripts/validate.py
   ```
3. Commit and push to `main` — GitHub Actions validates and automatically redeploys within ~30 seconds.

## Disclaimer
Pathbook Bhasa is an independent study app and is not affiliated with EPS Nepal, HRD Korea, Japan Foundation, JLPT/NAT organizers, British Council, IDP, or any government. Only link to official portals.
