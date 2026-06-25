# Metadata Policy

Use metadata cleanup for privacy and professionalism, not deception.

## Allowed

- Set `creator`, `lastModifiedBy`, `title`, `subject`, `keywords`, and `category` to user-provided or profile-derived values.
- Remove accidental tool names such as Codex, python-docx, or temporary usernames when they are not the document author.
- Set created/modified timestamps to current local time during finalization.
- Set total editing minutes only when the user provides a truthful value or when it is derived from actual logged work time.

## Not Allowed

- Do not invent random editing time to misrepresent work history.
- Do not backdate creation or modification times for deception.
- Do not add fake revision counts, fake authors, or fake institutional metadata.

## Preferred Response

If the user asks for fake metadata, offer privacy-safe cleanup instead: "I can remove Codex/tool traces and set the real author/title; I will not fabricate edit history."
