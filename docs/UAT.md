# FGA-005 · Private UAT handoff

**Acceptance pending.** Dashboard revision 265379b. No forecast, wagering,
database or live refresh. English UI. Only aggregated counts appear.
[Owner-only review copy](https://fga-005-uat-459de75.tunedwarbler64.chatgpt.site/)
requires the owner's ChatGPT account. The static Site is independent of
the temporary Cloud preview. Opening the link grants no access.

## Private publication · 11 December 2026

Sites reported success at 22:19 UTC. All four deployed assets matched
`uat/` at GitHub commit `459de7581da4643fd4611bdf8c8abfceaf7887c0` byte
for byte. The hosting manifest sits outside the static directory. No API
requests or production release are required for this copy.

Access checks before and after publication showed one owner and no other
users, groups, editors or external visitors. Anonymous requests for both
the root and counts.js returned HTTP 401. Chrome showed the ChatGPT
sign-in page. The managed preview relay timed out. The desktop and mobile
control checks below apply to identical static files on the local service.
Authenticated hosted rendering and owner acceptance remain open.

## Evidence

- [FGA-004 matrix](Data%20Availability%20Matrix.md) supplies 20 league totals
  and completeness. The [daily run](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48886438085)
  passed on f47129d with 21 calls maximum. Snapshot completed 11 Dec 2026
  at 22:10 UTC. Index zero is 11 December, followed by the prior 27 dates.
  Counts group finished, distinct fixtures by provider date. Dates outside
  the window are disabled. A zero refers only to finished results.
  No individual scores or identities are published. Editing daily.py on the
  UAT branch and pushing as owner triggers the bounded job. It does not
  rewrite the reviewed static snapshot.
- Five local unit tests and the Actions unit step passed. Run
  `python3 check_uat.py` with Python Playwright and /usr/bin/chromium
  against the local server. The optional first argument selects the URL.
  390×950 and 1440×950 passed on both local and Cloud service ports.
  Assertions cover 18 finished on 11 December, zero on 10 December, keyboard
  activation, league selection, health navigation, 20 league cards, country
  and text filtering, no matches, five planned models, horizontal fit and
  uncaught page errors. Screens reviewed on both widths.
- Cloud preview refused anonymous access (401). Signed-in owner session
  remains unverified. Confirm usability and sign-off before advancing.
- Hosting incident: the isolated Vercel project had preview authentication
  enabled. The explicit preview request returned a production target and
  two automatic aliases. Cancellation failed. The project was paused and
  all three URLs returned 503. Earlier public access cannot be excluded.
  Only the static aggregate UI was submitted. Leave the project paused.
  Resolve alias cleanup and verify target behavior before any redeployment.
