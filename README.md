# Niche RPM Radar

Ranks 20 YouTube niches by what a US view pays (CPM / RPM), shows what's trending in each,
estimates earnings, and shows live trending videos and keywords per niche.

Live site: https://sachin27cr.github.io/niche-radar/

## How it works (no API key in the code)

- `scan.py` calls the YouTube Data API v3 and writes `scan.json`.
- `.github/workflows/scan.yml` runs `scan.py` at 6:47 AM and 6:47 PM IST and commits `scan.json`.
- The API key lives only in the repository secret `YT_API_KEY`. GitHub never shows it publicly.
- `index.html` just reads `scan.json` from the same site. It has no key and makes no API calls.

## Repo layout

```
niche-radar/
├── index.html
├── scan.py
├── README.md
├── .nojekyll
├── scan.json                 (created by the workflow)
└── .github/workflows/scan.yml
```

## Setup

1. **Replace the leaked key.** Google Cloud → APIs & Services → Credentials → delete the old key →
   Create credentials → API key → Public data. Restrict it: API restrictions → YouTube Data API v3 only.
   Application restrictions: **None** (the request now comes from GitHub's servers, not your website).
2. **Add the secret.** Repo → Settings → Secrets and variables → Actions → New repository secret →
   Name `YT_API_KEY`, value = the new key → Add secret.
3. **Upload the files.** Replace `index.html`, add `scan.py`, `README.md`.
   For the workflow: Add file → Create new file → name it `.github/workflows/scan.yml` → paste its content → Commit.
4. **Allow the workflow to commit.** Settings → Actions → General → Workflow permissions →
   **Read and write permissions** → Save.
5. **First run.** Actions tab → "YouTube niche scan" → Run workflow. Takes about 1–2 minutes,
   then Pages redeploys in about 1 minute. Open the site and press Reload data.

## Quota

One run ≈ 4,021 of the 10,000 free daily units. Two scheduled runs ≈ 8,042, leaving room for
one or two extra manual runs before the reset at 1:30 PM IST. Remove `,13` from the cron line
for one run a day.

## Changing things

- Niche search terms: the `NICHES` dictionary in `scan.py`.
- Schedule: the `cron` line in `scan.yml` (UTC; IST = UTC + 5:30).

## Troubleshooting

| Problem | Fix |
|---|---|
| Workflow fails "Set YT_API_KEY" | Secret missing or misnamed. It must be exactly `YT_API_KEY`. |
| "API error 403 … referer" | The key still has a Websites restriction. Set Application restrictions to None. |
| "API error 400 … API key not valid" | Re-create the secret with the full key. |
| Push fails with 403 | Step 4: set Workflow permissions to Read and write. |
| Page says "No scan yet" | Run the workflow once, wait for the Pages deploy, press Reload data. |
| Quota exceeded | Wait until 1:30 PM IST. |
