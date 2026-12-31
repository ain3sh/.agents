# Review of pull request 12, third pass

1. `tally`, `tally bar`: on an empty list it prints `0/0 done [----------]`. Print `nothing to do` instead; a prompt should not show an empty bar.
2. `tally`, `show`: `tally list --tag nope` prints a lone `0/0` bar. Say `no tasks tagged nope` and exit 1.
3. `tally`, `save`: an interrupted write leaves a truncated task file. Write to a scratch file and rename it over the old one.
4. There are still no tests. Add `tests/test_tally.py` covering one session and the two messages above.
