# scsoftwarehq.com

Home page for SC Software. Plain HTML and CSS, published with GitHub Pages. Apps: apps.scsoftwarehq.com. Games: games.scsoftwarehq.com. Jira apps and help: docs.scsoftwarehq.com.

## Stats page (Command Center)

The private stats page is at https://sc-stats.sc-developer.workers.dev/ (scsoftwarehq.com/stats/ redirects there). It is a Cloudflare Worker, source in the private repo sc-software-tools/sc-stats-worker (local copy C:\dev\sc-stats-worker; page in page/index.html, deploy with `wrangler deploy`). The page still loads its styles from this site's assets/stats/, so keep those files.

How it works:
- "Sign in with Google" (Google Cloud project sc-stats-sign-in, Testing mode, shortycarnage@gmail.com is the only test user). The Worker checks the Google ID token and lets in only shortycarnage@gmail.com with a verified email. Everyone else gets 403.
- After sign-in the Worker sets a signed, HttpOnly cookie that lasts 365 days, so the browser stays signed in. There is no PIN any more.
- The data lives in the Worker's KV store (SC_STATS). The sync workflow in sc-utility-suite-dist uploads it with a bearer token and reads the last copy back. Nothing is published in a public repo.

Sign out every device: change the session key, `wrangler secret put SESSION_SECRET` with any new random value. Every cookie stops working at once. The Sign out button only signs out the current browser.

Where the secrets live (never in a repo):
- Worker secrets (Cloudflare, Worker sc-stats): GOOGLE_CLIENT_SECRET, SESSION_SECRET, UPLOAD_TOKEN.
- GitHub Actions secret in sc-utility-suite-dist: STATS_UPLOAD_TOKEN (same value as UPLOAD_TOKEN). To change it, put a new value in both.
- Google client secret: shown only once by Google. If lost, add a new secret to the "SC Stats Worker" client in project sc-stats-sign-in and put it in the Worker.
