# CSV Cleaner

CSV cleaner with tests and before/after sample: dedupe, normalise dates and prices, flag blank fields, change log included. Self-initiated portfolio sample.

## Sample result
6 messy rows in, 5 clean rows out, 1 duplicate removed, dates normalised to YYYY-MM-DD, prices converted to numbers, blank email flagged. Original file is never overwritten.

## Run tests
`python3 -m pytest test_csv_cleaner.py` or `python3 -m unittest test_csv_cleaner.py`

Honest limit: slash dates are read day-first; on a paid job the buyer's date convention is confirmed first.
