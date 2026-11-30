# Database migrations: what was verified

The Alembic migrations in `code source/backend/migrations/versions/` were written by the **G1 team** (original project,
tag `v1-g1-original`). We did not change them. This file records what we tested on 15 Nov 2026 and the setup that works.

> **Verification status.** The live results below were first obtained on 15 Nov 2026 (databases `mig_a` to `mig_d`).
> On **30 Nov 2026** they were **re-run on `main`** (commit `6a51813`) on an emptied database, `scheduler_clean`, and
> every error, revision position and schema count came out the same. The re-run corrected one statement, about
> `python run.py`. The migration files and `run.py` are unchanged since the G1 original.

**Environment of the test:** MariaDB 13.0.2 (local), Python 3.12, Flask-Migrate 4.0.5, Alembic 1.13.1,
`mysql-connector-python` driver, empty databases created with `CHARACTER SET utf8mb4`.

## Result in one sentence

`flask db upgrade` **fails on an empty database**; the supported setup is `flask init-db` (`db.create_all()`),
followed by `flask db stamp head` so that Alembic knows the database is at the head revision.

## The revision chain

One head, `e3c92af91574` (checked with `flask db heads`). Phases 4, 5 and 6 were each written twice, joined by two merge revisions:

```
<base> -> 11d8d0c8d40c initial
       -> ed318cf884e5 (phase 1) -> a1e4b787fe0a (2) -> b2f5c896de1b (3) -> c3d6e897fg2c (4, branchpoint)
c3d6e897fg2c -> 182c02f77b0c                     (phase 4, written again)
c3d6e897fg2c -> d4f6g908hj3d (phase 5, branchpoint) -> e5g7h019ik4e (phase 6)
merge c4a6979dad5d (d4f6g908hj3d + 182c02f77b0c) -> cb7e222b9273 (phase 5, written again)
merge f8h9i020jl5f (cb7e222b9273 + e5g7h019ik4e) -> e3c92af91574 (phase 6, written again)   <- head
```

## What was run and what happened

| Database | Command | Result |
|---|---|---|
| `mig_a` (empty) | `flask --app run db upgrade` | **Fails** in `e5g7h019ik4e`: `1060 Duplicate column name 'supervisor_id'` (`ALTER TABLE event_schedules ADD COLUMN supervisor_id`). The column is already created by `11d8d0c8d40c_initial_tables`. Alembic stops at `182c02f77b0c` + `d4f6g908hj3d`. |
| `mig_d` (empty) | `flask --app run db upgrade cb7e222b9273` (the other branch, avoids `e5g7h019ik4e`) | **Fails** in `cb7e222b9273`: `1050 Table 'scheduling_constraints' already exists` (already created by `d4f6g908hj3d`). Stops at `c4a6979dad5d`. |
| `mig_d` | then `flask --app run db upgrade e5g7h019ik4e` | **Fails**, same `Duplicate column name 'supervisor_id'`. |
| `mig_b` (empty) | `flask --app run init-db` | Works: 22 tables, 205 columns. |
| `mig_b` | `flask --app run db stamp head` then `db current` | `e3c92af91574 (head)`. |
| `mig_b` | `flask --app run db check` | `No new upgrade operations detected.` (models and database agree) |

So **both duplicated branches are broken** on an empty database: every path to the head goes through
`e5g7h019ik4e` and through `cb7e222b9273`, and each of them re-creates something that already exists.
MySQL/MariaDB DDL is not transactional, so a failed upgrade also leaves the database half-migrated (in `mig_a`, part of
`e5g7h019ik4e` was applied to `events` before the failure).

### Schema comparison (`sqlalchemy.inspect`, `alembic_version` ignored)

- `mig_c` (only `11d8d0c8d40c` applied) vs `mig_b` (`create_all`): 20 vs 22 tables, 98 vs 205 columns.
  The initial revision is **not** a snapshot of the final models; the later phases are needed.
- `mig_a` (failed upgrade) vs `mig_b`: same 22 tables, but `events`, `schedule_conflicts` and `schedules` differ
  (old columns such as `schedules.type` and `schedule_conflicts.status` are still there, phase-6 columns are only partly added).

Script used for the comparison (database names as arguments):

```python
from sqlalchemy import create_engine, inspect

def schema(url: str) -> dict[str, set[str]]:
    """Return {table: {column names}} for a database URL."""
    ins = inspect(create_engine(url))
    return {t: {c["name"] for c in ins.get_columns(t)}
            for t in ins.get_table_names() if t != "alembic_version"}

a, b = schema(URL_A), schema(URL_B)
print(set(a) ^ set(b), {t: a[t] ^ b[t] for t in set(a) & set(b) if a[t] != b[t]})
```

## Supported setup

```bash
cd "code source/backend" && source .venv/bin/activate
cp .env.example .env            # set SECRET_KEY and DEV_DATABASE_URL
flask --app run init-db         # creates the database if needed, then db.create_all()
flask --app run db stamp head   # tell Alembic the schema is at e3c92af91574
```

`python run.py` calls `db.create_all()` **only when the database does not exist yet**; it then gives the same schema.
If you created the database yourself (as the comment in `.env.example` suggests), it prints `Database already exists.`
and creates **no tables**: run `flask --app run init-db`.

To fill example data afterwards: `python -m scripts.seed.seed_all` (all 12 steps ran on MariaDB 13.0.2 on 30 Nov).

**Do not use `flask --app run deploy` on a new database**: it runs `upgrade()` and fails with the same `1060` error.

After `stamp head`, `flask --app run db upgrade` succeeds with nothing to apply, and new migrations can be generated as usual (`flask db migrate -m "..."` then `flask db upgrade`).

## Not done (honest limits)

- The broken revisions were **not fixed**. A fix would mean guarding every operation of `e5g7h019ik4e` and
  `cb7e222b9273` (and probably `e3c92af91574`, the second phase 6) with `sqlalchemy.inspect` checks, or squashing the
  chain into one new initial revision generated from the models. Both change G1's history and could not be tested in
  the time left; we chose to document the working setup instead.
- `downgrade` was not tested.
- Tested on MariaDB 13 only, not on MySQL 8. The two errors are plain "already exists" errors, so they should happen there too, but we did not run MySQL 8.
