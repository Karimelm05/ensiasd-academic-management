# What we changed (v2) compared to the G1 original (tag `v1-g1-original`)

The original project was written by the G1 team. This file lists only OUR changes.

| # | Task | What changed | Why | Who | PR |
|---|------|--------------|-----|-----|----|
| 1 | Dead code removed | 7 unused files deleted | confusion about which solver is used, clutter | Yahya | #7 |
| 2 | CORS + secret key | explicit origins, no default secret | any origin could call the API; secret was public | Yahya | #8 |
| 3 | Solver logging | 84 print() replaced by logger | no log levels | Yahya | #10 |
| 4 | Pytest suite | conftest, SQLite config, moved tests, outdated fixtures fixed | tests were scripts that needed MySQL or a running server | Yahya, Karim | #13 |
| 5 | Token authentication | signed token, API hook enforces roles, frontend sends Bearer; public placeholder secret keys refused; authorization gap closed: removed the student-page form that created course elements | the API was open to anyone | Karim | #2 |
| 6 | Input validation | `validators.py` + student, professor, classroom and session controllers (create, update, bulk import); invalid input answers 400 | bad data reached the database | Mostafa, Karim | #9 |
| 7 | Conflict resolution fixed | one `resolve_conflict`, valid enum statuses, failed generation recorded, "Resolve manually" button accepted and always shown, deleting a schedule no longer breaks the conflict list | strategies never ran, resolved conflicts never disappeared | Mostafa, Karim | #11 |
| 8 | Analytics | pandas service + GET /analytics/overview + heatmap script | no way to measure timetable quality | Mostafa, Karim | #12 |
| 9 | Presentation | v2 deck in English (`presentations/presentation_v2.pptx`) and build script | G1's deck does not cover our changes | Mostafa, Karim | #6 |
| 10 | Report sections | sections on validation, conflict resolution and analytics (`report/sections/mostafa.md`) | the report must explain what changed and why | Mostafa, Karim | #5 |
| 11 | Project report | report in English with audit, results, limitations and future work, and its PDF (`report/`) | the changes must be documented | Karim | #15 |
| 12 | Seed fix | the schedule seeder writes only statuses the model allows; all 12 seed steps run on MariaDB; the printed student login is a seeded account | `seed_all` crashed at step 6 (MariaDB error 1265, data truncated for `status`); the printed student login answered 401 | Karim | #14 |
| 13 | Migrations verified | upgrade tested on an empty MariaDB database, the two broken revisions identified, working setup documented (`docs/MIGRATIONS.md`) | nobody had proved the chain works: `db upgrade` fails on an empty database | Karim | #16 |
| 14 | READMEs | Linux-first setup with Python 3.12, env vars, tests, login; commands corrected after running them on MariaDB; known frontend build error documented | README was Windows-only and out of date | Mostafa, Karim | #3 |
| 15 | Frontend build fix | missing `AlertCircle` import added to the admin settings page | `pnpm build` failed (error inherited from G1) and `/admin/settings` answered 500 | Karim | #17 |
| 16 | Legacy docs | Archive G1 phase docs and remove unverified claims | Unverified 'production ready' claims from G1 team | Mostafa, Karim | #4 |
| 17 | Final run | report and slides updated to the final `main`: results, fact-check corrections, merge status (`report/`, `presentations/`) | the documents must match what shipped | Karim | #19 |
| 18 | Frontend look | login page and dashboard shell (header, sidebar, cards) restyled with the unslop skill; icon buttons, progress bars and landmarks labelled; sidebar links are single tab stops | decorative gradients and shadows, low-contrast text and unlabelled controls | Karim | #18 |
| 19 | Frontend upgrade | dead theme toggle and menu items removed; interface translated to English; empty states; workload bars capped with the excess in hours; grouped admin sidebar; one card style and a clickable conflicts card | dead buttons, mixed French and English, and cluttered dashboard cards | Karim | #18 |
| 20 | Dead controls and workload display | professor workload bar full and red over the limit, with a matching message; dead Reports link and search controls hidden; "over by" text removed from the admin card; neutral weekly-timetable header | an empty-looking bar, a link to a missing page, search boxes that did nothing and distracting colours | Karim | #21 |
| 21 | Tempus brand | Applied the Tempus brand identity: palette tokens, Plus Jakarta Sans (bundled), name, logo and icons, one brand colour per session type. Periwinkle #8B93C4 added for labs (not in the palette; amber is reserved for conflicts) — to confirm with Mostafa | the interface had a template name, no logo and unrelated colours | Mostafa (brand design), Karim (implementation) | #22 |
| 22 | Demo data limitation | report and slides state that the seeded data is unrealistic and that admin log out skips the backend route; heatmap described as example data; TypeScript error count and brand authorship updated; later UI pull requests listed and the ignored type errors in the build stated (`report/`, `presentations/`) | seeded workload and heatmap figures could be read as results | Karim | #23 |
