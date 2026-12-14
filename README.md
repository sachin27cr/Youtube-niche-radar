# Niche RPM Radar

Ranks 20 YouTube niches by what a US view pays (CPM / RPM), shows what's trending in each,
estimates earnings, and pulls live trending videos and keywords from the YouTube Data API v3.

Live site: `https://sachin27cr.github.io/niche-radar/` (after setup)

## 1. Put the site on GitHub Pages

1. Go to github.com → **New repository** → name it `niche-radar` → **Public** → Create.
   (GitHub Pages is free only on public repos. Your API key is NOT in the code, so public is safe.)
2. **Add file → Upload files** → drag in `index.html` and `README.md` → **Commit changes**.
3. Repo **Settings → Pages** → Source: **Deploy from a branch** → Branch: **main**, folder **/ (root)** → Save.
4. Wait 1–2 minutes. The page shows your address: `https://sachin27cr.github.io/niche-radar/`.

## 2. Create the YouTube API key

1. Open https://console.cloud.google.com/ and sign in.
2. Top bar → project picker → **New project** → name `niche-radar` → Create → select it.
3. **APIs & Services → Library** → search **YouTube Data API v3** → **Enable**.
4. **APIs & Services → Credentials → Create credentials → API key**. Copy the key (starts with `AIza`).
5. Click the new key to **edit** it, then lock it down:
   - **Application restrictions → Websites**, add:
     - `https://sachin27cr.github.io/*`
   - **API restrictions → Restrict key** → tick **YouTube Data API v3** only.
   - **Save**. Restrictions take up to 5 minutes to apply.

With these restrictions, the key only works when called from your GitHub Pages site and only for
YouTube, so it's useless to anyone who copies it. No billing account is needed.

## 3. Link the key in the site

1. Open your site, scroll to **Live trend scan**.
2. Paste the key → **Save key** (stored only in that browser's localStorage).
3. Press **Scan all niches** (≈4,000 units, about 1 minute), or open a niche and press **Scan** (≈200 units).
4. Repeat steps 2–3 once on each browser/phone you use.

## Quota

- Free quota: **10,000 units/day**, resets at midnight Pacific = **1:30 PM IST**.
- `search` = 100 units, `videos` = 1 unit. One niche = 2 searches + 1 details call ≈ 201 units.
- Full scan of 20 niches + US chart ≈ 4,021 units → about 2 full scans a day.
- Results are cached for 3 hours, so reopening the page doesn't spend quota.
- The counter on the page tracks only that browser. Exact usage: Cloud Console → APIs & Services →
  YouTube Data API v3 → **Quotas**.

## Updating

Edit `index.html` in the repo (pencil icon) or upload a new version. Pages redeploys in ~1 minute.
To change search keywords for a niche, edit the `const Q={...}` line in `index.html`.

## Troubleshooting

| Message on the page | Fix |
|---|---|
| Key blocked for this site | The website restriction doesn't match. It must be `https://sachin27cr.github.io/*` (your username, https, trailing `/*`). Wait 5 min after saving. |
| API key not valid | Re-copy the whole key from Credentials. |
| YouTube Data API v3 is not enabled | Library → YouTube Data API v3 → Enable, in the same project as the key. |
| Daily quota used up | Wait until 1:30 PM IST, or scan single niches. |
| Page 404 | Settings → Pages must show branch `main` / root, and the file must be named exactly `index.html`. |

Testing locally (opening the file from your disk) won't work with a website-restricted key.
Use the GitHub Pages address.
