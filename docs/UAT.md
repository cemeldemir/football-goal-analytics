# UAT-001 · Private UAT handoff (historical FGA-005, draft PR #2)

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

## UAT-001.1 · Results (historical FGA-005.1)

[PR #2](https://github.com/cemeldemir/football-goal-analytics/pull/2) ·
[Owner-run checks on ea8ab5d](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48940764473)

[PitchAPI terms](https://pitchapi.dev/terms) checked 12 December 2026
permit research and redistribution. The owner restricts results to private
review. One catalogue and twenty season requests yielded 191 unique
finished fixtures with named teams, UTC kickoff and integer final scores
on 5–11 December UTC. 114 KG VAR and 77 KG YOK. December 11 contributed
19 at recheck. The earlier aggregate snapshot counted 18 by provider
date at 22:10 UTC. Different timestamps and grouping rules prevent a
definitive explanation of the difference.

Nine offline tests passed. Disposable runner Chrome verified both team
names, league, final score and KG for 191 rows at each width (390 and
1440), including separate zero-goal assertions. No match exports. The
runner deletes its temporary browser files. The public workflow is the
only process allowed to use the provider secret.

The GitHub integration denied access to the repository secret-encryption
public key (403). No authorized private delivery credential was available.
The Site retains its original aggregate snapshot, with a results panel
and explicit empty state. Zero individual rows delivered. Re-fetch only after
approval of a private backend and ingestion. Supply only UTC day, mapped
league index, home and away names and scores to renderResults. Keep IDs
and ingestion provenance server-side. No live refresh or release approval.

### Follow-up · 12 December 2026

Version 2 of the same owner-only Site published successfully from
the static files at d942b5d. Owner count remained one with no groups,
editors or external visitors. The anonymous URL returned 401.
The local empty-state and control suite passed at 390 and 1440 pixels.
No signed-in hosted score display was tested. FGA-007 is now verified and
[FGA-008](https://github.com/cemeldemir/football-goal-analytics/pull/3)
created empty private schemas. Neither task grants ingestion or UI access.

### UAT-001.1 · One-time encrypted transfer attempt, 12 December 2026

[Owner-only runner job trigger](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48942192522)
on temporary branch commit e552d05 repeated the 21-request check for
5–11 December UTC. It confirmed 191 normalized fixtures, including
19 on 11 December, with 114 KG VAR and 77 KG YOK across the week.
These are runner counts only. The workflow encrypted the normalized
subset to an ephemeral GnuPG public recipient before upload. One
ciphertext artifact was created with one-day retention.

The GitHub artifact API listed the archive. Its redirected download
returned Forbidden. No archive was obtained or decrypted. No recipient
validation, new hosted rows or new rendering tests occurred. The temporary
recipient key directory and one-time workflow branch were removed.
Version 2 remains the earlier aggregate snapshot. Do not substitute
the newer total into that older breakdown.

Future option, subject to separate approval: a football-only HTTPS
endpoint verifying short-lived runner identity and immutable workflow
claims, accepting only schema-checked normalized records with replay
protection. Expose a minimal owner-authenticated read projection.
Keep tokens and bodies out of logs. No implementation or import here.
