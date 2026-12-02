# Limitations and future work

## Limitations of the scoring approach
- **Dilution.** Averaging many small failure rates gives scores near 98 to 99 even when serious problems exist. The share of active employees who break the one-current-position and one-current-salary rule (about 5%) is a better headline. Read the counts, not just the scores.
- **Subjective weights.** Severity weights (Critical 5, High 3, Medium 2, Low 1) are judgement, not calibrated to real cost. Different weights would reorder the ranking. The weights are one setting in `src/checks.py`.
- **Denominators matter.** Very small tables, such as departments with 12 rows, swing wildly: one bad row is an 8% failure rate. Checks with different denominators are not strictly comparable.
- **Overlap and double counting.** One root cause can trigger several checks. For example, a duplicate current salary row also creates an overlapping salary period. Check results are therefore not additive across issues.
- **Counts versus injected errors.** For simple, isolated checks the detected count equals the number of injected errors (see `tests/test_audit.py`). Some checks return larger counts because one injected defect can trip several checks.
- **Unknown unknowns.** The checks find only the rules that were written. A salary that is valid but wrong would pass, and there was no source of truth to compare against.
- **Synthetic data.** The data is generated, so the defect rates and root-cause hypotheses are illustrative. Real findings need validation with the business and with records of how the data was created.
- **SQLite only.** SQLite has no stored procedures, so the reusable audit procedure is a Python script, not a database object.

## Future work
- Port the audit to a real stored procedure in PostgreSQL or MySQL.
- Add a third snapshot, C, and show the trend across A, B and C.
- Add a dashboard of scores over time.
- Let weights be set from a configuration file instead of editing code.
- Add checks for more business rules, such as salary bands per grade.
