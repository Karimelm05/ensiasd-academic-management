### 4.2 Reliability: tests, clean-up, CORS and logging (Yahya)

This section describes what pull requests #7, #8, #10 and #13 brought into `main`. Karim completed the test-suite pull request (#13).

#### 4.2.1 Pytest suite (PR #13)

- **Before.** The tests of the G1 project were loose scripts: they needed a MySQL server or a running application, and few contained assertions.
- **Now.** `pytest.ini`, `requirements-dev.txt` (pinned `pytest` and `pytest-cov`) and a `conftest.py` give one command, `pytest`, with a fresh in-memory SQLite database. The database address of the test configuration is fixed in the code, because the tests drop all tables and no environment variable may redirect them. Email sending is disabled.
- The G1 generator test and import test were moved into `tests/` and their outdated fixtures were corrected (for example `Major(code=...)`, a field that does not exist).
- One test is skipped: it expects the splitting of practical-work groups, which is disabled in the G1 solver. Four of the passing generator tests are empty G1 placeholders (their body is only `pass`).
- Some old manual scripts remain under `scripts/`; they are not part of the suite.

#### 4.2.2 Dead code removal (PR #7)

- Deletes 7 files, 1,911 lines: the old solver `ai_timetable_generator.py` (imported by nothing), debug scripts and a backup page.

#### 4.2.3 CORS and secret key (PR #8)

- The G1 code allowed any origin together with credentials (`origins="*"` and `supports_credentials=True`). Origins now come from the `CORS_ORIGINS` setting (by default `http://localhost:3000` and `http://127.0.0.1:3000`).
- The default signing secret (`'a-hard-to-guess-string'`) is removed. Outside testing, the application stops at startup if `SECRET_KEY` is missing (and, since PR #2, if it is a public placeholder). The authentication tokens of section 4.1 are signed with this key.
- Tests: `tests/test_cors.py` (allowed and refused origin) and `tests/test_config.py` (secret key and test database).
- Limit: spaces around the commas of `CORS_ORIGINS` are not stripped.

#### 4.2.4 Solver logging (PR #10)

- In `advanced_timetable_generator.py`, the 84 `print` calls are replaced by a module logger (72 `info`, 6 `warning`, 6 `error`).
- Behaviour change: the solver messages are written to the log file `.logs.txt` of the backend instead of being printed.
