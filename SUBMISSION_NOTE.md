# Submission Note

Live URL:

GitHub repo:

## What I Chose And Why

I built a FastAPI backend with Supabase PostgreSQL because the problem is mostly about database-backed pagination correctness. PostgreSQL gives reliable tuple comparisons, UUID generation, and indexes that fit the access pattern cleanly, while Supabase gives a hosted database that is easy to inspect and seed.

The API uses keyset pagination over `(created_at DESC, id DESC)` instead of offset pagination. Offset pagination gets slower for deep pages and can duplicate or skip products when new rows are inserted while the user is browsing.

For correctness while data changes, the first page captures a snapshot anchor: the newest product visible for that category. Later pages include that same anchor and advance using the last product from the previous page. Newer products inserted after page one do not move the current browsing session, so users do not see duplicates or miss products from their original snapshot.

## What I Would Improve With More Time

- Sign cursors so clients cannot modify cursor internals.
- Add integration tests against a disposable Postgres container in CI.
- Add structured logs, rate limiting, and basic observability.
- Cache category counts if the UI needs aggregate dashboards.

## How I Used AI

I used AI to speed up scaffolding, create the bonus UI, and pressure-test the pagination approach. I kept the core implementation intentionally small so I can explain and modify it live: a stable snapshot anchor plus keyset pagination on indexed columns.
