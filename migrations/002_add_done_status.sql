-- Tasks need a "finished" state so get_current_state can tell open tasks from done ones.
-- Superseding stays for decisions; "done" is only for tasks.

alter table entries drop constraint entries_status_check;
alter table entries add constraint entries_status_check
    check (status in ('active', 'superseded', 'done'));

-- Only tasks can be done; only decisions can be superseded.
alter table entries add constraint entries_status_matches_type check (
    (status = 'done' and type = 'task')
    or (status = 'superseded' and type = 'decision')
    or status = 'active'
);
