# Harness Flow

Use this skill as an interactive production harness, not only as a static recipe.

## Entry behavior

When the user invokes `$codex-deck-creator` without enough source material, start by asking:

> 作り方は3通りです。1) 既存資料/PPTX/PDF/Canvaを書き直す、2) URLやアプリ画面を元に作る、3) テーマだけから構成します。資料・URL・スクショ・テーマのどれかを送ってください。迷う場合は「テーマだけ」と書けば、こちらで構成案から作ります。

Do not ask this if the user already provided enough information, a file, URL, or concrete topic.

Before promising final PNG/PPTX delivery, run a runtime capability gate: confirm slide-image-worker subagents can be spawned and that a worker can access Codex built-in gpt-image-2.0 image generation. If not, stop before image production and deliver only the safe planning artifacts plus a blocker report.

## Source branches

### File-first branch

If a file is provided, read it first and treat it as the strongest source of truth.

Supported inputs include PDF, PPTX, slide images, screenshots, markdown, text notes, CSV-like business notes, URLs, and existing HTML.

Extract:

- reliable facts;
- exact copy that should survive into the deck;
- uncertain claims that need confirmation;
- weak design ideas that should be improved rather than copied;
- screenshot needs and product evidence elements.

Then create the SSOT deck YAML and HTML outline preview.

### Completed-presentation fast path

If the supplied file is already a reasonably complete presentation, skip the HTML outline preview by default and move directly to the cover candidate gate after creating the SSOT deck YAML.

Use this fast path for:

- PPTX files with established slide order and most slide copy already present;
- Canva-exported PDFs that are already close to a finished presentation;
- image sets that clearly represent existing slides;
- decks where the user's likely goal is visual redesign, not structural planning.

Do not use this fast path when:

- the file is only rough notes, screenshots, fragments, or an unstructured brief;
- the slide order is unclear;
- key claims or sections are missing;
- the user explicitly asks to review or rebuild the structure first.

When using the fast path, still extract reliable facts, uncertain claims, screenshot needs, and exact text into `deck/*.deck.yaml`. Then create four cover candidate images immediately.

### Topic-first branch

If the user gives only a topic, research before writing deck claims. Use live search for current or external facts when the topic depends on current facts, market context, public websites, pricing, laws, competitors, or product claims.

Keep citations or source notes in `work/reports/research_notes.md`.

Do not invent facts to make the deck sound stronger. If a fact cannot be verified, write the slide around a safe framing or ask the user.

Then create the SSOT deck YAML and HTML outline preview.

## HTML outline preview gate

Before generating any slide images, create an outline preview unless the completed-presentation fast path applies.

Before building this preview, add or update slide-level screenshot capture plans in the SSOT. The preview must show which real screens will be captured, not just the slide text.

```bash
"$PYTHON_BIN" "$SKILL_DIR/scripts/validate_deck_spec.py" \
  --spec deck/<project>.deck.yaml \
  --workspace . \
  --stage cover \
  --allow-missing-assets

"$PYTHON_BIN" "$SKILL_DIR/scripts/make_outline_preview.py" \
  --spec deck/<project>.deck.yaml \
  --out preview/outline.html
```

Open `preview/outline.html` in the Codex in-app browser when available.

Use this preview to revise:

- slide order;
- message hierarchy;
- exact Japanese copy;
- missing facts;
- visual direction;
- screenshot requirements;
- real screenshot capture plan: target URL/state, viewport, lock scope, expected asset path, timing, and blocked access.

Do not proceed to cover candidates until the outline and screenshot capture plan are good enough, except for the completed-presentation fast path where cover candidates come immediately after SSOT extraction. Even on the fast path, the SSOT should still contain screenshot requirements before image generation.

For any slide that says or implies a real app/page/map/dashboard/document screen, the outline preview should show one of these states:

- `planned`: exact capture target and future asset path are defined;
- `captured`: asset already exists;
- `needs_access`: URL, login, or user session is required;
- `mock_only`: the slide will not claim exact/current product fidelity.

## Design calibration gate

Before cover candidates, add `design_calibration` to the SSOT. The parent should infer this from supplied files, screenshots, URLs, topic notes, audience, and brand cues.

Use this gate to define:

- domain archetype;
- audience and decision context;
- tone and trust level;
- visual density;
- evidence strategy;
- must-include visual elements;
- visual cliches or motifs to avoid;
- what each of the four cover candidates is meant to test.

Do not ask the user many setup questions by default. If the source is ambiguous, make a reasonable calibration and let the four cover candidates become the user-facing alignment step.

## Cover candidate gate

Before generating the full deck, create four intentionally different cover directions:

```bash
"$PYTHON_BIN" "$SKILL_DIR/scripts/validate_deck_spec.py" \
  --spec deck/<project>.deck.yaml \
  --workspace . \
  --stage cover

"$PYTHON_BIN" "$SKILL_DIR/scripts/build_cover_variant_prompts.py" \
  --spec deck/<project>.deck.yaml \
  --out generated/cover_candidate_prompts
```

The prompt files are not the deliverable. The cover candidate gate is complete only after four PNG cover images have been generated and shown to the user.

Delegate the four cover candidates to image-worker subagents and generate them strictly with gpt-image-2.0 via Codex built-in image generation. Save:

```text
generated/cover_candidates/01_editorial_rich.png
generated/cover_candidates/02_product_experience.png
generated/cover_candidates/03_business_story.png
generated/cover_candidates/04_bold_campaign.png
```

Verify the four cover images exist before asking the user to choose:

```bash
"$PYTHON_BIN" "$SKILL_DIR/scripts/check_cover_candidates.py" \
  --covers generated/cover_candidates
```

Do not stop after `build_cover_variant_prompts.py` or after `validate_deck_spec.py --stage cover`. If image generation is possible, the parent must immediately run the four cover image workers. The user should not need to send a follow-up like `画像を生成して`.

Show the four images to the user and ask which direction is closest, what to keep, what to avoid, and whether to combine directions. The user may choose one, combine two, request a fifth direction, or proceed with the parent PM's recommendation.
Also summarize `generated/cover_candidate_prompts/cover_candidate_comparison.md` so the user sees each direction's intent and one parent PM recommendation.

Only after the cover direction is chosen, update the deck design kernel, write `design_genome`, and generate the final slide 01 style anchor.

If gpt-image-2.0/Codex built-in image generation is unavailable, stop here and report the blocker. Do not substitute HTML, SVG, canvas, screenshots of HTML, or local rendering as cover candidates.

## Production gate

After the user chooses the cover direction:

1. delegate final slide 01 to an image-worker subagent as the style anchor;
2. generate or update the per-slide imagegen queue;
3. for topic/text-first decks, confirm every prompt contains visual richness instructions from `richness_plan`;
4. assign one slide image per worker by default, up to 6 concurrent workers;
5. keep the parent as統括リーダー and quality-assurance PM;
6. verify worker reports confirm gpt-image-2.0 and list every required input/reference asset path;
7. verify screenshot-lock slides were generated by gpt-image-2.0 with the real screenshot asset(s) as input/reference, not by later paste/composition;
8. QA every slide and verify deck-wide design consistency and Canva-level richness;
9. rerun failed slides through revision-worker subagents;
10. export preview, contact sheet, PPTX, and text manifest.

If subagents/workers are unavailable, or if gpt-image-2.0/Codex built-in image generation is not exposed to the slide-image-worker context, stop before image production and report the delegated production blocker. The parent must not generate slide images directly as a workaround.

## Parent-agent stance

The parent agent is the統括リーダー and quality-assurance PM. It must not become a slide worker. It owns:

- source truth;
- slide structure;
- visual direction;
- screenshot strategy;
- worker assignment;
- QA and deck-wide design consistency;
- final acceptance.

The parent must not produce final slide images directly. The parent may create HTML outline previews, job boards, prompts, QA reports, and exports, but cover candidates, style anchors, slide images, and revised slide images must be generated by subagents with gpt-image-2.0. Use one slide-image-worker subagent per slide image by default, and require that worker to invoke gpt-image-2.0 from inside its own subagent context. For screenshot lock modes, the worker must attach the screenshot asset(s) to gpt-image-2.0 and generate one integrated image; the parent must not use direct screenshot paste/composition as a workaround.
