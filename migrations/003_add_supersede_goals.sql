
alter table entries drop constraint entries_status_matches_type;

-- Only tasks can be done; only decisions and goals can be superseded.
alter table entries add constraint entries_status_matches_type check (
    (status = 'done' and type = 'task')
    or (status = 'superseded' and type = 'decision')
    or (status = 'superseded' and type = 'goal')
    or status = 'active'
);