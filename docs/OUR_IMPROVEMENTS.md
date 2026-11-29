# What we changed (v2) compared to the G1 original (tag `v1-g1-original`)

The original project was written by the G1 team. This file lists only OUR changes.

The starting point was Mostafa's audit (`CODE_ANALYSIS_AND_BUG_FIXES.md`); bugs 1, 2
and 4 led to the conflict-resolution fix (T05), while bug 3 (CORS) and the dead files
were handled by Yahya (T06, T04).

| # | Task | What changed | Why | Who | PR |
|---|------|--------------|-----|-----|----|
| 1 | READMEs | Linux-first setup, env vars, tests, login | README was Windows-only and out of date | Mostafa | #3 |
| 2 | Legacy docs | Archive G1 phase docs and remove unverified claims | Unverified 'production ready' claims from G1 team | Mostafa | #4 |
| 3 | Presentation | New French v2 deck (`presentations/presentation_v2.pptx`) and build script | G1's deck does not cover our changes | Mostafa | #6 |
| 4 | Report sections | French sections on validation, conflict bugs, analytics and perspectives | Report must explain what changed and why | Mostafa | #5 |
