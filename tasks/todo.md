# v1 Local Build — Plan

Done when: MCP Inspector runs all 3 tools against Supabase Postgres.
Rule: Rashid writes the core logic; Claude explains each step first. One ADR per design choice.

## Decisions made (new since the design doc)
- Storage: Supabase Postgres from v1 (designing for scale), not SQLite
- Driver: psycopg (v3), no ORM
- Connection: Supabase **session pooler** (IPv4, prepared statements OK). Revisit in v3.
- get_current_state: active decisions, then active goals, then open tasks (newest first); cap 20 total
- append_entry guard: decision without `replaces` -> response lists similar active decisions (no block)
- Concurrency: row lock / conditional UPDATE inside the transaction; no external lock
- Model obedience (instructions/descriptions): trial and error, reserve time in v1
- Finished tasks: new status `done` (tasks only; only decisions and goals can be `superseded`, migration 003), set via `completes=[ids]` on append_entry, same lock-verify-update pattern as `replaces`; link stored on the new entry like `replaces` (migrations 002, 004)

## Steps
- [x] 1. Supabase project + connection string in `.env` (gitignored); add psycopg dependency
- [x] 2. Migration tooling choice + `entries` schema (id, type, text, status, replaces, author, user_id, scope, created_at; embedding column deferred to v2)
- [x] 3. DB module: connection + helper (learn: connections, transactions)
- [x] 4. `append_entry` basic insert (type, text, author)
- [x] 5. `replaces` + `completes`: supersede / mark done in one transaction, with lock + "already replaced/done" error  <- core, Rashid writes
- [ ] 6. Search guard on decisions without `replaces`
- [ ] 7. `search` (keyword, ILIKE; include superseded)
- [ ] 8. `get_current_state` (priority order, cap 20, "N more not shown" line)
- [ ] 9. Server instructions + tool descriptions + logging criteria (first draft)
- [ ] 10. Test all 3 tools in MCP Inspector, including the Postgres-vs-SQLite supersede example from the doc
- [ ] 11. Replace demo code in server/server.py; clean pyproject description/README
- [ ] 12. ADRs in docs/adr/ for each decision above
- [ ] 13. Dogfood before v3: connect local server to Claude Desktop/Code, use it for real work ~2 weeks. Note: would I miss it? Do logging criteria work? What should a demo show?

## Before pitching to the team
- Which pitch fits: cross-app (Claude + ChatGPT) or cross-person (shared team decision log)?
- Check data policy for storing work decisions in Supabase (regulated data?)
- Have the "why not Claude Projects / ChatGPT memory / wiki + MCP?" answer ready

## Open
- Author field: how does the server know Claude vs ChatGPT? (client-supplied input vs. from MCP client info)
- Migration tool: Alembic vs Supabase CLI vs plain SQL files
- Exact instruction wording (step 9)

## Review
(added when v1 is done)
