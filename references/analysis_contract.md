# Analysis Contract

Build `report_data.json` so the renderer can run without making content decisions.

Always write `report_data.json` as UTF-8. If Chinese text is written through a non-UTF-8 Windows shell path, it may become literal `?` characters before the renderer sees it, and that damage cannot be recovered.

## Model Alignment (Pydantic-Compatible Fields)

⚠️ **CRITICAL**: The `report_data.json` you write must pass `AuthoringReportModel.model_validate()`. Read `scripts/input_models.py` before authoring. Key constraints:

### Valid `core_issue_key` values (Pydantic Literal)
`spelling`, `subject_verb_agreement`, `verb_form`, `countability`, `article_determiner`, `there_be_misuse`, `connector_scope`, `collocation`, `register`, `logic_expression`, `punctuation`, `word_choice`, `context_mismatch`, `style_optimization`, `argument_support`, `task_response`

❌ `gerund_subject`, `sentence_structure` - NOT valid. Map gerund issues → `verb_form`. Map structural issues → `logic_expression` or `style_optimization`.

### Valid `paragraph_role` values (Major Upgrade)
Only `"introduction"`, `"body"`, `"conclusion"` - NOT `"intro"`, `"body1"`, `"concession"`, etc.

### `template_guidance.structure_tree`
Uses `node_id` / `label_zh` / `note_zh` / `sample_en` / `children[]` (recursive). ❌ NOT a flat `skeleton` list.

### `template_guidance.prompt_template`
Must also include: `thesis_options_zh` (list[str]), `paragraph_plans` (list of TemplateParagraphPlan), `flexibility_note_zh` (str). See `PromptTemplatePlan` in input_models.py for exact fields.

### `upgrades.minor.paragraphs`
Must be `list[str]` — each element is ONE CORRECTED PARAGRAPH (1:1 mapping to original paragraphs).

- The minor upgrade = error-corrected version of the FULL essay
- Only fix spelling, grammar, vocabulary — do NOT restructure or rewrite arguments
- Each paragraph stays the same length and structure as the original
- Example: an essay with 6 paragraphs → `["para1 corrected", "para2 corrected", ..., "para6 corrected"]`
- ❌ NOT a single string containing just one paragraph
- ❌ NOT list of dicts with fragments

### `upgrades.major.new_support_added_zh`
Must be `list[str]`. ❌ NOT a single string.

### `editorial_review_draft`
Must have ≥1 item per sentence (`min_length=1`). Use `diagnostic_draft` as fallback if no editorial pass is needed.

## Primary Authoring Principle

The model, not the code, should be the main author of student-facing correction content.

That means:

- diagnosis is model-authored
- teacher explanation is model-authored
- editorial cleanup is model-authored

The code should mainly do:

- minimal shape validation
- anchor/span repair for display
- projection into renderer/export structures

## Soft Guidance Reference

Before authoring sentence-level correction, read `scripts/guidelines/correction_quality_guidelines.md` as system-style soft guidance.

This reference should shape:

- error diagnosis and level judgement
- teacher-facing-to-student explanation quality
- `problems_found_zh`
- `teacher_note.summary_zh`
- `teacher_note.note_blocks[]`
- `suggested_revisions_zh`
- `corrected_sentence_note_zh`
- the editorial pass that removes repetition and system-like wording

It should not shape:

- HTML rendering
- PDF rendering
- annotation drawing
- JSON schema
- quality-gate if/else rules

The current skill is Codex-native: there is no local LLM API wrapper in `process_essay.py`. The practical injection path is therefore the skill context itself: load the guidance before producing `report_data.json` and apply it throughout `diagnostic_draft`, `teacher_feedback_draft`, and `editorial_review_draft`.

Do not copy the guidance wording into the report. Use it to decide what deserves explanation, how deep the explanation should be, and whether a point is an actual error or only an improvement.

## Required Authoring Layers

For each sentence, the model must reason in three layers and write them into `canonical_sentence_feedback`:

1. `diagnostic_draft`
   - identify candidate issues
   - assign `core_issue_key`
   - assign `explanation_level`
   - provide display anchors
2. `teacher_feedback_draft`
   - write like a teacher reacting to this exact sentence
   - explain only the parts worth teaching
3. `editorial_review_draft`
   - remove repetition
   - merge same-core labels
   - keep only the final student-facing version

Before `editorial_review_draft`, write `editorial_self_review`. This is not shown to the student. It forces the model to check whether the teacher draft is ready to render.

Only the editorially reviewed issues should reach the final report.

Important distinction:

- Merge labels that explain the same language problem.
- Do not merge independent problems just because they occur in the same sentence.

If `corrected_sentence` visibly changes several independent parts of the sentence, the final issue list must cover those changes. A broad structure/logic issue may cover several edits, but a narrow issue such as word choice, collocation, spelling, countability, or verb form should not be the only card when the corrected sentence also changes other independent phrases.

Broad issues are not a shortcut for hiding local corrections. If a corrected sentence changes spelling, word form, collocation, and sentence structure at the same time, keep concise local cards for the independent local errors and use the broad card only for the structure/logic point.

Examples:

- `In my opinion, the bad points of fast food are bigger than its good parts.` If the correction changes `bad points`, `bigger than`, and `good parts`, explain the informal wording and the comparison vocabulary, or avoid making unexplained extra changes.
- `Although it is cheap and fast, long term eating is danger to body.` If the correction changes `long term eating`, `danger to body`, and the article before `body`, cover these as concise independent issues unless one broader explanation genuinely covers the whole phrase.

## Authoring Shape

The canonical sentence-level object should carry:

- `sentence_id`
- `correction_id`
- `sentence_number`
- `diagnostic_draft`
- `teacher_feedback_draft`
- `editorial_self_review`
- `editorial_review_draft`
- `problems_found_zh`
- `show_revision_advice`
- `suggested_revisions_zh`
- `corrected_sentence`
- `corrected_sentence_note_zh`

`corrected_sentence_fragments` should mark changed parts with `highlighted: true`. If the model leaves all fragments unhighlighted while the corrected sentence differs from the original, the projection layer will ignore those fragments and rebuild yellow edit highlights from a deterministic diff.

Each final issue in `editorial_review_draft` should carry:

- `issue_id`
- `core_issue_key`
- `explanation_level`
- `display_category`
- `error_type_zh`
- `error_type_en`
- `anchor`
- `teacher_note`

For multi-part structure issues, `anchor.related_anchor_texts[]` should list the other short words or phrases that need visible marking. The projection layer turns the primary anchor plus related anchors into `render_anchors[]`.

## Editorial Self-Review Shape

Each sentence must include:

- `naturalness_check_zh`: does the final wording sound like a teacher rather than a system?
- `redundancy_check_zh`: what repetition was removed or confirmed absent?
- `anchor_check_zh`: why the chosen anchor is readable and not a broken span
- `teaching_value_check_zh`: why the final explanation depth matches the issue level
- `final_decision`: must be `ready`

Keep these checks short. They are internal quality controls, not student-facing explanations.

In `teaching_value_check_zh`, also verify that the corrected sentence does not contain hidden independent edits. If you made multiple meaningful edits, either keep multiple concise issue cards or explain why one broad issue covers all of them.

## Teacher Note Rules

`teacher_note` is the preferred student-facing explanation container:

- `summary_zh`
- optional `note_blocks[]`

Allowed `note_blocks.kind` values:

- `rule`
- `usage`
- `context`
- `direction`
- `warning`
- `example`

Important:

- do not force all kinds to appear
- do not force a fixed order
- do not fill blocks just to make the card look complete
- use `teacher_feedback_examples.md` for positive and negative style examples
- each kept issue should have one teaching purpose; if two blocks make the same point, keep the stronger one

## Level Density Rules

- `level_1`
  - direct-fix, low teaching value
  - brief correction only
  - no mini lecture
- `level_2`
  - one local reusable rule or collocation point
  - focus on one core thing
- `level_3`
  - structure / logic / context / usage-distribution
  - explain the real mechanism
- `level_4`
  - advanced expression, register, task-response, argument support, or discourse-level optimization
  - treat it as "can be improved" unless it is also a clear local error
  - do not force these issues into grammar/collocation labels just because the old schema had no high-level category

Use level as a soft density limit, not as a fixed prose template.

## Editorial Self-Review

Before writing the final `editorial_review_draft`, the model must review the teacher draft as an editor and summarize the review in `editorial_self_review`. Check:

- Does this sound like a teacher talking to this student, not a system?
- Is any simple error explained more than necessary?
- Are two labels explaining the same core issue?
- Does every note block add new information?
- Does the anchor point to a readable complete word or phrase?
- For complex issues, does the note explain the real structure, context, or logic problem rather than only saying "不自然"?

Only the edited result should be placed in `editorial_review_draft`.

## Anchor Guidance

Anchors are the authoring truth for display.

Provide:

- `anchor_text`
- optional `left_context`
- optional `right_context`
- optional `related_anchor_texts[]`

Use raw offsets only as optional hints.

Local language issues must have a stable local anchor. If spelling, verb form, countability, articles, `there be`, collocation, register, punctuation, or word choice cannot be located in the sentence, the renderer will reject the report instead of guessing a span. Connector-scope and sentence-level logic issues may degrade to sentence-level feedback when no safe local span exists; in that case the left essay should not show a word-level mark for that issue.

Do not force bad spans:

- do not cut through a word
- do not merge distant issues into one oversized span unless the structure genuinely needs one anchor
- for structure problems, one primary anchor plus related anchors is preferred over a broken large span
- if a broad structure is the problem, use a short primary anchor such as `however`, `but`, `because`, or `so`, and put the wider structure in `related_anchor_texts`
- do not use the whole sentence as an `other` highlight for broad rewrite advice; if the problem is sentence-level, let it remain sentence-level feedback instead of blue-highlighting the full sentence
- examples:
  - `although ... but ...`: primary anchor `but`, related anchor `Although`
  - `because ... so ...`: primary anchor `so`, related anchor `Because`

## Correction Block Guidance

The sentence block should stay light.

- `problems_found_zh`: one short sentence
- `teacher_note`: the main explanation lives in the issue cards, not in repeated sentence-level prose
- `suggested_revisions_zh`: only when the student probably cannot self-revise after reading the issue cards
- `corrected_sentence_note_zh`: optional. Leave it empty for spelling, word-form, simple grammar, and direct collocation fixes. Use it only when the corrected sentence involves a meaningful structure, logic, tone, or argument adjustment that is not already clear from the issue card.

The corrected sentence must not introduce unexplained teaching edits. After editing a sentence, compare the highlighted fragments with `editorial_review_draft`:

- one narrow issue card should not cover three or more separate highlighted fragments
- if several local errors are fixed, keep several short cards rather than hiding them
- if a highlighted fragment is only a stylistic polish and not important enough to explain, remove that polish from the corrected sentence

## Quality Gate Requirements (Critical)

⚠️ The quality gate (`scripts/quality_gate.py`) actively validates your report before rendering. These checks will REJECT your output if violated:

### Chinese Content in Chinese Fields
All `content_zh`, `summary_zh`, `problems_found_zh`, `suggested_revisions_zh`, and `corrected_sentence_note_zh` fields **must contain at least one Chinese (CJK) character**. Pure English or English-only arrow notation (like `socity → society`) is rejected.

✅ `"socity 改为 society(拼写)"`
✅ `"动名词作主语示例:Driving during rush hour is stressful."`
❌ `"socity → society"`
❌ `"government = govern + ment"`

### Fragment Coverage
Every visibly changed word in `corrected_sentence` (compared to original) must be explainable by an issue in `editorial_review_draft`. If the diff shows more than ~2× changes vs issues, the gate rejects.

**Fix**: Either consolidate highlighted fragments, add more issues, or simplify the corrected sentence.

### Anchor Resolution
Every `anchor_text` in `editorial_review_draft` must be a literal substring of the original sentence text. Case-sensitive. Always test:
```python
assert anchor_text in original_sentence_text
```

### Other Gate Checks
- Template-like wording (`"这里的核心问题是"`, `"更自然的表达方向"`) triggers rejection
- Overlong Level 1 explanations get flagged
- Duplicate `note_blocks` blocked
- `editorial_self_review.final_decision` must be `"ready"`
- `????` or mostly-question-mark labels blocked

## Major Upgrade Source Highlights

For `upgrades.major.paragraphs[].fragments[]`, mark `from_original: true` on content that comes from the student's original ideas, even when rewritten in stronger language.

Use `from_original: false` for genuinely new reasoning, new examples, or newly added argument support. Do not leave the whole major upgrade unmarked; the renderer has no reliable way to infer semantic source origin after the fact, so the quality gate will reject reports without meaningful `from_original` coverage.

Do not restate the same explanation across:

- sentence summary
- issue card
- revision advice
- corrected sentence note

Do not write generic corrected-sentence notes such as "修改后句子更准确", "表达更自然", or "更符合 IELTS 议论文语气". If the note does not name the specific structural or logical change, omit it.

The render step runs a quality gate. It may reject reports that contain obvious template wording, overlong Level 1 explanations, duplicate note blocks, or anchors that cut through words.

## Topic Vocabulary (Bilingual)

In `template_guidance.prompt_template.paragraph_plans[].content_points_zh`, include English translations for topic-specific Chinese terms:

```json
"content_points_zh": [
    "限行政策 (license plate rationing)",
    "拥堵收费 (congestion charging)",
    "新能源汽车推广 (EV promotion)"
]
```

Format: `"中文术语 (English equivalent / alternative)"`

This helps students learn the exact English expressions for their IELTS essay topics.


## Fixed Evaluation Set

Use `samples/evaluation_cases.json` when checking changes to the correction behavior. The cases cover:

- Level 1 quick fixes
- countability
- simple and complex subject-verb agreement
- there-be misuse
- verb-noun, adjective-noun, and adverb collocation
- connector scope
- direct translation and context mismatch
- mixed-error adversarial sentences

The cases define expected behavior, not exact wording.

## Essay-Level Sections

The model must still provide:

- `initial_score`
- `problem_summary`
- `chart`
- `template_guidance`
- `upgrades`

But these sections should also be written naturally, not as rigid canned templates.
