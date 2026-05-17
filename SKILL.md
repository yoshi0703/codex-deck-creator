---
name: codex-deck-creator
description: >-
  Public-ready interactive harness for producing polished image-only
  presentation decks from files, URLs, notes, screenshots, existing
  Canva/PPTX/PDF drafts, or topic requests. Use when the user wants Codex to
  automate deck creation including intake, research when needed, SSOT deck YAML,
  HTML outline preview, visual richness gate, four cover candidates,
  user-selected design direction, gpt-image-2.0/Codex built-in image
  generation, screenshot-informed image generation, parent PM/QA review,
  delegated slide-image workers, contact sheets, text manifests, and full-bleed
  PPTX export. Designed to work generically across apps, websites, products,
  services, landing pages, dashboards, documents, and other domains without
  assuming a fixed brand, color, or industry.
---

# Codex Deck Creator

## Core Rules

- Use gpt-image-2.0 via Codex built-in image generation for every cover candidate, style anchor, revision, and final slide image.
- If gpt-image-2.0/Codex built-in image generation is unavailable, stop the image-production phase and report the blocker. Do not substitute HTML, SVG, canvas screenshots, screenshots of HTML, local rendering, or any non-gpt-image-2.0 method as final slide output.
- Do not call the OpenAI API, the OpenAI SDK, or any image-generation API.
- Do not require or read `OPENAI_API_KEY`.
- Behave as an interactive harness: intake first, then either outline preview for rough/topic inputs or direct cover candidates for reasonably complete presentation files, then final production.
- Treat `deck/*.deck.yaml` as the single source of truth for facts, text, design lock, screenshot needs, and output paths.
- Do not assume any fixed product, app, brand, color palette, industry, audience, page type, or SaaS/storefront/map/review motif. Derive those from the user input, supplied files, screenshots, URLs, and SSOT.
- Keep bundled examples, prompts, and generated defaults generic enough for public distribution. Do not include private project names, real customer claims, personal paths, account names, or app-specific assumptions in reusable instructions.
- Export the final deck as image-only: one full-slide PNG per slide, then one full-bleed image per PPTX slide.
- Keep the parent agent as the統括リーダー, quality-assurance PM, producer, and art director. The parent owns source truth, design consistency, QA, rerun decisions, and final acceptance across the whole deck.
- The parent must not generate final slide images itself. Image generation must be delegated to slide-image-worker or revision-worker subagents, one image per worker by default, with the parent reviewing outputs for deck-wide consistency.
- Best-practice image assignment: one slide image = one slide-image-worker subagent = one gpt-image-2.0/Codex built-in image generation job. The parent should hand each worker exactly one `generated/imagegen_queue/slide_XX.imagegen.md` prompt by default, plus the SSOT, style anchor, and any declared screenshot assets.
- The slide-image-worker subagent, not the parent, must invoke gpt-image-2.0 via Codex built-in image generation and save the resulting PNG to the declared `generated/slides/` path.
- Treat use of this harness as a delegated slide-image production request. If the current Codex environment cannot spawn/use the required image workers, stop before image production and report the blocker instead of generating images in the parent thread.
- Before spawning production workers, explicitly check that the worker path can access Codex built-in image generation. If that tool is not exposed to the worker, report BLOCKED and do not attempt an HTML/SVG/canvas/local/API substitute.
- Capture real app/browser screenshots before image generation whenever the slide declares a locked screenshot target.
- When a slide includes or implies a real app screen, dashboard, admin UI, product UI, map, geo-grid, chat transcript, review list, or current service screen, default to `screenshot_lock_composite` or `partial_screenshot_lock_composite` before image generation. Do not let ImageGen invent the primary product evidence.
- For slides with a primary product/page/document/app evidence region, capture that evidence as a real screenshot and allow surrounding cards, charts, annotations, legends, workflow steps, icons, and explanatory controls to be generated mock UI when clearly labeled as illustrative.
- Do not paste screenshots into generated slides after the fact. For any screenshot lock mode, feed the real screenshot asset(s) into gpt-image-2.0 as image input/reference and generate one integrated final slide image that already includes the screenshot evidence.
- Do not run deterministic screenshot composition or local image compositing as a workaround unless the user explicitly asks for a legacy paste/composite output.
- Never fake a locked screenshot target. If access or assets are missing, mark the slide blocked and ask for access/assets or switch to a non-product visual.
- Allow clearly labeled sample/demo values inside mock UI. Reject invented real claims, metrics, pricing, testimonials, rankings, guarantees, compliance/security claims, contact details, or unsupported product capabilities.
- HTML outputs are allowed only for outline/review previews. HTML must never be used as a substitute for gpt-image-2.0 slide images.

## Harness Entry

If the user invokes the skill without enough material, ask this first:

```text
作り方は3通りです。1) 既存資料/PPTX/PDF/Canvaを書き直す、2) URLやアプリ画面を元に作る、3) テーマだけから構成します。資料・URL・スクショ・テーマのどれかを送ってください。迷う場合は「テーマだけ」と書けば、こちらで構成案から作ります。
```

Do not ask this when the user already provided a file, URL, concrete topic, or enough source notes. In that case, start the appropriate branch immediately.

User-facing path:

1. Content: collect files, URLs, screenshots, notes, or topic and create a reviewable outline/SSOT.
2. Direction: generate four rich cover candidates so the user can choose tone, density, and visual system.
3. Production: generate one image-only slide per gpt-image-2.0 worker, using real screenshot assets as image inputs when required.
4. Delivery: review, rerun weak slides, then export preview, contact sheet, text manifest, and full-bleed PPTX.

Copy-paste starter prompts for public distribution:

- `このPPTX/PDF/Canva書き出しを、リッチな営業資料に作り直してください。`
- `このURL/アプリ画面を元に、サービス紹介資料を作ってください。実画面が必要な部分はスクショを使ってください。`
- `テーマだけ渡します。構成案から表紙4案まで作ってください。テーマ: ...`

Branch by input:

- File-first branch: read the supplied file(s), screenshots, URLs, notes, or existing deck and treat them as the strongest source of truth.
- Topic-first branch: if the user gives only a topic such as "新しいアプリの営業資料を作成して", research before making claims. Use live search for current or external facts, public websites, pricing, laws, competitors, or market context. Save source notes to `work/reports/research_notes.md`.
- Mixed branch: if the user provides a topic plus files, use files as source of truth and use research only to fill clearly needed gaps.
- Topic-first and text-first branches must pass a visual enrichment gate before cover candidates. The parent must enrich each slide with a Canva-level visual blueprint so text-only input does not produce sparse, minimal slides.

Use the completed-presentation fast path when the supplied file is already a reasonably complete presentation, such as a PPTX, Canva-exported PDF, or slide-image set with established slide order and most content already written. In that case, read the file, create the SSOT deck YAML, and go directly to the cover candidate gate. Do not require the HTML outline preview gate unless the file is too rough, structurally unclear, or the user asks to review the outline first.

All other branches must pass through these gates before full slide production:

1. Screenshot planning gate: before the first outline preview, decide which slides need real screenshots, what to capture, target URL/state, viewport/crop, lock scope, timing, and asset paths.
2. HTML outline preview gate: create `preview/outline.html`, open it when possible, and revise the structure/copy/screenshot capture plan before image generation.
3. Design calibration gate: add `design_calibration` to the SSOT so the four cover candidates test the right visual axes for this specific app/page/product/audience.
4. Visual richness gate: for rough/topic/text input, add per-slide visual assets, composition layers, mock UI modules, foreground objects, background texture, connector lines, and density requirements to the SSOT.
5. Cover candidate gate: generate four different cover PNG images and ask the user which direction to use before generating the remaining slides. Prompt files alone do not complete this gate.

Read `references/policies/harness_flow.md` for the full harness behavior.

## Start A Deck Workspace

Work in the user's project/output directory, not inside this skill folder.

Create or reuse this structure:

```text
deck/
references/app_screenshots/
work/reports/
generated/imagegen_queue/
generated/cover_candidate_prompts/
generated/cover_candidates/
generated/slides/
generated/contact_sheets/
preview/
```

If Python dependencies are missing, install them in the active environment:

```bash
PYTHON_BIN="${PYTHON_BIN:-$(command -v python3 || command -v python)}"
"$PYTHON_BIN" -m pip install -r "$HOME/.codex/skills/codex-deck-creator/references/python-requirements.txt"
```

If public/local URL screenshots are needed, install the browser runtime once:

```bash
"$PYTHON_BIN" -m playwright install chromium
```

Resolve scripts relative to this skill directory. Use absolute script paths when working outside the skill folder:

```bash
SKILL_DIR="$HOME/.codex/skills/codex-deck-creator"
PYTHON_BIN="${PYTHON_BIN:-$(command -v python3 || command -v python)}"
"$PYTHON_BIN" "$SKILL_DIR/scripts/doctor.py"
```

## Runtime Capability Gate

Before promising final image/PPTX delivery, verify the runtime path:

1. The parent can spawn slide-image-worker subagents.
2. A slide-image-worker can access Codex built-in image generation with gpt-image-2.0 from inside the worker context.
3. Locked screenshot assets exist before production validation.

If this fails, do not pretend the deck was generated. Continue only up to the safe deliverables: SSOT YAML, outline preview, cover/slide prompt queue, and blocker report. Use `references/policies/blocker_and_completion_templates.md` for wording.

## Workflow

### 1. Intake And Research

Read source material: Canva-exported PDF, PPTX, existing slide images, screenshots, markdown/text outline, product URLs, or app URLs.

Separate reliable facts from weak design. Preserve exact service names, pricing, product constraints, URLs, and approved claims. Move uncertain claims into questions or omit them.

For topic-first requests, research enough to create a credible deck structure. Keep the notes and source URLs in `work/reports/research_notes.md`. Do not invent facts to fill gaps.

For detailed starter language, read `references/prompts/CODEX_DECK_CREATOR_MASTER_PROMPT.md`.

### 2. Build The SSOT

Create `deck/<project>.deck.yaml`. Use `references/examples/generic_rich_app_deck.deck.yaml` as a schema example, not as content to copy blindly.

Minimum expected shape:

```yaml
deck:
  title: "Deck title"
  design_lock_id: "short-style-id"
brand:
  name: "Service name"
render:
  style_anchor:
    slide_id: 1
mock_ui_policy:
  allowed: true
design_calibration:
  domain_archetype: "product / service / website / app / report / internal tool / other"
  audience: "who must be persuaded or informed"
  tone: "trustworthy / energetic / executive / friendly / technical / premium / etc."
  evidence_strategy: "screenshots, product mockups, diagrams, photos, documents, charts, or abstract visuals"
  must_include:
    - "important visual elements"
  avoid:
    - "styles, motifs, claims, or visual cliches to avoid"
prompt_kernel: |
  Shared visual direction for every slide.
visual_richness:
  target: "canva-polished"
  density: "rich"
  min_supporting_visuals_per_slide: 6
  max_supporting_visuals_per_slide: 10
text_safety:
  headline_max: 1
  subhead_max: 1
  label_max: 5
  max_chars_per_line: 38
  max_total_chars: 140
slides:
  - id: 1
    title: "Opening"
    role: "What this slide must accomplish"
    layout: "Layout instructions"
    exact_text:
      - "Exact Japanese text to render"
    visual_brief: "Visual direction"
    richness_plan:
      primary_focus: "The one visual element that must dominate"
      hero_visual: "Main phone, dashboard, product scene, map, character, or concept object"
      min_supporting_visuals: 6
      max_supporting_visuals: 10
      supporting_visuals:
        - "Floating card, icon chip, photo tile, chart, map, QR, callout, mascot, or connector"
      must_not_compete_with:
        - "headline"
        - "primary evidence screenshot"
      text_safe_density: "large headline, short labels, no paragraph-heavy generated text"
      layers:
        - "background wash or scene"
        - "hero object"
        - "foreground cards/callouts"
    screenshot:
      mode: "none"
```

For topic-first/text-first requests, the SSOT must not stop at text and a generic `visual_brief`. Add a concrete `richness_plan` for every slide. If a slide lacks a real supplied layout, design it as if creating a polished Canva first draft: strong hero object, multiple supporting modules, visible product/story context, layered depth, and enough detail to feel presentation-ready.

Richness floor:

- Cover/opening slides: one dominant hero object plus at least 6 supporting visual elements, such as app/page UI, dashboard cards, map or spatial context when relevant, access/QR card, mascot/brand device, object/photo tile, message/review-style sample card, connector arrows, icon chips, or soft background scene.
- Body slides: one primary evidence/idea region plus at least 4 supporting explanatory elements.
- Closing/CTA slides: one strong action object plus at least 4 supporting trust/context elements.
- Minimal editorial layouts are allowed only when the user explicitly chooses that direction or the source deck already establishes it.

Read `references/policies/visual_richness_policy.md` before building SSOT for topic-first/text-first decks.
Read `references/policies/design_calibration_policy.md` before cover candidates for public/generic use.

Supported screenshot modes:

- `none`: no screenshot needed.
- `screenshot_reference_imagegen`: screenshot is a visual reference only.
- `screenshot_lock_composite`: whole declared product screen/frame must be used as gpt-image-2.0 screenshot input/reference and integrated into the generated slide.
- `partial_screenshot_lock_composite`: primary evidence element must be used as gpt-image-2.0 screenshot input/reference and integrated into the generated slide; secondary UI may be labeled mock UI.
- `evidence_lock_composite`: one or more evidence assets must be used as gpt-image-2.0 input/reference and integrated into the generated slide.
- `mock_ui_allowed`: generated UI is allowed when clearly labeled as illustrative and not presented as the real/current screen.
- `abstract_ui_only`: use diagrams, abstract cards, or blurred/generic UI only; do not imply exact product fidelity.

Default selection rule: if the slide claims or visually implies a real product screen, choose a lock mode before image generation. Use `partial_screenshot_lock_composite` when one product evidence region must be real and the surrounding components are explanatory.

For lock modes, use paths relative to the deck workspace:

```yaml
screenshot:
  mode: "partial_screenshot_lock_composite"
  lock_scope: "primary map panel"
  capture:
    url: "http://localhost:3000/map"
    state: "demo account with map panel visible"
    viewport: { width: 1440, height: 900 }
    timing: "before cover candidates"
    status: "planned"
    instructions: "crop or capture the primary map panel only"
  lock_targets:
    - name: "map_panel"
      role: "primary_evidence"
      asset_path: "references/app_screenshots/map_panel.png"
      fit: "cover"
      slot: { x: 0.50, y: 0.22, w: 0.40, h: 0.52, radius: 24 }
  mock_secondary_ui:
    - "explanatory cards labeled 表示例"
    - "trend or status chart labeled サンプルデータ"
    - "legend, annotation, workflow step, and next-action card as illustrative UI"
```

Read `references/policies/claim_and_mock_data_policy.md` and `references/policies/element_lock_policy.md` when a deck mixes real product evidence with generated explanatory UI.

### 3. Build HTML Outline Preview

Before generating cover candidates or slide images, create a reviewable HTML outline unless the completed-presentation fast path applies. The outline preview must include a Screenshot Capture Plan section. This section is part of the first user review: it should list each real screenshot to capture, target URL/state, viewport, lock scope, expected asset path, timing, and whether access is blocked.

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

Open `preview/outline.html` in the Codex in-app browser when available. Use it to revise slide order, exact Japanese text, facts, screenshot requirements, screenshot capture plan, and visual intent.

For a reasonably complete supplied presentation, skip this step by default and proceed to cover candidates after SSOT extraction, but still create/update screenshot capture requirements in the SSOT. For rough notes, topic-first requests, unclear decks, or files with missing structure, do not proceed to cover candidates until the outline and screenshot capture plan are good enough or the user explicitly asks to skip this gate.

### 4. Capture Screenshots

Before image generation, collect all required screenshot assets.

If the deck includes product screenshots or product-like UI, first classify each slide as full lock, partial evidence lock, reference only, or mock only. Any primary evidence region, such as an app screen, web page section, dashboard panel, document preview, editor, report, chat, map, or current admin screen, must be captured before the slide-image-worker runs.

Use the safest available path:

- Public/local pages: use Playwright or the in-app browser.
- Signed-in app screens: use the user's approved browser/session and keep capture serialized.
- Multiple states in the same app: use one controlled screenshot-captain pass.

Optional public/local URL helper:

```bash
"$PYTHON_BIN" "$SKILL_DIR/scripts/capture_screenshot_playwright.py" \
  --url "http://localhost:3000/path" \
  --out references/app_screenshots/example.png \
  --width 1440 \
  --height 900
```

If a locked asset cannot be captured, do not proceed as if it exists.

Read `references/policies/screenshot_policy.md` for stricter handling.

### 5. Generate Four Cover Candidates

Before generating the full deck, create four intentionally different cover prompt files. The four covers are a design calibration tool, not only decoration. They should help the user choose tone, density, evidence style, and visual metaphor.

```bash
"$PYTHON_BIN" "$SKILL_DIR/scripts/validate_deck_spec.py" \
  --spec deck/<project>.deck.yaml \
  --workspace . \
  --stage cover

"$PYTHON_BIN" "$SKILL_DIR/scripts/build_cover_variant_prompts.py" \
  --spec deck/<project>.deck.yaml \
  --out generated/cover_candidate_prompts
```

Important: `generated/cover_candidate_prompts/*.imagegen.md` are not cover candidates. They are only worker instructions. The cover candidate gate is incomplete until all four PNGs below exist and are shown to the user.

Immediately delegate these four cover candidates to image-worker subagents and generate them strictly with gpt-image-2.0 via Codex built-in image generation. Do not wait for the user to say "画像を生成して"; "表紙4案" already means four generated images.

```text
generated/cover_candidates/01_editorial_rich.png
generated/cover_candidates/02_product_experience.png
generated/cover_candidates/03_business_story.png
generated/cover_candidates/04_bold_campaign.png
```

After the four cover workers finish, verify that the four images exist before asking the user to choose:

```bash
"$PYTHON_BIN" "$SKILL_DIR/scripts/check_cover_candidates.py" \
  --covers generated/cover_candidates
```

Show all four to the user. Ask which direction is closest, what to keep, what to avoid, and whether to combine directions. The user may choose one, combine two, request a fifth direction, or say to proceed with the parent PM's recommendation.

Also show or summarize `generated/cover_candidate_prompts/cover_candidate_comparison.md`: each direction's purpose and the parent PM's recommended direction in one sentence.

After selection, update `prompt_kernel`, `deck.design_lock_id`, and a short `design_genome` block so all later slide prompts inherit the chosen palette ratio, type scale, card shape, icon style, photo/screenshot treatment, background system, composition rules, and avoid-list. Also save a short `work/cover_selection.md` note.

### 6. Generate Job Board And Image Prompts

Run:

```bash
"$PYTHON_BIN" "$SKILL_DIR/scripts/validate_deck_spec.py" \
  --spec deck/<project>.deck.yaml \
  --workspace . \
  --stage production

"$PYTHON_BIN" "$SKILL_DIR/scripts/build_job_board.py" \
  --spec deck/<project>.deck.yaml \
  --out work/subagent_jobs.csv

"$PYTHON_BIN" "$SKILL_DIR/scripts/build_imagegen_queue.py" \
  --spec deck/<project>.deck.yaml \
  --out generated/imagegen_queue
```

The prompt files in `generated/imagegen_queue/` are the per-slide instructions to feed into Codex built-in image generation. They include exact Japanese text, negative prompts, screenshot mode, and save paths.

### 7. Create The Style Anchor

Delegate final slide 01 to an image-worker subagent first, using the selected cover direction as the design basis. Treat it as the style anchor for palette, spacing, card system, typography feel, visual hierarchy, icon language, and polish level.

Save it to `generated/slides/slide_01.png`. If it uses screenshot lock mode, the worker must feed the screenshot asset(s) into gpt-image-2.0 and generate one integrated final slide image; do not create a raw placeholder for later composition.

Do not fan out the remaining slides until slide 01 establishes a good enough design system.

### 8. Produce Remaining Slides

Assign slide jobs in waves of up to 6 active subagents. Use `references/agent-profiles/*.toml` as role templates for prompts:

- `deck-prompt-planner.toml`
- `screenshot-captain.toml`
- `slide-image-worker.toml`
- `deck-quality-reviewer.toml`
- `revision-worker.toml`

If subagents/workers are unavailable, stop before image production and report that the required delegated image-generation path is blocked. Do not generate slide images in the parent thread.

Each slide worker must:

- receive exactly one slide image job by default, identified by one `generated/imagegen_queue/slide_XX.imagegen.md` file;
- use gpt-image-2.0 via Codex built-in image generation;
- invoke gpt-image-2.0 itself from inside the subagent context, not ask the parent to generate the image;
- use the SSOT and the slide prompt only;
- preserve exact Japanese text;
- use slide 01 as the style anchor;
- for screenshot lock modes, load the declared screenshot asset(s) into gpt-image-2.0 as image input/reference and generate the slide with that screenshot evidence already integrated;
- save final imagegen output to `generated/slides/slide_XX.png`;
- write `work/reports/slide_XX_worker_report.md` with the generation path, model/path confirmation, and every input/reference asset path used.

### 9. Verify Screenshot Integration

For screenshot lock modes, verify that the generated `generated/slides/slide_XX.png` is a single gpt-image-2.0 output that visually integrates the supplied screenshot asset. Reject outputs that look like a late paste, leave an empty screenshot frame, materially redraw the real UI from memory, or omit the screenshot evidence.

### 10. QA And Rerun

Review every slide against the SSOT, slide 01 anchor, screenshot assets, and user comments.

After workers finish, verify their reports:

```bash
"$PYTHON_BIN" "$SKILL_DIR/scripts/check_worker_reports.py" \
  --spec deck/<project>.deck.yaml \
  --reports work/reports
```

The parent PM must check deck-wide design consistency: every completed image should feel like one coherent presentation system across color, typography feeling, spacing, card treatment, icon language, visual density, screenshot framing, and Japanese text hierarchy.

Automatic rerun triggers:

- unsupported real claim, metric, price, testimonial, ranking, guarantee, compliance/security claim, contact detail, or product capability;
- sample/demo number presented as a real headline, KPI, badge, pricing, testimonial, guarantee, ranking, or case-study claim;
- sparse text-only output for a topic/text-first deck when the SSOT or prompt should have produced Canva-level visual richness;
- missing declared hero visual, supporting visual modules, or layered composition from the slide `richness_plan`;
- generated or hallucinated primary product evidence where a map, geo-grid, dashboard, app screen, or current product UI should have been screenshot locked;
- fake generated UI replacing a declared locked screenshot target;
- unreadable or wrong Japanese text;
- strong style drift from slide 01;
- cluttered, cheap, or incoherent layout;
- unauthorized third-party logo.

Do not rerun solely because labeled sample/demo numbers appear inside illustrative UI mockups.

Read `references/policies/quality_gate.md` for scoring.

### 11. Build Preview, Contact Sheet, PPTX, And Text Manifest

Run:

```bash
"$PYTHON_BIN" "$SKILL_DIR/scripts/make_preview.py" \
  --spec deck/<project>.deck.yaml \
  --images generated/slides \
  --out preview/index.html

"$PYTHON_BIN" "$SKILL_DIR/scripts/make_contact_sheet.py" \
  --images generated/slides \
  --count <slide-count> \
  --out generated/contact_sheets/contact_sheet.png

"$PYTHON_BIN" "$SKILL_DIR/scripts/export_pptx_image_only.py" \
  --spec deck/<project>.deck.yaml \
  --images generated/slides \
  --out generated/final_image_only_deck.pptx

"$PYTHON_BIN" "$SKILL_DIR/scripts/export_text_manifest.py" \
  --spec deck/<project>.deck.yaml \
  --out generated/text_manifest.md
```

Open `preview/index.html` in the Codex in-app browser when available. Treat browser comments as visual revision tickets and regenerate only affected slides unless the feedback changes the global design kernel.

## Reference Map

- `references/policies/architecture.md`: parent-led production architecture and concurrency model.
- `references/policies/harness_flow.md`: intake branching, HTML outline gate, cover candidate gate, and production gate.
- `references/policies/runtime_capability_policy.md`: pre-production check for subagents and gpt-image-2.0 availability.
- `references/policies/screenshot_policy.md`: screenshot capture and lock-mode rules.
- `references/policies/element_lock_policy.md`: when to lock evidence versus mock explanation.
- `references/policies/claim_and_mock_data_policy.md`: real-claim rejection and allowed sample UI data.
- `references/policies/visual_richness_policy.md`: Canva-level richness requirements for text-first decks.
- `references/policies/design_calibration_policy.md`: public/generic cover-candidate calibration rules.
- `references/policies/design_genome_policy.md`: how to lock the selected cover direction into reusable design DNA.
- `references/policies/domain_motif_policy.md`: domain-aware motif choices so the skill works beyond one app or industry.
- `references/policies/text_safety_policy.md`: gpt-image text limits, Japanese legibility, and manifest fallback.
- `references/policies/blocker_and_completion_templates.md`: user-facing blocked-state and final-delivery language.
- `references/policies/quality_gate.md`: QA scoring and rerun rules.
- `references/policies/accessibility_and_text_manifest_policy.md`: text manifest and accessibility expectations.
- `references/prompts/`: reusable master, worker, screenshot, and revision prompt language.
- `references/examples/generic_rich_app_deck.deck.yaml`: generic public-ready example deck spec.
- `references/agent-profiles/`: role templates for planner, screenshot captain, slide worker, QA reviewer, and revision worker.
