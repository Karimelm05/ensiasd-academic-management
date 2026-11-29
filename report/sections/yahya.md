### 4.2 Reliability: tests, clean-up, CORS and logging (Yahya)

This section describes only what the four branches pushed to the repository contain, as read and tested during the reviews of 15 and 28 Nov 2026 (tests run in a separate worktree, with the pinned versions of `main`). On 28 Nov 2026 none of them has a pull request or is merged. [PENDING MERGE: PR numbers and merge commits of `feat/pytest-suite`, `refactor/remove-dead-code`, `fix/secret-key-cors`, `refactor/generator-logging`]

#### 4.2.1 Pytest suite (branch `feat/pytest-suite`)

- Adds a pytest configuration (`pytest.ini`), a `requirements-dev.txt`, and a `conftest.py` that creates an in-memory SQLite database for each test, so tests no longer need MySQL or a running server.
- `TestingConfig` uses SQLite and disables mail sending.
- The generator test and the import test of G1 (loose scripts in `scripts/tests/`) are moved into `tests/`.
- Review status: **changes requested**. The suite is red (6 failed, 14 passed): the G1 fixtures create `Major(code=...)` but that field does not exist in `models.py`. The branch also commits an npm `node_modules/` by mistake and loosens the pinned versions in `requirements.txt`. The branch also repeats the seven deletions of `refactor/remove-dead-code`, and conflicts with `fix/secret-key-cors` on `config.py` and `tests/conftest.py`. These points were sent to Yahya with exact fix commands. Final numbers: [PENDING MERGE: `feat/pytest-suite` — test count and coverage after the fixes]

#### 4.2.2 Dead code removal (branch `refactor/remove-dead-code`)

- Deletes 7 files, 1,911 lines: the old AI solver `ai_timetable_generator.py` (imported by nothing), debug scripts, and a backup page.
- After the change, a search over `*.py`, `*.ts`, `*.tsx` and `*.json` finds no remaining reference to the 7 names, and `create_app('testing')` still starts.
- Review status: OK.

#### 4.2.3 CORS and secret key (branch `fix/secret-key-cors`)

- The G1 code allowed any origin with credentials (`origins="*"` and `supports_credentials=True`). Origins now come from a `CORS_ORIGINS` setting (default `http://localhost:3000` and `http://127.0.0.1:3000`).
- The default signing secret (`'a-hard-to-guess-string'`) is removed. Outside testing, the application stops at startup with a `RuntimeError` if `SECRET_KEY` is missing. This matters for section 4.1: the authentication tokens are signed with that key.
- A test file `tests/test_cors.py` (2 cases) passes.
- The branch is built on top of the dead-code commit, so it must be merged after `refactor/remove-dead-code`. Its `tests/conftest.py` conflicts with the one of `feat/token-auth` (PR #2); the resolution is to keep one file that also sets `TEST_DATABASE_URL=sqlite://`.
- Review status: **changes requested** (minor): `.env.example` still contains a non-empty placeholder, so the startup check would not fire; origins are not stripped of spaces; there is no test for the `RuntimeError`.

#### 4.2.4 Solver logging (branch `refactor/generator-logging`)

- In `advanced_timetable_generator.py`, 84 `print(` calls are replaced by 0, using `logging.getLogger(__name__)` (72 `info`, 6 `warning`, 6 `error`).
- Behaviour change: solver messages go to `backend/.logs.txt` and no longer appear in the console.
- Review status: OK with remarks (`logger.exception` in the final `except`, one section title logged as a warning).
