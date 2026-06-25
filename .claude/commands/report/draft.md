Use the academic-report-workflow skill. Interpret the teacher requirements in `$ARGUMENTS`, infer a high-score report outline, and draft Markdown first.

Prefer:

```bash
python scripts/reportflow.py draft --text "$ARGUMENTS" --out draft.md
```

Then review and improve `draft.md` before DOCX generation.
