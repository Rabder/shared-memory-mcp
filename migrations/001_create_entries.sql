-- One table holds the whole memory: one row per entry (see design doc, "Data model").
-- The embedding column is added in v2.

create table entries (
    id          integer generated always as identity primary key,
    type        text        not null check (type in ('decision', 'task', 'goal', 'note')),
    text        text        not null check (length(trim(text)) > 0),
    status      text        not null default 'active' check (status in ('active', 'superseded')),
    replaces    integer[]   not null default '{}',   -- ids this entry replaces; usually empty
    author      text        not null,                -- which assistant wrote it: Claude or ChatGPT
    user_id     text        not null default 'local',-- team version (v4)
    scope       text        not null default 'shared' check (scope in ('shared', 'personal')),
    created_at  timestamptz not null default now()
);

-- get_current_state filters on status + type and orders newest first.
create index entries_state_idx on entries (status, type, created_at desc);

-- Supabase exposes public tables over its REST API. With RLS on and no policies,
-- that API can't read or write this table. Our direct Postgres connection is unaffected.
alter table entries enable row level security;
