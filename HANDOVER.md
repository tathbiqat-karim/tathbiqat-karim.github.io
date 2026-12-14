# HANDOVER — تطبيقات كريم

Static Arabic (RTL, dark) site that publishes Karim's Android apps: one page per app, direct APK
downloads served from the same host, an install guide, and WhatsApp contact. No accounts, no
server, no build step. Plain HTML, one CSS file, one 13-line JS file.

## Where it lives

Two hosts serve the same build:

| host | address | state |
| --- | --- | --- |
| GitHub Pages | https://tathbiqat-karim.github.io | **keeper** |
| Netlify | https://tathbiqat-karim.netlify.app | fallback |

GitHub Pages is the keeper because the netlify.app address renders a **blank white page on Karim's
phone** while github.io loads. The site itself is fine on both; it is his network that will not
serve `*.netlify.app`. Keep both in sync, and treat github.io as the address people are given.

- Repo: `github.com/tathbiqat-karim/tathbiqat-karim.github.io` — public, because free Pages needs it.
  It is a **user site** repo, so the site is served from the root and absolute paths
  (`/downloads/…`, `/assets/…`) work.
- The repo is the source of truth. A working copy lives at `~/site`.
- Pages is set to build with **GitHub Actions** (Settings → Pages → Source: GitHub Actions). The
  legacy builder fails on this repo ("Page build failed", no detail), which is why `.nojekyll` is
  there and the workflow exists.

## Ship a new app version

1. **Get the APK** from the app agent's Files page — see the lease trap below.
2. **Verify before touching anything.** Check the byte size and md5 against what the app agent
   claims, and read `versionName`/`versionCode` out of the APK's binary `AndroidManifest.xml`. If
   any of them disagree, stop and report; do not publish.
3. **Replace the file** in `downloads/`. If the version is in the filename, rename it
   (`rafiq-almuslim-1.37.apk` → `rafiq-almuslim-1.38.apk`) so no URL claims a version it does not
   serve, and update every reference:
   ```bash
   grep -rn "rafiq-almuslim-1.37\|594e09b6" --include=*.html --include=*.py .
   ```
   The places that carry it: the download button on the app page, the button on the home card in
   `index.html`, and `update.py`'s apk map. Delete the old file.
4. **Update the chips** on the app page: `الإصدار`, `الحجم`, `MD5`. The size chip is in Arabic
   megabytes (`62.6 ميجا`); the MD5 chip is `data-meta="md5"`. Take every value from the file you
   just verified.
5. **Deploy** (below), then read the values back off the live page and download the APK from the
   live URL and hash it. Never report a version change from the local file.

## Deploy

**GitHub Pages** — `.github/workflows/pages.yml`: checkout → configure-pages → upload-pages-artifact
→ deploy-pages. A push to `main` triggers it. Verify the run is green in the repo's Actions tab.

Two failure modes cost real time here:

- `deploy-pages` reports **«Fetching artifact metadata failed … Found 0 artifact(s)»**. It is a race
  between the artifact finishing its upload and the deploy step reading it. The run's upload step
  will show a successful ~67 MB upload.
- Re-running that job does **not** fix it: the re-run uploads a second artifact and `deploy-pages`
  then fails with **«Multiple artifacts named "github-pages" were unexpectedly found»**. A fresh
  commit and push produces a single artifact and goes green.

The obvious fix — a `sleep` between upload and deploy — needs a token with **`workflow` scope**. A
plain `repo`-scoped token is rejected with «refusing to allow a Personal Access Token to create or
update workflow `.github/workflows/pages.yml` without `workflow` scope».

**Netlify** — no git link. It is deployed through the Netlify API with a personal access token, as a
digest deploy: POST the full file→sha1 manifest, then PUT only the files Netlify asks for. Files
missing from the manifest are removed, which is how `ads.txt` was taken off. The 62 MB APK uploads
fine this way; the browser upload path rejects files over ~26 MB.

## Traps

- **Files pages are lease-gated.** A plain `curl`/`web_fetch` of the download link returns
  `401 Content lease required`. The lease is a token embedded in the page's own iframe URL, it
  expires in about a minute, and it works as `Authorization: Bearer <lease>` on the zip URL. Extract
  it fresh, use it immediately, and never paste it anywhere persistent. A browser download started
  from that page never lands anywhere an agent can read.
- **GitHub Pages caches for about ten minutes.** A version chip can look stale right after a green
  deploy. Check the run finished, then re-fetch; do not redeploy on the first stale read.
- **The APK is ~62 MB.** Too big for a message attachment (20 MB cap). Cloudflare Pages cannot hold
  it at all (25 MiB per-file limit). Vercel's signup stops at SMS phone verification.
- **Netlify's free tier defaults new accounts to team-login-only.** After a deploy, check the site is
  publicly reachable; the setting is `sso_login`.

## Accounts and secrets

- The **GitHub account `tathbiqat-karim`** owns the repo. Its password is in Karim's vault under
  «GitHub — تطبيقات كريم».
- The **Netlify account** owns the site. Its password is in the same vault under
  «Netlify — تطبيقات كريم».
- Sign in through the cloud browser with `tools vault fill`; never type a password into a command.
- **Every temporary token used for a push or a deploy was deleted after use.** Both token lists are
  empty. Mint a fresh classic token (repo scope; add `workflow` only when editing the workflow file)
  at the start of a session and delete it at the end. The same goes for the Netlify personal access
  token under user settings → applications.

## Copy rules that are not negotiable

- **Never tell anyone to get past a Play Protect warning.** The unknown-app warning
  («غير معروف» / «مش متحقق منه») means Google has not reviewed the file — not that the file is
  safe. A «ممكن يضر جهازك» warning is different and must be taken at face value: stop installing
  and contact WhatsApp. No page may say «تثبيت على أي حال», «عدّي تحذير», or suggest turning
  Play Protect off. Check this on every page of the live site, not just the install page.
- **No claim that ads fund the site until ads exist.** `ads.txt` is deleted, the privacy and terms
  pages describe no ads, and the footer says only «التحميل مجاني دايمًا.». The empty `<aside
  class="ad">` slots stay in the HTML as invisible placeholders for the day there is a real AdSense
  account; they render nothing.
- **Every number on a page must come from the file it describes.** Sizes, md5s, version numbers,
  counts of reciters or satellites: all verified against the APK or the app itself. Karim
  fact-checks the site and will send corrections; apply them verbatim.
- The only contact on the site is the WhatsApp number already published there.

## State as of 14 December 2026

- Apps: رفيق المسلم 1.38 (65,675,626 bytes, md5 `b1001fb0b58001e8ea0f03230567dd40`, download),
  اظبط طبقك بإيدك 1.0 (525,968 bytes, md5 `37af65b4186abf754a66724e943e8d84`, download),
  كريم سات (page only — no download; its only build was a debug build).
- Screenshots in `assets/shots/` are real app screens. كريم سات still uses drawn placeholders.
- Site name is «تطبيقات كريم» exactly; «تطبيقات كريم أحمد» was rejected.
