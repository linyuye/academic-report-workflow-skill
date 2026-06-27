Use the academic-report-workflow skill. Interpret the teacher requirements in `$ARGUMENTS`, infer a high-score report outline, and draft Markdown first.

Default to Chinese academic formatting:

- Heading 1: 宋体二号
- Heading 2: 宋体三号
- Heading 3: 宋体四号
- Body: 宋体小四, 1.5 line spacing, first-line indent two Chinese characters
- Table title: 五号宋体, left-aligned, above table
- Figure caption: 五号宋体, centered, below figure

For formulas, keep LaTeX in Markdown (`$$...$$`) during drafting. If a formula must be inserted into Word safely, render it with `python scripts/reportflow.py math --formula "$$...$$" --out outputs/formula.png` and then reference the image in Markdown.

Prefer:

```bash
python scripts/reportflow.py draft --text "$ARGUMENTS" --out draft.md
```

Then review and improve `draft.md` before DOCX generation.
