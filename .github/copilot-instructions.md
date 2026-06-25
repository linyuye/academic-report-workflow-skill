# Copilot Instructions

This repository is a portable academic report workflow skill.

When asked to work on reports:

1. Read `SKILL.md` first.
2. Use `scripts/reportflow.py` for memory, template import/list, intent extraction, Markdown draft creation, DOCX conversion, and metadata cleanup.
3. Do not commit `memory/profile.json`, private DOCX templates, generated reports, raw datasets, or assignment-specific outputs.
4. Draft long reports in Markdown before generating DOCX.
5. Treat metadata cleanup as privacy-safe cleanup only; do not fabricate edit history.
6. Prefer teacher requirements over generic templates when they conflict.
