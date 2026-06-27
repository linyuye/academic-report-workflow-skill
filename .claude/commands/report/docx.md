Use the academic-report-workflow skill. Convert the approved Markdown draft in `$ARGUMENTS` into DOCX.

If a template name is provided, use:

```bash
python scripts/reportflow.py docx --draft draft.md --out report.docx --template template-name
```

After generation, visually verify the DOCX when a renderer is available.

Apply default Chinese academic formatting unless the teacher gave different rules:

- Heading 1: 宋体二号
- Heading 2: 宋体三号
- Heading 3: 宋体四号
- Body: 宋体小四, 1.5 line spacing, first-line indent two Chinese characters
- Table title: 五号宋体, left-aligned, above the table
- Figure caption: 五号宋体, centered, below figure

If the draft contains formulas, prefer pre-rendered formula images referenced with Markdown image syntax, because they are the most Word-safe option in this workflow.
