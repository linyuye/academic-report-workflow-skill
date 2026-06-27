---
name: academic-report-workflow
description: Build repeatable Chinese academic/course-report workflows from teacher requirements, experiment outputs, Markdown drafts, DOCX templates, local student profile memory, figures, tables, and final packaging. Use when the user asks to write, polish, template, automate, or standardize a course report, graduation-style report, lab report, homework report, DOCX report, teacher requirement interpretation, report outline generation, local profile reuse, slash-command report workflow, or report metadata/privacy cleanup.
---

# Academic Report Workflow

Use this skill to turn a teacher's assignment text plus local experiment artifacts into a reusable report workflow: remember profile fields, choose/import a DOCX template, infer the report outline, draft Markdown for review, then generate a formatted DOCX with figures/tables and safe metadata cleanup.

## Operating Pattern

1. Read the teacher requirements and identify deliverables, formatting rules, deadline, naming rules, required sections, data/model tasks, and attachments.
2. Load local profile memory only when needed: `scripts/reportflow.py memory show`.
3. Use template assets when a DOCX template is requested or already registered: `scripts/reportflow.py template list`.
4. Draft in Markdown first when the user wants review or when the report is long.
5. Convert the approved Markdown into DOCX, insert images/tables, then use the documents skill to render and visually verify the DOCX when available.
6. Clean document metadata for privacy. Do not fabricate false edit history; set author/title/company from local profile or user-provided values, and set total editing time only when the user provides a truthful value.

## Default Chinese Formatting

When the teacher does not override formatting, produce DOCX with:

- Heading 1: 宋体二号
- Heading 2: 宋体三号
- Heading 3: 宋体四号
- Body: 宋体小四, 1.5 line spacing, first-line indent two Chinese characters
- Table title: 五号宋体, left-aligned, above the table
- Figure caption: 五号宋体, centered, below the figure

## Formula Workflow

- Write formulas in Markdown as `$$...$$` for display math or `$...$` for inline math.
- Use `scripts/reportflow.py math --formula "$$...$$" --out formula.png` to render a formula image when you want a guaranteed Word-safe insertion.
- Insert the generated image into Markdown with `![公式](absolute/path/to/formula.png)`.
- Prefer formula images for complex derivations, matrices, and multi-line equations when Word compatibility matters more than editable math objects.

## Slash Commands

Interpret these as workflow commands even if the runtime does not natively expose slash commands:

- `/report remember key=value ...` stores local profile fields in `memory/profile.json`.
- `/report profile` shows stored profile fields with sensitive values masked unless the user asks for full values.
- `/report template import <path> name=<template-name>` registers a DOCX template under `assets/templates/`.
- `/report template list` lists available templates.
- `/report draft <requirements-file>` creates a Markdown outline/draft from teacher requirements.
- `/report docx <draft.md> template=<name>` converts Markdown to DOCX using the selected template.
- `/report finalize <report.docx>` applies privacy-safe metadata cleanup and prepares packaging notes.

## Scripts

Use `scripts/reportflow.py` from the skill root for deterministic operations:

```powershell
python scripts/reportflow.py memory set student_id=2026000000 name=张三 class=示例专业
python scripts/reportflow.py template import D:\模板\学校通用模板.docx --name school-general
python scripts/reportflow.py draft --requirements requirements.txt --out draft.md
python scripts/reportflow.py docx --draft draft.md --out report.docx --template school-general
python scripts/reportflow.py metadata --docx report.docx --author "张三" --title "课程报告"
```

## Outline Heuristics

For teacher requirement texts, default to a high-scoring report structure unless the teacher mandates another structure:

1. 研究背景与内容
2. 数据与特征工程
3. 实验设计
4. 实验结果与分析
5. 附加探索或学习曲线
6. 总结、思考与改进
7. 附录：源代码、数据、提交说明

When requirements mention formulas, hand derivation, drawings, source code, ablation, learning curves, or extra experiments, add them as dedicated subsections instead of burying them in the summary.

## References

- Read `references/report_workflow.md` when planning a full report from raw requirements.
- Read `references/outline_heuristics.md` when the section structure is ambiguous.
- Read `references/metadata_policy.md` before editing DOCX metadata.

## Privacy And Memory

Local memory is intentionally local. Do not upload or expose `memory/profile.json`. Mask sensitive fields in user-facing summaries unless the user explicitly asks to show them. Do not store passwords, ID-card numbers, phone numbers, or email credentials in this skill memory.
