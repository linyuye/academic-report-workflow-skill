Use the academic-report-workflow skill. Convert the approved Markdown draft in `$ARGUMENTS` into DOCX.

If a template name is provided, use:

```bash
python scripts/reportflow.py docx --draft draft.md --out report.docx --template template-name
```

After generation, visually verify the DOCX when a renderer is available.
