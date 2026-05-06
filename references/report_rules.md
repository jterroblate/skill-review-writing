# Report Rules

## Stable Naming

- sentence IDs: `sentence-1`, `sentence-2`, ...
- correction IDs: `correction-1`, `correction-2`, ...
- classes:
  - `err-other`
  - `from-original`
  - `corrected-change`
  - `sentence-link`
  - `correction-block`
  - `score-panel`
  - `report-tab`

Do not invent alternate names.

## Rendering Principle

The renderer is a presenter, not a writer.

It may:

- show or hide blocks
- render anchors/highlights
- project canonical data into HTML/PDF/CSV

It may not:

- invent explanations
- pad missing content with template prose
- convert sparse teacher notes into a fake full teaching template
- run legacy `error_catalog` inference as a fallback authoring path

## Encoding Rule

All JSON inputs to the renderer must be UTF-8. If a report is created on Windows, avoid default PowerShell output encoding because it can replace Chinese text with `?`.

Safe write methods:

- Python `Path.write_text(..., encoding="utf-8")`
- `common.write_json(...)`
- PowerShell `Set-Content -Encoding UTF8`

## Canonical Truth

The final renderer should treat `canonical_sentence_feedback` as the authoring truth.

Projection rules:

- left-side highlights come from the canonical sentence feedback projection
- right-side error cards come from the same canonical projection
- `error_catalog` is an export/reporting projection
- `annotations` are visual projection results, not the source of truth

## Original Correction Tab

- keep the current two-column layout
- clicking a sentence still syncs to the matching correction block
- corrected sentence changes still use light yellow highlight
- show revision advice only when `show_revision_advice = true` and advice exists

For the error card itself, show only:

- error title
- wrong phrase
- `teacher_note.summary_zh`
- the note blocks that actually exist

Do not render:

- empty labels
- empty sections
- placeholder cards
- a fixed five-part explanation layout

## Teacher-Note Style Guardrails

The rendered note should read like a teacher speaking to a student.

Avoid system-sounding filler such as:

- “这里的核心问题是……”
- “更自然的表达方向是……”
- “本句围绕一个局部规律做了定点调整……”

unless that exact wording is genuinely the most natural choice for the sentence.

Reports are expected to pass the quality gate before rendering. The gate checks for:

- template-like wording in student-facing correction text
- overlong Level 1 explanations
- duplicate note blocks
- hidden revision advice that still contains suggestions
- anchors that cut through words
- unresolved local anchors; local word/phrase issues must not fall back to highlighting the first word
- missing or non-ready `editorial_self_review`
- suspicious replacement text such as `????` or mostly-question-mark short labels

## Highlight Rules

- `spelling` -> bold
- `grammar` -> underline
- `other` -> light blue highlight
- corrected changes -> light yellow highlight
- `from_original` in major upgrade -> light green highlight

Spans must be readable:

- align to whole words or natural phrases
- never cut through a word
- for structure issues, prefer a stable anchor over a broken oversized span
- for multi-part connector problems, highlight the safest short anchor and use related anchors for context
- `render_anchors[]` is the render-time projection of the primary anchor plus related anchors; HTML and PDF should mark all render anchors for the same issue
- if a structure issue cannot be anchored safely, render it as sentence-level feedback without left-side word highlighting
- do not use one large blue span to represent "the whole sentence needs rewriting"; if the problem is broad, keep it as sentence-level feedback or use several short related anchors

## Summary / Template / Upgrade Tabs

Keep the current 4-tab structure:

1. `原文批改`
2. `问题总结`
3. `模板句与框架`
4. `升级范文`

These tabs keep their current layout, but their text should remain model-authored and non-template-first.

## PDF Rules

Keep the existing PDF section order and print-friendly behavior.

The PDF should mirror the same canonical sentence feedback projection and should not introduce extra explanation blocks that do not exist in the source data.
