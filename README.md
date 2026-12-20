# Academic Report Workflow Skill

A portable workflow skill for turning teacher assignment requirements, experiment outputs, Markdown drafts, DOCX templates, figures, and local student profile memory into structured Chinese academic/course reports.

It is designed to be readable by Codex and Claude-style skill runners via `SKILL.md`. Copilot can also use the repository-level instructions in `.github/copilot-instructions.md`.

## What It Does

- Stores local report profile fields such as name, student ID, class, school, course, and major.
- Imports private or school DOCX templates without committing them to Git.
- Infers a report outline from teacher requirements.
- Generates a Markdown draft first for review.
- Converts approved Markdown into DOCX.
- Applies privacy-safe DOCX metadata cleanup.

## Install For Codex

Clone the repository, then copy or symlink it into your Codex skills directory:

```powershell
git clone https://github.com/linyuye/academic-report-workflow-skill.git
Copy-Item academic-report-workflow-skill "$env:USERPROFILE\.codex\skills\academic-report-workflow" -Recurse
```

Then ask Codex to use `academic-report-workflow`.

## Use With Claude

Claude-compatible agents can read the root `SKILL.md`. Claude Code users can also use the example slash-command prompts under `.claude/commands/report/`.

## Use With Copilot

Copilot does not have the same skill-loading contract as Codex/Claude. This repo includes `.github/copilot-instructions.md` so Copilot has the workflow rules when working inside the repository.

## Quick Commands

```powershell
python scripts/reportflow.py memory set student_id=2026000000 name=张三 class=示例专业
python scripts/reportflow.py memory show
python scripts/reportflow.py template import D:\模板\学校通用模板.docx --name school-general
python scripts/reportflow.py template list
python scripts/reportflow.py draft --requirements requirements.txt --out draft.md --title "课程报告"
python scripts/reportflow.py docx --draft draft.md --out report.docx --template school-general
python scripts/reportflow.py metadata --docx report.docx --author "张三" --title "课程报告"
```

## Privacy

Do not commit real profile memory or private school templates. This repository includes only examples:

- `memory/profile.example.json`
- `assets/templates/index.example.json`

Runtime files are ignored by `.gitignore`.

## Metadata Boundary

The metadata command is for privacy and professionalism. It can remove accidental tool names and set truthful author/title fields. It refuses random fabricated edit times.

## Default Chinese Formatting

Unless the teacher gives different rules, generated DOCX files should use:

- Heading 1: 宋体二号
- Heading 2: 宋体三号
- Heading 3: 宋体四号
- Body: 宋体小四, 1.5 line spacing, first-line indent two Chinese characters
- Table title: 五号宋体, left-aligned, above the table
- Figure caption: 五号宋体, centered, below the figure

## Formula Workflow

- Write display formulas as `$$...$$` and inline formulas as `$...$`.
- Render a standalone formula image with `python scripts/reportflow.py math --formula "$$x^2+1=0$$" --out outputs/formula.png`.
- Insert that image in Markdown with `![公式](outputs/formula.png)`.
- Use formula images when Word compatibility matters more than editable equation objects.

## License

The current version is licensed under the [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE).
