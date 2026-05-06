---
name: skill-review-writing
description: |
  Review, analyze, and correct IELTS-style essays. Generate structured correction reports with
  sentence-by-sentence feedback, error catalog, problem summary, template guidance, upgraded
  writing samples, and rendered HTML/PDF/CSV outputs. Use this skill when the user submits an
  essay for correction, requests writing feedback, or asks for IELTS writing review.
---

# IELTS Writing Review

## When to Use This Skill

Activate when the user:
- Submits an essay for correction or review
- Asks for IELTS writing feedback (Task 1 or Task 2)
- Wants grammar/vocabulary/structure improvement suggestions
- Requests a detailed writing analysis report

## Directory Structure

```
skills/skill-review-writing/
├── SKILL.md
├── requirements.txt
├── scripts/
│   ├── process_essay.py          # Main entry point: generate HTML, PDF, CSV reports
│   ├── input_models.py           # Pydantic models for input/output
│   ├── common.py                 # Shared utilities
│   ├── annotation_layers.py      # Build three-layer sentence annotations
│   ├── correction_blocks.py      # Build correction card blocks for each issue
│   ├── editorial_consolidation.py# Editorial self-review and consolidation
│   ├── html_renderer.py          # Render interactive HTML report
│   ├── pdf_renderer.py           # Render static PDF report
│   ├── export_writer.py          # Write CSV error catalog
│   ├── problem_summary.py        # Generate problem summary section
│   ├── template_guidance.py      # Build template/framework guidance
│   ├── sentence_segmentation.py  # Segment essay into sentences
│   ├── quality_gate.py           # Validate report quality before output
│   ├── audit_skill_integrity.py  # Audit skill integrity
│   ├── run_evaluation_cases.py   # Regression check against evaluation cases
│   ├── validate_evaluation_cases.py
│   └── guidelines/
│       └── correction_quality_guidelines.md
├── references/
│   ├── analysis_contract.md
│   ├── teacher_feedback_examples.md
│   ├── task_type_templates.json
│   └── report_rules.md
├── schemas/
│   ├── request.schema.json
│   └── report.schema.json
├── samples/
│   ├── golden_report_data.json
│   ├── essay_with_prompt.json
│   ├── essay_only.json
│   └── evaluation_cases.json
└── outputs/                      # Generated reports land here
```

## Workflow

When the user submits an essay, follow this workflow:

### Step 1: Parse the Request

Extract from the user's message:
- **essay_text** (required) — The full essay content
- **prompt_text** (optional) — The IELTS task prompt/question
- **essay_title** (optional) — Title for the essay
- **student_name** (optional) — Name to personalize the report
- **output_basename** (optional) — Custom filename prefix for outputs

### Step 2: Load References for Quality Guidance

Before writing the report data, load these references into context:
- `references/analysis_contract.md` — The data contract for report structure
- `references/report_rules.md` — Rendering rules and contracts
- `references/teacher_feedback_examples.md` — Style anchor for teacher feedback
- `references/task_type_templates.json` — Task-type-specific template guidance
- `scripts/guidelines/correction_quality_guidelines.md` — Quality standards for sentence-level corrections
- `scripts/input_models.py` — ⚠️ **CRITICAL**: Read the actual Pydantic model definitions, especially `AuthoringReportModel`, `CanonicalSentenceFeedback`, `TemplateGuidance`, `Upgrades`, `CoreIssueKey`

### Step 3: Build the Essay Body (Sentence Segmentation)

Segment the essay into sentences properly:

```python
import re
def split_sentences(text):
    return [p.strip() for p in re.split(r'(?<=[.!?])\s+', text) if p.strip()]
```

⚠️ **Critical**: Every sentence must end with a proper period `.` / `!` / `?`. If two clauses are joined by a comma (e.g. `"... badly, so goverment ..."`), they will be treated as ONE sentence. Add periods and capitalize the next word where a sentence break is intended.

Count the resulting sentences — each maps to a `sentence-N` and `correction-N` ID.

### Step 4: Write `report_data.json`

Create the structured report data matching the Pydantic `AuthoringReportModel`.

#### Top-Level Fields
```json
{
  "initial_score": { ... },
  "essay": { "paragraphs": [...] },
  "problem_summary": [ ... ],
  "chart": { "slices": [...] },
  "template_guidance": { ... },
  "upgrades": { "minor": ..., "major": ... },
  "canonical_sentence_feedback": [ ... ]
}
```

#### `initial_score`
```json
{
  "overall_band": 4.5,
  "explanation": "English explanation",
  "explanation_zh": "中文解释"
}
```

#### `essay.paragraphs[].sentences[]`
```json
{
  "sentence_id": "sentence-1",
  "correction_id": "correction-1",
  "text": "Original sentence text.",
  "annotations": [
    {"start": 5, "end": 11, "categories": ["spelling"]}
  ]
}
```

#### `canonical_sentence_feedback[]`
Each entry must have:
```json
{
  "sentence_id": "sentence-1",
  "correction_id": "correction-1",
  "sentence_number": 1,
  "diagnostic_draft": [SentenceIssueDraft, ...],
  "teacher_feedback_draft": [SentenceIssueDraft, ...],
  "editorial_self_review": { "naturalness_check_zh": "...", "redundancy_check_zh": "...", "anchor_check_zh": "...", "teaching_value_check_zh": "...", "final_decision": "ready" },
  "editorial_review_draft": [SentenceIssueDraft, ...],  // ⚠️ MUST have at least 1 item
  "problems_found_zh": "中文问题描述",
  "show_revision_advice": true,
  "suggested_revisions_zh": ["中文修改建议1", "中文修改建议2"],
  "corrected_sentence": "Corrected sentence.",
  "corrected_sentence_note_zh": "",
  "corrected_sentence_fragments": [
    {"text": "Unchanged", "highlighted": false},
    {"text": "Changed", "highlighted": true}
  ]
}
```

#### `SentenceIssueDraft` Fields
```json
{
  "issue_id": "iss-1-1",
  "core_issue_key": "spelling",  // ⚠️ MUST be one of the valid literals (see below)
  "explanation_level": "level_1",  // "level_1" | "level_2" | "level_3" | "level_4"
  "display_category": "spelling",  // "spelling" | "grammar" | "other"
  "error_type_zh": "拼写错误",
  "error_type_en": "Spelling Error",
  "anchor": {
    "anchor_text": "socity",
    "left_context": "In modern ",
    "right_context": ", more and",
    "related_anchor_texts": []
  },
  "teacher_note": {
    "summary_zh": "中文总结",  // ⚠️ Must contain Chinese characters!
    "note_blocks": [
      {"kind": "rule", "content_zh": "中文规则说明"}  // ⚠️ Must contain Chinese characters!
    ]
  }
}
```

**⚠️ Valid `core_issue_key` values (from Pydantic Literal):**
- `spelling`, `subject_verb_agreement`, `verb_form`, `countability`, `article_determiner`
- `there_be_misuse`, `connector_scope`, `collocation`, `register`
- `logic_expression`, `punctuation`, `word_choice`, `context_mismatch`
- `style_optimization`, `argument_support`, `task_response`

❌ `gerund_subject` and `sentence_structure` are **NOT valid** — map gerund issues to `verb_form`, sentence structure issues to `logic_expression` or `style_optimization`.

**Valid `note_blocks[].kind` values:** `rule`, `usage`, `context`, `direction`, `warning`, `example`

#### `template_guidance`
```json
{
  "task_type_key": "solution",  // "opinion" | "solution" | "discussion" | etc.
  "task_type_reason_zh": "中文解释为什么是这种题型",
  "prompt_focus_zh": "中文题目解析",
  "prompt_template": {
    "title_zh": "...",
    "task_form_zh": "...",
    "task_form_examples_en": ["..."],
    "prompt_reframing_zh": "...",
    "planning_note_zh": "...",
    "intro_strategy_zh": "...",
    "body_structure_zh": "...",
    "concession_strategy_zh": "...",
    "conclusion_strategy_zh": "...",
    "thesis_options_zh": ["中文选项1", "中文选项2"],  // ✅ MUST be list[str]
    "paragraph_plans": [
      {
        "paragraph_id": "body1",
        "title_zh": "...",
        "purpose_zh": "...",
        "content_points_zh": ["要点1", "要点2"],  // ✅ MUST be list[str]
        "sentence_stems_en": ["..."],
        "example_directions_zh": ["..."]  // ✅ MUST be list[str]
      }
    ],
    "flexibility_note_zh": "..."
  },
  "structure_tree": {
    "node_id": "root",  // ✅ NOT "skeleton"
    "label_zh": "...",
    "note_zh": "...",
    "sample_en": "",
    "children": [
      {
        "node_id": "intro",
        "label_zh": "引言段",
        "note_zh": "...",
        "sample_en": "...",
        "children": []
      }
    ]
  }
}
```

#### `upgrades`

**Minor upgrade** = error-corrected version of the ENTIRE essay. 
- Each element = one corrected paragraph (1:1 mapping to original paragraph count)
- Only fixes spelling, grammar, and vocabulary — keeps original structure and arguments intact
- Example: 6 original paragraphs → `["para1 corrected", "para2 corrected", ..., "para6 corrected"]`

**Major upgrade** = restructured Band 6.5-7.0 upgrade with improved argumentation and structure.

```json
{
  "minor": {
    "paragraphs": ["修正后的第1段全文", "修正后的第2段全文", "修正后的第3段全文"]  // ✅ list[str], 1:1 with original paragraphs
  },
  "major": {
    "word_count": 412,  // ⚠️ must equal actual word count of paragraphs
    "target_band_level_zh": "目标 Band 6.5-7.0",
    "restructure_note_zh": "中文改写说明",
    "new_support_added_zh": ["新增论证1", "新增论证2"],  // ✅ MUST be list[str]
    "paragraphs": [
      {
        "paragraph_role": "introduction",  // only: "introduction" | "body" | "conclusion"
        "focus_zh": "...",
        "fragments": [
          {"text": "...", "from_original": true},
          {"text": "...", "from_original": false}
        ]
      }
    ]
  }
}
```

### Step 5: Run the Generator

Use the reusable generator script:

```bash
# 1. Save request data
python3 -c "import json; json.dump(request_data, open('skills/skill-review-writing/inputs/request.json', 'w'), ensure_ascii=False)"

# 2. Generate report_data.json using the template
python3 skills/skill-review-writing/scripts/generate_report_data.py \
  --input skills/skill-review-writing/inputs/request.json \
  --output skills/skill-review-writing/inputs/report_data.json

# 3. Process into HTML/PDF/CSV
python3 skills/skill-review-writing/scripts/process_essay.py \
  --input skills/skill-review-writing/inputs/request.json
```

### Step 6: Topic Vocabulary (Bilingual)

In the `template_guidance.prompt_template.paragraph_plans`, **always include English translations** for topic-specific Chinese terms in the `content_points_zh` array. This helps the student learn the exact English expressions they need.

Format: `"中文术语 (English term / alternative)"`

Example topic vocabulary by task type:
- **交通/环境**: 限行政策 (license plate rationing), 拥堵收费 (congestion charging), 尾气排放 (exhaust fumes / emissions), 新能源汽车 (EVs / new energy vehicles), 充电桩 (charging piles / charging infrastructure)
- **教育**: 学费补贴 (tuition subsidies), 教育资源分配 (allocation of educational resources), 应试教育 (exam-oriented education)
- **科技**: 人工智能 (artificial intelligence / AI), 自动化 (automation), 隐私保护 (privacy protection)
- **社会**: 老龄化 (aging population), 城市化 (urbanization), 贫富差距 (income inequality / wealth gap)

This also applies to `thesis_options_zh` — include English in parentheses for key terms.

### Step 7: Deliver Results

Present the user with:
1. A summary of key findings (score, main issues, recommendations)
2. File paths to the generated reports:
   - `outputs/<basename>_correction_report.html` — Interactive HTML report
   - `outputs/<basename>_correction_report.pdf` — Static PDF report
   - `outputs/<basename>_error_catalog.csv` — Error catalog
3. Copy files to `~/Desktop/作文批改/<essay-name>/` for the user to access

## IELTS Scoring Guidelines (Critical)

### The Four Criteria

| Criterion | What it measures | Common over-penalization trap |
|-----------|-----------------|-------------------------------|
| **Task Response (TR)** | Did they answer the question? Are ideas relevant and developed? | ❌ Don't confuse "limited development" with "irrelevant" — a Band 5 essay can have relevant but underexplored ideas |
| **Coherence & Cohesion (CC)** | Is the structure logical? Paragraphing? Linking? | ❌ Don't ignore a clear 5-paragraph structure just because of grammar errors — structure is a separate criterion |
| **Lexical Resource (LR)** | Vocabulary range, word choice, spelling | ✅ This is where spelling errors and basic vocab hurt most |
| **Grammatical Range & Accuracy (GRA)** | Sentence variety, grammar accuracy | ✅ This is where S-V agreement and verb form errors hurt most |

### Band Descriptor Quick Reference

#### Band 6 (the most common target)
- **TR**: Addresses all parts of the prompt; presents a clear position; main ideas are relevant but may be insufficiently developed
- **CC**: Arranges information coherently; uses cohesive devices effectively (may be somewhat mechanical)
- **LR**: Adequate range for the task; uses less common vocabulary with some errors; word choice may be imprecise
- **GRA**: Uses a mix of simple and complex sentence forms; some errors in grammar/punctuation but they rarely reduce communication

#### Band 5
- **TR**: Addresses the task only partially; position may be unclear; ideas are present but limited
- **CC**: Some organization but may lack overall progression; inadequate use of cohesive devices
- **LR**: Limited range; noticeable errors in word choice/spelling that may cause some difficulty for the reader
- **GRA**: Limited range of structures; frequent grammatical errors that may cause some difficulty

#### Band 7
- **TR**: Addresses all parts fully; presents a clear position throughout; develops main ideas with support
- **CC**: Logically organizes information; uses a range of cohesive devices appropriately
- **LR**: Sufficient range to allow some flexibility and precision; uses less common vocabulary with some awareness of style/collocation; occasional errors
- **GRA**: Uses a variety of complex structures; produces frequent error-free sentences; good control with only occasional errors

### 🚫 Common Scoring Mistakes (What I Got Wrong)

1. **Counting errors instead of evaluating communication** — A Band 5 essay can have 15+ spelling errors and still be Band 5 if the message is clear. Don't use error count as a direct score calculator.

2. **Ignoring structure when language is weak** — Even with bad spelling, if the essay has clear paragraphs, topic sentences, and logical flow, CC can be 5.5-6.0. Don't let LR/GRA drag down TR/CC.

3. **TR ≠ "many ideas"** — A Band 5.5 essay can have only 2-3 main points. What matters is whether those points address the prompt and have some explanation (even minimal).

4. **Spelling penalty ceiling** — In IELTS, spelling errors primarily affect LR, not TR or CC. Don't deduct from all four criteria for one type of error.

### Recommended Scoring Approach

```
1. Assess TR and CC FIRST, ignoring language errors
2. THEN assess LR and GRA based on language quality
3. Calculate average of all four
4. Round to nearest 0.5 (per IELTS rules)
```

### Band Conversion Examples

| Profile | TR | CC | LR | GRA | Average → Final |
|---------|----|----|----|-----|-----------------|
| Clear structure, weak spelling, basic grammar | 5.5 | 6.0 | 5.0 | 5.0 | 5.4 → **5.5** |
| Addresses prompt, many spelling errors, S-V issues | 5.5 | 5.5 | 4.5 | 5.0 | 5.1 → **5.0** |
| Good ideas, poor grammar, some vocab | 6.0 | 5.5 | 5.5 | 4.5 | 5.4 → **5.5** |
| Off-topic, good English | 4.0 | 5.5 | 6.0 | 6.0 | 5.4 → **5.5** (but TR caps it) |

### Key Principle

> **The question isn't "how many errors?" — it's "does the reader understand the message despite the errors?"**

Band 5 essays communicate. Band 4 essays struggle to communicate. If you can follow the argument despite the mistakes, it's very likely Band 5+, not Band 4.

## Critical Quality Gate Rules

The renderer's quality gate enforces these checks. Violations will cause the script to error out:

### Chinese Content Check
All `content_zh`, `summary_zh`, `problems_found_zh`, `suggested_revisions_zh`, and `corrected_sentence_note_zh` fields **must contain at least one Chinese character**. 

❌ Bad: `"socity → society"` (no Chinese)
✅ Good: `"socity 改为 society"`
❌ Bad: `"Driving during rush hour is stressful."` (no Chinese)
✅ Good: `"动名词作主语的例子：Driving during rush hour is stressful."`

### Fragment Coverage Check
Each visibly changed word in the `corrected_sentence` must be explainable by at least one issue in `editorial_review_draft`. If the diff shows too many changes relative to issues, the gate rejects the report.

**Rule of thumb**: If a corrected sentence changes more than 2× the number of issues, either add more issues or revert some changes from the corrected sentence.

### Anchor Resolution Check
Every `anchor_text` in `editorial_review_draft` must be a **substring of the original sentence text**. Case-sensitive matching. Test this before finalizing:
```python
for iss in fb['editorial_review_draft']:
    assert iss['anchor']['anchor_text'] in original_text, f"Anchor '{iss['anchor']['anchor_text']}' not found in '{original_text}'"
```

### `editorial_review_draft` Must Have ≥1 Item
Every sentence's `editorial_review_draft` must contain at least 1 issue—even for perfect sentences, include a general "no issues" card.

### `template_guidance.structure_tree` Must Use `children` Array
The tree uses `node_id` / `label_zh` / `note_zh` / `sample_en` / `children` fields with recursive `children` arrays — NOT a flat `skeleton` list.

## Prerequisites

Python dependencies are pre-installed. Verify with:
```bash
python3 -c "import pydantic, reportlab, yaml; print('OK')"
```

## Reusable Generator Script

For new essays, copy and adapt the template at:
```
skills/skill-review-writing/inputs/generate_report.py
```

This file contains the complete workflow with helper functions (`iss()`, `sf()`, `nb()`, `review()`) that properly produce the `AuthoringReportModel` structure. Modify:
1. `PARA_TEXTS` — The essay paragraphs
2. `sf_data()` — Per-sentence feedback data
3. `initial_score`, `problem_summary`, `chart` sections
4. `template_guidance` and `upgrades`

Then run:
```bash
python3 skills/skill-review-writing/inputs/generate_report.py
python3 skills/skill-review-writing/scripts/process_essay.py --input skills/skill-review-writing/inputs/request.json
```

## Sample Data

For testing:
```bash
python3 skills/skill-review-writing/scripts/run_evaluation_cases.py \
  --report-data skills/skill-review-writing/samples/golden_report_data.json
```

## Debugging Common Errors

| Error | Cause | Fix |
|-------|-------|-----|
| `core_issue_key` validation error | Used a literal not in the allowed set | Map to valid key: gerund→verb_form, sentence_structure→logic_expression |
| `editorial_review_draft` list empty | Every sentence needs ≥1 issue | Use diag list as fallback |
| `upgrades.minor.paragraphs` not string | Minor upgrades use list[str] | Change to string list |
| `paragraph_role` invalid | Only 'introduction'/'body'/'conclusion' | Remap custom roles |
| Quality gate: English-only | Chinese fields lack Chinese chars | Add Chinese text to all content_zh/summary_zh fields |
| Quality gate: fragments mismatch | Too many changes for issues | Simplify corrected sentence or add issues |
| Anchor not found | Sentence splitting mismatch | Run split_sentences() first and match IDs |
| Sentence count off-by-1 | Missing periods between sentences | Add `.` after each sentence, capitalize next word |
| `word_count` mismatch | Major upgrade word_count field | Count actual words and update field |
| `thesis_options_zh` not list | Using string instead of list[str] | Wrap in [ ]
