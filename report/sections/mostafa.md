### 4.3 Validation, conflict resolution and analytics (Mostafa)

The starting code is the work of the **G1** team (tag `v1-g1-original`). "Before" line numbers refer to the original G1 files. The "after" description refers to `main` after the pull requests #9, #11 and #12.

#### 4.3.1 Input validation (PR #9)

**Problem found.** The administration controllers mostly checked only that a key was **present** in the JSON body (`'name' not in data`, `if not data.get('email')`). The format of an email, the sign of a room capacity and the type of an identifier were not checked. A bad value reached the database, or caused an unclear 500 instead of an explicit 400.

**New module: `app/utils/validators.py`.** It gathers **pure** functions, testable without a database:

| Function | Rule | Returns |
|----------------------|-------------------------------------------|------------------|
| `validate_email` | non-empty string of the form `local@domain.tld` | cleaned, lower-case email |
| `validate_positive_int` | integer greater than 0; refuses booleans, non-integer floats and text such as `"abc"` | the integer |
| `validate_date_range` | two valid dates with start strictly before end | two `date` objects |
| `validate_required` | fields present, not `None`, not blank (not yet called by a controller) | the dictionary |

Each function raises `ValidationError`, a subclass of `ValueError`, with a readable message. `register_error_handlers(app)` registers a global handler that answers `{"error": "..."}` with status **400**. The frontend already reads `data.error` (`lib/api.ts`), so it needed no change for this.

**Wiring in the controllers.** Four controllers in `app/controllers/admin/` call the validators on creation **and** on update; the student controller also validates each row of the bulk import:

| Controller | Create (G1 line) | Update (G1 line) | Validated |
|------------------------------|--------|--------|--------------------------|
| `student_controller.py` | 180 | 667 | email and `major_id` |
| `professor_controller.py` | 74 | 269 | email and `professor_type_id` |
| `classroom_controller.py` | 6 | 89 | non-empty `name`, `capacity` |
| `academic_session_controller.py` | 7 | 139 | start date before end date |

The delicate point is the order of the `except` clauses: each handler is wrapped in a `try` / `except Exception` that answers 500, which would have swallowed a `ValidationError`. The fix adds, **before** the generic clause:

```python
except ValidationError as e:
    db.session.rollback()
    return jsonify({'error': str(e)}), 400
```

**Tests.** `tests/test_validators.py` contains 10 tests (19 sub-tests) on the pure functions and the error handler. `tests/test_validation_api.py` contains 20 API tests: invalid professor, classroom, session and student input answers 400 and valid input is saved, including updates and the bulk import. The API tests use an in-memory SQLite database; the unit tests need no database.

**Limitations.** There are no length or upper-bound checks. A missing or "falsy" `major_id` on student creation silently selects the first major. Some malformed request bodies still answer 500.

#### 4.3.2 Conflict resolution (PR #11)

The code of this part is the file `timetable_generation_controller.py` of the folder `app/controllers/admin/`.

**Problems found in the G1 file.**

| Problem | G1 lines | Effect |
|------------------------------|---------------|------------------------------------------------|
| `resolve_conflict` is defined **twice** | 420 and 657 | The second definition replaces the first, so `change_room`, `shift_time`, `change_day` and `delete_schedule` are **never** applied. |
| The status `'resolved'` is not in the enum | 438 to 461, 507, 521; filters at 298 and 489 | The model allows `pending`, `auto_resolved`, `manually_resolved` and `ignored`. Filtering on `!= 'resolved'` keeps handled conflicts in the list. |
| Generation errors are only partly handled | from 201 | The generator marks the request `failed`, but without rollback or completion time; any other error is only printed, so the request can stay unfinished. |
| The request body is not checked | 665 | An empty body ends in a 500 instead of a 400. |

**What we changed.**

1. There is a single `resolve_conflict`. It applies the chosen strategy; without a strategy, or with `"manual"`, it records a manual resolution (`manually_resolved` or `ignored`). An unknown strategy answers 400.
2. An empty or unreadable body answers **400**.
3. Only valid statuses are written: a strategy sets `auto_resolved`.
4. The conflict list and the automatic resolution filter on `pending`, so a handled conflict disappears.
5. A failed generation discards the uncommitted rows and saves `status = 'failed'`, an `error_message` and `completed_at`, whether the error comes from inside the generator or not.
6. Deleting a schedule, through a strategy or through the delete route, first closes and unlinks the other conflicts that point to it, so the conflict list does not break.
7. In the frontend (`frontend/app/admin/schedules/conflicts-manager.tsx`), every suggestion is now shown, including "Resolve manually"; before, only the first three appeared.

**Tests.** `tests/test_conflicts.py` contains 9 tests: room change, resolution without a strategy, the manual button, pending-only list, empty body, two generation failures, and schedule deletion through both routes with SQLite foreign keys switched on. SQLite does not enforce enumerations, so the tests check the **value** of each status. These behaviours were not tested on MariaDB.

**Limitations.** The deletion strategy keeps no history row for the deleted conflict. A resolved conflict can be applied again. Some malformed input still answers 500. "Shift conflicting session" shifts the first session of the conflict. The log can say "Generation completed" when the generator reported an error.

#### 4.3.3 Analytics with pandas (PR #12)

**Goal.** The existing route `GET /professors/workload-summary` computes the hours **assigned** to each professor. The new analytics measure what is actually **scheduled** and put both side by side.

**Data.** `app/services/analytics_service.py` builds a pandas `DataFrame` from ORM queries that work on MySQL and SQLite: each scheduled session is joined to its professor, module, major, room and number of students. Sessions with status `scheduled`, `published` or `completed` are kept. Old rows that only have the text field `time` (for example `08:30 - 10:15`) are parsed from it.

**Endpoint.** `GET /api/v1/analytics/overview`, for administrators only, answers (illustrative values):

```json
{
  "teaching_hours_per_professor": [
    {"professor": "...", "scheduled_hours": 12.0, "assigned_hours": 14.0}
  ],
  "sessions_per_type": {"cours": 40, "td": 25, "tp": 12},
  "room_occupancy": {"rooms": ["..."], "slots": ["Mon 08:30"],
                     "matrix": [[1.75]]},
  "efficiency": {"score": 78.4, "gap_ratio": 0.12, "waste_ratio": 0.31}
}
```

The occupancy matrix is a pandas `pivot_table` with one row per room, one column per weekday and start time, and the sum of hours in each cell.

**Efficiency score.**

- $G$, the gap ratio, is the number of gap hours divided by the number of session hours. A gap is a free interval of at least one hour between two sessions of the same major on the same day, the lunch break (12:15 to 14:30) excluded.
- $W$, the waste ratio, is the mean over lectures of $\max(0, capacity - students) / capacity$.

With $w_1 = 0.6$ and $w_2 = 0.4$, the score is kept between 0 and 100:

$$score = 100 \times \left(1 - (w_1 \min(G, 1) + w_2 W)\right)$$

On the synthetic data of the tests, $G = 0.26$ and $W = 0.20$ (rounded) give a score of 76.3.

**Heatmap.** `scripts/make_heatmap.py` draws the occupancy matrix of the real database; it writes nothing if no scheduled session has a room. The first figure is **synthetic example data**, not a measured timetable. The second is the real output of the script on the seeded MariaDB demo database, which holds **example data**: 11 rooms and only two time slots.

![Room occupancy heatmap, synthetic example data](../../presentations/assets/occupancy_heatmap.png){width=85%}

![Output of `make_heatmap.py` on the seeded demo database: example data, 11 rooms, 2 time slots](../../docs/images/occupancy_heatmap_example_data.png){width=65%}

**Tests.** `tests/test_analytics.py` contains 11 tests: hours per professor, sessions per type, matrix shape, score, short breaks, empty data, the heatmap file and script, the endpoint on an empty and on a filled database, and the 403 answer to a student.

**Limitations.** The hours add up all weeks and all generated timetables. A session without a date or a time is placed on Monday at 08:30. Sessions with a status outside the three above are ignored. The endpoint has no frontend page. Assigned hours are weighted by professor type and scheduled hours are not, so the two are not directly comparable. On the seeded MariaDB database the heatmap has only two time slots, because the seeded sessions are dated today and tomorrow. The score is a **measure**: the solver does not use it to choose a solution.
