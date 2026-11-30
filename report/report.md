---
title: "Improving the ENSIASD Academic Management System"
subtitle: "Audit, security, reliability and documentation of an existing timetable application"
author: "Karim EL MESKI, Yahya, Mostafa"
date: "November 2026"
geometry: margin=2.5cm
block-headings: true
header-includes:
  - |
    ```{=latex}
    \renewcommand{\_}{\textunderscore\allowbreak}
    \setlength{\emergencystretch}{3em}
    ```
---

<!-- Source file. Sections 4.1 to 4.3 are kept in sections/*.md, one per author.
     Run ./assemble.sh to expand the include lines into build/report_full.md.
     -->

# 1. Introduction

## 1.1 The G1 project

The ENSIASD Academic Management System was written by the **G1 team**. It generates university timetables for three roles (administrator, professor, student). The backend is Flask 3 with SQLAlchemy and MySQL, and the timetable solver uses OR-Tools. The frontend is Next.js 16 with React 19 and TypeScript. The solver actually used is `advanced_timetable_generator.py`.

**All the original code is the work of the G1 team.** It is in our repository as the first commit (`fb43050`), marked with the tag `v1-g1-original`. This report describes only our own changes. Nothing written by G1 is presented as ours.

## 1.2 Our goal

Our team of three (Karim, Yahya, Mostafa) took the G1 project as a starting point and improved it: find its weaknesses, fix the most important ones, test the changes, and document each of them.

# 2. Methodology

1. **Audit first.** We read the code and verified each problem against the source before deciding what to change (section 3). The numbers in this report come from the repository; the main commands are named in section 5.
2. **One branch and one pull request per change.** Our changes reached `main` through pull requests.
3. **Checks before merging.** The test suite was run before most merges; pull requests #7, #8 and #10 were merged without a test run and checked afterwards. Automated review tools were used on part of the pull requests. No review by a teammate is recorded on GitHub.
4. **Tests.** The changes to authentication, CORS, input validation, conflict resolution and analytics come with pytest tests. They need neither MySQL nor a running server; where a database is needed, it is SQLite in memory.
5. **A log of our changes.** `docs/OUR_IMPROVEMENTS.md` lists each change: what, why, who and the pull request.

# 3. Audit

The following problems were verified in the G1 code (`main`, commit `fb43050`) on 28 Nov 2026. Paths are relative to `code source/`. Effort is our estimate for a fix: **S** = under half a day, **M** = one to two days, **L** = more than two days.

| # | Finding | Area | Effort | Addressed by |
|---|-------------------------------------------|-------------|----------|-------------|
| 1 | No authentication: login returns the user but no token, and no route checks anything. The 53 write routes (23 POST, 14 PUT, 16 DELETE, excluding the three login/logout routes) are all under `routes/admin/` and were open to anyone. | Security | M | PR #2 |
| 2 | CORS allowed any origin together with credentials, and the signing secret had a public default value. | Security | S | PR #8 |
| 3 | The Alembic migration chain cannot build an empty database; the documented setup uses `db.create_all()` and never runs the migrations, while `flask --app run deploy` does. | Database | M (document), L (repair) | Documented, not repaired (4.1.3) |
| 4 | Tests are loose scripts: of the 11 `test_*.py` files under `scripts/`, only 2 contain assertions (35 and 6); 4 others call a live server with `requests`. `TestingConfig` defaults to MySQL `root:password`. | Quality | M | PR #13 |
| 5 | Dead code: `ai_timetable_generator.py` is imported by nothing, plus debug scripts and a backup page (7 files, 1,911 lines). | Maintenance | S | PR #7 |
| 6 | The solver uses 84 `print` calls instead of logging. | Maintenance | S | PR #10 |
| 7 | Create handlers mostly check only that a key exists (18 `not in data` checks): no email format check, and a classroom capacity is stored as received. Date ranges are checked in two places only. | Data quality | M | PR #9 |
| 8 | Conflict resolution is broken: `resolve_conflict` is defined twice, the status `'resolved'` does not exist in the model enum, and generation errors are only partly recorded. | Correctness | M | PR #11 |
| 9 | Two HTTP clients coexist in the frontend with different base-URL handling: `lib/api.ts` hard-codes the URL, `lib/axios.ts` reads `FLASK_API_URL`, which Next.js does not expose to the browser. `axios` is imported by 7 files. | Frontend | M | Not done (future work) |
| 10 | Notifications are mock data: the pages import `mockNotifications`; the backend has a `Notification` model but no route exposes it. | Known limitation | L | Not addressed |

**Evidence** (file paths, by finding number):

1. `backend/app/routes/admin/*.py`,\
   `backend/app/routes/auth_routes.py`,\
   `backend/app/controllers/auth_controller.py`
2. `backend/app/__init__.py:30-34` (`origins="*"`,\
   `supports_credentials=True`),\
   `backend/config.py:8` (`'a-hard-to-guess-string'`)
3. `backend/migrations/versions/e5g7h019ik4e_phase_6_implementation.py:114`,\
   `cb7e222b9273_implementation_phase_5.py:21`,\
   `backend/run.py:27,36`
4. `backend/scripts/tests/*.py`,\
   `backend/scripts/test_*.py`,\
   `backend/config.py:31-32`
5. `backend/app/services/ai_timetable_generator.py`,\
   `backend/check_duplicates.py`,\
   `backend/debug_schedules.py`,\
   `backend/migration_instructions.py`,\
   `backend/test_api_endpoint.py`,\
   `backend/test_workload_api.py`,\
   `frontend/app/admin/schedules/page.tsx.backup`
6. `backend/app/services/advanced_timetable_generator.py`
7. `backend/app/controllers/admin/*.py`;\
   `classroom_controller.py:43,113-114`; date checks at `academic_session_controller.py:60` and `professor_availability_controller.py:197`
8. `backend/app/controllers/admin/timetable_generation_controller.py:201,420,657` (and `'resolved'` at lines 298, 438, 449, 455, 461, 489, 507, 521);\
   `backend/app/models.py:410-417`
9. `frontend/lib/api.ts:2`,\
   `frontend/lib/axios.ts:5`
10. `frontend/app/student/notifications/page.tsx:8,12`,\
    `frontend/app/professor/notifications/page.tsx`,\
    `backend/app/models.py`

These are the ten findings of our initial audit.

# 4. Improvements

**Contributions.** The table lists what is merged into `main` (commit `ffa1b06`, 30 Nov 2026). After that measurement the frontend also received: an English interface and a restyle (PR #18), removal of dead controls and corrected workload displays (PR #21), and the Tempus identity (PR #22).

| Who | What | Pull requests |
|------------------|------------------------------------------------------|----------------|
| **G1 team** | The whole original application: Flask backend, OR-Tools solver, Next.js frontend, Alembic migrations, seed scripts (tag `v1-g1-original`) | first commit |
| Karim | Improvement log and task briefs; token authentication (backend, tests, frontend client); seed-script fix; migration check; frontend build fix | #1, #2, #14, #16, #17 |
| Yahya | Dead-code removal, CORS and secret key, solver logging | #7, #8, #10 |
| Yahya, Karim | Pytest suite | #13 |
| Mostafa, Karim | Input validation, conflict resolution, analytics | #9, #11, #12 |
| Mostafa, Karim | READMEs and archive of the G1 phase documents | #3, #4 |

Karim also integrated the pull requests and assembled this report. The presentation and the report section 4.3 are the work of Mostafa and Karim (#6, #5). The interface identity (name Tempus, logo, palette, typography) was designed by Mostafa and applied to the frontend by Karim.

<!-- include sections/karim.md -->

<!-- include sections/yahya.md -->

<!-- include sections/mostafa.md -->

# 5. Results

The results below are backed by a file or a command output. Unless noted, they were measured on `main`, commit `ffa1b06`, on 30 Nov 2026 (Python 3.12).

| Item | Result | Source |
|----------------------|------------------------------------------|------------------------------|
| Full test suite | 93 passed, 1 skipped (19 sub-tests are reported separately)[^placeholders] | `pytest` |
| Coverage of `app/` | 43 %; not measured in the G1 project | `pytest --cov=app` |
| Tests per area | authentication 13; validation 10 (19 sub-tests) and 20 API tests; conflicts 9; analytics 11; configuration 7; CORS 2; generator 16 and 1 skipped; imports 3; seeding 2 | `pytest` on each test file |
| Migrations on an empty database | `upgrade` fails in two G1 revisions; `init-db` then `stamp head` works (22 tables, 205 columns, no difference with the models) | `docs/MIGRATIONS.md` (live runs 15 and 30 Nov) |
| Dead code removed | 7 files, 1,911 lines; later also the old script `test_phase1.py` (166 lines, PR #13) | `git diff` of PR #7 |
| `print` calls in the solver | 84 to 0 (72 `info`, 6 `warning`, 6 `error`) | `grep -c` on the solver file |
| Frontend production build | fails in the G1 import (missing import on the settings page); passes since PR #17 (27/27 pages), only because `next.config.mjs` ignores TypeScript errors | `pnpm build`, after `pnpm approve-builds '!sharp'` |
| Frontend type check | 12 errors (11 on the current `main` after the later UI work); 13 in the G1 import, PR #17 removed one; none in the files changed for authentication | `pnpm tsc --noEmit` |

[^placeholders]: 4 of the passing tests are empty placeholders inherited from G1.

# 6. Link with the course

Our work uses concepts from the Python programming course. The four parts below follow the order of the course practicals (TP2 to TP5).

| Course part | Concept | Where it appears in our work |
|--------------------|--------------------------|----------------------------------------|
| Part I: functions and data structures (TP2) | functions with clear inputs and outputs, dictionaries, lists, regular expressions | small typed functions in `app/utils/auth.py`; the token payload is a dictionary; `validators.py` checks emails with a regular expression |
| Part II: files, modules and exceptions (TP3) | packages and modules, reading configuration, `try` / `except` | the backend is a package; settings are read from the environment; `verify_token` catches `BadSignature`; the controllers catch `ValidationError` before the generic clause; the solver writes a log file |
| Part III: object-oriented programming (TP4) | classes, inheritance, custom exceptions | `ValidationError` inherits from `ValueError`; configuration classes with inheritance; SQLAlchemy model classes (G1) |
| Part IV: data and databases (TP5) | SQL databases, SQLite, data analysis with pandas | in-memory SQLite for the tests; schema comparison of two database builds; pandas `DataFrame`, grouping and pivot table in the analytics |

**Beyond the course.** The following tools are used in the project but are not taught in the course: **Flask** (web framework and blueprints), **SQLAlchemy** and **Alembic / Flask-Migrate** (ORM and migrations), **OR-Tools** (constraint solver, G1's choice), **Next.js / React / TypeScript** (frontend), **itsdangerous** (signed tokens) and **pytest**. We used them because the G1 project is built on them, not to extend the course.

# 7. Limitations

Known limits of the application as it is on `main`. The details of each area are in section 4.

- **Professor hourly cost is readable by students**: any logged-in role can read the list of professors.
- **No token revocation**: a token stays valid for 8 hours after logout or after the user is removed. It is kept in `localStorage`.
- **No ownership checks between users**: for example, a professor can read the dashboard of another professor.
- **The "Add elements" form of the student page was removed.** It performed an administrator action; removing it closed an authorization gap.
- **Analytics hours add up all weeks and all generated timetables**, so they are totals and not weekly hours.
- **"Generation completed" is logged even when the generator reports an error** (the request itself is marked as failed).
- **Python version**: the G1 documents only ask for "Python 3.8+", but the pinned `ortools` 9.8 does not install on Python 3.14. We used Python 3.12.
- **Unknown API paths and wrong methods answer 404 or 405** without asking for a token.
- **`POST /admin/login` returns the raw error text** on an unexpected failure (G1 code).
- **Three event-schedule read routes answer 500 when events exist** (`GET /event-schedules`, `/event-schedules/<id>` and `/event-schedules/event/<id>`): the code reads `Event.event_type` and `EventSchedule.status`, which do not exist (G1; the frontend does not call them).
- **From the G1 code**: practical-work group splitting is disabled in the solver, notifications are mock data, the frontend still has 11 TypeScript errors (the production build passes only because `next.config.mjs` ignores them), and the migration chain cannot build an empty database.
- **Admin log out does not call the backend logout route** (the code compares the user's email to 'admin'); it still clears the session in the browser.
- **Demo data inherited from G1**: seeded professor types, assignments and timetable are not realistic (workload shows 200-600%, and the seeded timetable double-books some professors). In the seeders we only changed schedule status values and one printed login; the workload figures and the heatmap are shown as example data, not as results.

# 8. Future work

The following is **not implemented**.

- **One API client** in the frontend, with a single `NEXT_PUBLIC_API_URL` variable.
- **Calendar export** of a timetable as an `.ics` file.
- **Conflict-resolution strategy classes**: one class per strategy instead of one long chain of conditions.
- **Data-quality report** with pandas: missing values, duplicates, invalid emails, unused rooms.
- **Repair of the Alembic chain**: one initial revision generated from the models, with `upgrade` and `downgrade` tested on MySQL 8.

Longer-term ideas, beyond the course:

- **Weighted objective in the solver.** Today OR-Tools CP-SAT only maximises the number of placed sessions. It could minimise $Z = w_1 \cdot \text{Gaps} + w_2 \cdot \text{Discomfort} + w_3 \cdot \text{Waste}$; the efficiency score of section 4.3, once computed per timetable (today it covers all of them), would help to compare results.
- **Infeasibility diagnosis**: explain which constraints contradict each other.
- **Smart rescheduling**: after a change, keep almost all sessions and move only the affected ones.
- **Progress reporting** for the generation, which already runs in a background thread.
- **Stronger access control**: token revocation, an httpOnly cookie and ownership checks.

# 9. Conclusion

We took an existing application, the work of the G1 team, audited it and verified ten problems in its code. In `main`, the API now requires a signed token and applies role rules, CORS is restricted and a private secret key is required, invalid input is rejected, the conflict strategies are really applied, an analytics endpoint measures the timetable, and the tests run with one command without MySQL. The migration chain was tested and found unable to build an empty database; a setup that works was documented. The two frontend HTTP clients and the mock notifications remain as they were.

# References

- G1 team, ENSIASD Academic Management System (original code, tag `v1-g1-original`).
- `docs/OUR_IMPROVEMENTS.md` and `docs/MIGRATIONS.md` in the repository.
- The pull requests cited in this report.
