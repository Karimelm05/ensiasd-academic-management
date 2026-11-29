---
title: "Improving the ENSIASD Academic Management System"
subtitle: "Audit, security, reliability and documentation of an existing timetable application"
author: "Karim EL MESKI, Yahya, Mostafa"
date: "November 2026"
---

<!-- Source file. The sections 4.1 to 4.3 are kept in sections/*.md, one per author.
     Run ./assemble.sh to expand the include lines into build/report_full.md.
     Markers "[PENDING MERGE: <branch or PR>]" must be replaced after the merges:
     grep -rn "PENDING" report/ lists them. -->

# 1. Introduction

## 1.1 The G1 project

The ENSIASD Academic Management System was written by the **G1 team**. It generates university timetables for three roles (administrator, professor, student). The backend is Flask 3 with SQLAlchemy and MySQL, and the timetable solver uses OR-Tools. The frontend is Next.js 16 with React 19 and TypeScript. The solver actually used is `advanced_timetable_generator.py`.

**All the original code is the work of the G1 team.** It is in our repository as the first commit (`fb43050`), marked with the tag `v1-g1-original`. This report describes only our own changes. Nothing written by G1 is presented as ours.

## 1.2 Our goal

Our team of three (Karim, Yahya, Mostafa) took the G1 project as a starting point and improved it: find its weaknesses, fix the most important ones, test the changes, and document each of them.

# 2. Methodology

1. **Audit first.** We read the code and verified each problem against the source before deciding what to change (section 3). Every number in this report comes from a command run on the repository; the commands are named next to the results.
2. **One branch and one pull request per change.** Nobody pushes to `main`. Commit messages are short and in the imperative mood.
3. **Cross review.** Karim reviews Yahya, Yahya reviews Mostafa, Mostafa reviews Karim.
4. **Tests.** A change comes with a pytest test. Tests use an in-memory SQLite database, so they need neither MySQL nor a running server.
5. **A log of our changes.** Every pull request adds one row (what, why, who) to `docs/OUR_IMPROVEMENTS.md`. This report must agree with that file. On 28 Nov 2026 the file exists only on the branch `docs/setup-improvements-log` (pull request #1, open) and contains the table header without rows. [PENDING MERGE: PR #1 `docs/setup-improvements-log`, then one row per merged PR]

# 3. Audit

The following problems were verified in the G1 code (`main`, commit `fb43050`) on 28 Nov 2026. Paths are relative to `code source/`. Effort is our estimate for a fix: **S** = under half a day, **M** = one to two days, **L** = more than two days.

| # | Finding | Evidence (file paths) | Area | Effort | Addressed by |
|---|---|---|---|---|---|
| 1 | No authentication: login returns the user but no token, and no route checks anything. The 53 write routes (23 POST, 14 PUT, 16 DELETE, excluding the three login/logout routes) are all under `routes/admin/` and were open to anyone. | `backend/app/routes/admin/*.py`, `backend/app/routes/auth_routes.py`, `backend/app/controllers/auth_controller.py` | Security | M | Karim, PR #2 |
| 2 | CORS allowed any origin together with credentials, and the signing secret had a public default value. | `backend/app/__init__.py:30-34` (`origins="*"`, `supports_credentials=True`), `backend/config.py:8` (`'a-hard-to-guess-string'`) | Security | S | Yahya, `fix/secret-key-cors` |
| 3 | The Alembic migration chain cannot build an empty database; the documented setup uses `db.create_all()` and never runs the migrations, while `flask deploy` does. | `backend/migrations/versions/e5g7h019ik4e_phase_6_implementation.py:114`, `cb7e222b9273_implementation_phase_5.py:21`, `backend/run.py:27,36` | Database | M (document), L (repair) | Karim, `docs/migrations` (documented, not repaired) |
| 4 | Tests are loose scripts: of the 11 `test_*.py` files under `scripts/`, only 2 contain assertions (35 and 6); 5 others call a live server with `requests`. `TestingConfig` defaults to MySQL `root:password`. | `backend/scripts/tests/*.py`, `backend/scripts/test_*.py`, `backend/config.py:31-32` | Quality | M | Yahya, `feat/pytest-suite` |
| 5 | Dead code: `ai_timetable_generator.py` is imported by nothing, plus debug scripts and a backup page (7 files, 1,911 lines). | `backend/app/services/ai_timetable_generator.py`, `backend/check_duplicates.py`, `backend/debug_schedules.py`, `backend/migration_instructions.py`, `frontend/app/admin/schedules/page.tsx.backup` | Maintenance | S | Yahya, `refactor/remove-dead-code` |
| 6 | The solver uses 84 `print` calls instead of logging. | `backend/app/services/advanced_timetable_generator.py` | Maintenance | S | Yahya, `refactor/generator-logging` |
| 7 | Create handlers mostly check only that a key exists (18 `not in data` checks): no email format check, and a classroom capacity is stored as received. Date ranges are checked in two places only. | `backend/app/controllers/admin/*.py`; `classroom_controller.py:43,113-114`; date checks at `academic_session_controller.py:60` and `professor_availability_controller.py:197` | Data quality | M | Mostafa (T03), not started |
| 8 | Conflict resolution is broken: `resolve_conflict` is defined twice, the status `'resolved'` does not exist in the model enum, and a crash in generation is only printed, so the request is polled forever. | `backend/app/controllers/admin/timetable_generation_controller.py:201,420,657` (and `'resolved'` at lines 298, 438, 449, 455, 461, 489, 507, 521); `backend/app/models.py:410-417` | Correctness | M | Mostafa (T05), not started |
| 9 | Two HTTP clients coexist in the frontend with different base-URL handling: `lib/api.ts` hard-codes the URL, `lib/axios.ts` reads `FLASK_API_URL`, which Next.js does not expose to the browser. `axios` is imported by 7 files. | `frontend/lib/api.ts:2`, `frontend/lib/axios.ts:5` | Frontend | M | Optional task T12, not done |
| 10 | Notifications are mock data: the pages import `mockNotifications`; the backend has a `Notification` model but no route exposes it. | `frontend/app/student/notifications/page.tsx:8,12`, `frontend/app/professor/notifications/page.tsx`, `backend/app/models.py` | Known limitation | L | Not addressed |

These ten findings are the full list held by the team; no other finding was verified.

# 4. Improvements

## Contributions

| Who | What | Branch / PR | State on 28 Nov 2026 |
|---|---|---|---|
| **G1 team** | The whole original application: Flask backend, OR-Tools solver, Next.js frontend, Alembic migrations, seed scripts | `main`, tag `v1-g1-original` | original work, unchanged by us except where listed below |
| Karim | Improvement log and team task briefs | PR #1 `docs/setup-improvements-log` | open |
| Karim | Token authentication (backend, tests, frontend client) — finding 1 | PR #2 `feat/token-auth` | open |
| Karim | Migration check and `docs/MIGRATIONS.md` — finding 3 | `docs/migrations` | [PENDING MERGE: `docs/migrations`] |
| Karim | Review of Yahya's branches, report, presentation outline | — | review written 28 Nov |
| Yahya | Pytest suite — finding 4 | `feat/pytest-suite` | pushed, no PR, changes requested |
| Yahya | Dead-code removal — finding 5 | `refactor/remove-dead-code` | pushed, no PR, review OK |
| Yahya | CORS restriction and required `SECRET_KEY` — finding 2 | `fix/secret-key-cors` | pushed, no PR, minor changes requested |
| Yahya | Logging in the solver — finding 6 | `refactor/generator-logging` | pushed, no PR, review OK |
| Mostafa | Validation (T03), conflict resolution (T05), analytics (T09), README (T11), presentation (T18/T23) — findings 7 and 8 | none pushed | [PENDING MERGE: no branch on 28 Nov] |

<!-- include sections/karim.md -->

<!-- include sections/yahya.md -->

<!-- include sections/mostafa.md -->

# 5. Results

The results below are only those backed by a file or a command output.

| Item | Result | Source |
|---|---|---|
| Authentication tests (`tests/test_auth.py`) | 13 passed with `TEST_DATABASE_URL=sqlite://`. Without that variable, the 13 tests error on the branch alone, because `TestingConfig` still defaults to MySQL until `feat/pytest-suite` is merged (section 4.1.1). | `pytest -q tests`, 28 Nov 2026, branch `feat/token-auth` |
| Migrations on an empty database | `upgrade` fails in two G1 revisions; `init-db` then `stamp head` works (22 tables, 205 columns, no difference with the models) | `docs/MIGRATIONS.md` (live run 15 Nov, static re-check 28 Nov) |
| Dead code removed | 7 files, 1,911 lines | `git diff --stat main...origin/refactor/remove-dead-code` |
| Print calls replaced by logging | 84 to 0 (72 `info`, 6 `warning`, 6 `error`) | `grep -c` on `main` and `origin/refactor/generator-logging` |
| CORS tests (`tests/test_cors.py`) | 2 passed | `pytest -q tests`, 28 Nov 2026, branch `fix/secret-key-cors` |
| Pytest suite branch | 14 passed, 6 failed (G1 fixtures use `Major(code=...)`, a field that does not exist) | `pytest -q`, 28 Nov 2026, branch `feat/pytest-suite` |
| Full test suite on the merged code | [PENDING MERGE: PR #2 `feat/token-auth`, `feat/pytest-suite`, `fix/secret-key-cors`] | |
| Test coverage | [PENDING MERGE: `feat/pytest-suite` (adds `pytest-cov`)] | |
| Frontend type check (`pnpm tsc --noEmit`) | 13 errors, all in G1 pages (admin and professor); none in the files changed for authentication. Not compared with the original `main`. | run on 18 Nov 2026 |

**State of the integration.** On 28 Nov 2026, no change of ours is merged into `main`: there are two open pull requests (#1 and #2), the T07 file waiting for its branch `docs/migrations`, and four pushed branches by Yahya without pull requests. [PENDING MERGE: update this paragraph with the merge commits]

# 6. Link with the course

Our work uses concepts from the Python programming course. The four parts below follow the order of the course practicals (TP2 to TP5). [CONFIRM: part numbering against the official course outline]

| Course part | Concept | Where it appears in our work |
|---|---|---|
| Part I: functions and data structures (TP2) | functions with clear inputs and outputs, dictionaries, lists, regular expressions | `app/utils/auth.py`: small functions (`create_token`, `verify_token`, `check_request`) with type hints; the token payload is a dictionary `{"uid", "role"}`; the access rules are a decision on the path and method strings |
| Part II: files, modules and exceptions (TP3) | packages and modules, reading configuration, `try`/`except` | the backend is a package (`app/`, `app/utils/`); `verify_token` catches `BadSignature` (which also covers an expired token) and returns `None`; `SECRET_KEY`, `CORS_ORIGINS` and `AUTH_ENABLED` are read from the environment; the solver writes to a log file through `logging` instead of `print` |
| Part III: object-oriented programming (TP4) | classes, inheritance, custom exceptions | configuration classes (`Config`, `TestingConfig`) with inheritance; SQLAlchemy model classes (G1); test classes in `tests/test_cors.py` |
| Part IV: data and databases (TP5) | SQL databases, SQLite, data analysis with pandas | in-memory SQLite for the tests; schema comparison of the migrated and `create_all` databases (`docs/MIGRATIONS.md`); planned pandas analytics (T09) [PENDING MERGE: Mostafa's T09 branch] |

**Beyond the course.** The following tools are used in the project but are not taught in the course: **Flask** (web framework and blueprints), **SQLAlchemy** and **Alembic / Flask-Migrate** (ORM and migrations), **OR-Tools** (constraint solver, G1's choice), **Next.js / React / TypeScript** (frontend), **itsdangerous** (signed tokens) and **pytest**. We used them because the G1 project is built on them, not to extend the course.

# 7. Perspectives

The following are ideas, **not implemented**. They go beyond the course.

- **Weighted objective in the solver.** Minimise Z = w1·Gaps + w2·Discomfort + w3·Waste with OR-Tools CP-SAT, instead of only looking for a feasible timetable. The weights and the definition of each term are still to be chosen. [PENDING MERGE: Mostafa's section, if he proposes values]
- **Infeasibility diagnosis and rescheduling.** Explain which constraints conflict, and move only the affected session instead of regenerating the timetable.
- **Asynchronous generation.** It exists already as a thread plus polling; progress reporting would be the improvement.
- **Authentication.** A revocation list, an httpOnly cookie instead of `localStorage`, and an ownership check on professor and student routes (see the limitations in section 4.1.4).
- **Migrations.** Replace the G1 chain by one initial revision generated from the models, then test `upgrade` and `downgrade` on MySQL 8.
- **Frontend.** One HTTP client and one `NEXT_PUBLIC_API_URL` variable; a real notifications endpoint.

# 8. Conclusion

We took an existing project, the work of the G1 team, and audited it: ten problems were verified in the code, with their location and an effort estimate. The most important result of our part is that the API now requires a signed token and applies role rules (13 tests), and that the migration chain was tested and found unable to build an empty database, with a documented setup that works. The reliability work (tests, clean-up, CORS, logging) exists as four pushed branches; two are ready, two need the review fixes listed in section 4.2. The functional fixes (validation, conflict resolution) are verified findings, not results. [PENDING MERGE: final sentence on what is in `main` at tag `v1.0-submission`]

# References

- G1 team, ENSIASD Academic Management System (original code, tag `v1-g1-original`).
- `docs/OUR_IMPROVEMENTS.md` and `docs/MIGRATIONS.md` in the repository.
- Pull requests #1 and #2, and the branches listed in the contribution table (section 4).
