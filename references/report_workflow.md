# Report Workflow

## Full Workflow

1. Intake teacher requirements.
   - Extract topic, dataset, student constraints, required methods, source-code requirements, formatting rules, deadline, packaging rule, and grading rubric.
   - If a requirement conflicts with user preference, mention the conflict and prefer the teacher's explicit requirement.

2. Build a task map.
   - Data/report tasks: preprocessing, descriptive statistics, figures, modeling, comparison, learning curve, extra exploration.
   - Writing tasks: background, methods, results, interpretation, limitations, improvement.
   - Submission tasks: cover, template, source code, archive naming.

3. Draft Markdown first for long reports.
   - Use Markdown headings mirroring the intended DOCX headings.
   - Put figure placeholders as `![图题](absolute/path.png)`.
   - Put table placeholders as Markdown tables or CSV references.
   - Ask for user review when the topic, tone, or factual interpretation is uncertain.

4. Generate DOCX.
   - Prefer a registered template when available.
   - Preserve teacher-mandated fonts and heading sizes.
   - Insert figures with captions and keep figure/caption together when possible.
   - Use the documents skill render workflow for final visual QA.

5. Finalize.
   - Strip accidental author values such as Codex or Python defaults.
   - Set author/title/subject from user profile or explicit user values.
   - Keep source code and outputs in the packaging notes.

## Default Chinese Course Report Style

- Title page with course, report title, student fields, date.
- Headings: 小四号黑体 when teacher does not override.
- Body: 小四号宋体 when teacher does not override.
- Tables and figure captions: 宋体五号.
- Use concise paragraphs plus tables/figures. Avoid massive code blocks in the main body unless the teacher explicitly requires inline source code.
