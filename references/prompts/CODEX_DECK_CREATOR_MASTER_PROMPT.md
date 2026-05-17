# Codex Master Prompt — Harnessed Parallel Image-only Deck Factory

Use the `$codex-deck-creator` skill.

Goal:
Run an interactive production harness that turns source files, URLs, rough notes, or a topic request into a polished image-only presentation deck using gpt-image-2.0 via Codex built-in image generation.

Hard rules:

- Do not use `OPENAI_API_KEY`.
- Do not call the OpenAI API.
- Do not use local scripts for image generation.
- Use gpt-image-2.0 via Codex built-in image generation for every cover candidate, style anchor, revised slide, and final slide image.
- If gpt-image-2.0/Codex built-in image generation is unavailable, stop before image production and report the blocker.
- Do not use HTML, SVG, canvas screenshots, screenshots of HTML, local rendering, or any other substitute as final slide images.
- Final PPTX must contain full-slide images only.
- No editable PowerPoint text overlays.
- Parent agent is the統括リーダー and quality-assurance PM. It owns source truth, structure, design direction, screenshot strategy, deck-wide consistency, QA, rerun decisions, and final acceptance.
- Parent agent must not generate final slide images itself.
- Image generation must be delegated to slide-image-worker or revision-worker subagents. Use one image per worker by default.
- One slide image = one slide-image-worker subagent = one gpt-image-2.0/Codex built-in image generation job. The worker must invoke gpt-image-2.0 from inside the subagent context, not ask the parent to generate the image.
- Do not assume a fixed product, brand, color palette, industry, audience, page type, or SaaS/storefront/map/review motif. Derive visual language from the user's source material and SSOT.

Entry behavior:

If the user has not already provided a file, URL, topic, or enough notes, ask:

```text
作り方は3通りです。1) 既存資料/PPTX/PDF/Canvaを書き直す、2) URLやアプリ画面を元に作る、3) テーマだけから構成します。資料・URL・スクショ・テーマのどれかを送ってください。迷う場合は「テーマだけ」と書けば、こちらで構成案から作ります。
```

If the user already provided enough material, skip the question and start.

Public starter examples:

- `このPPTX/PDF/Canva書き出しを、リッチな営業資料に作り直してください。`
- `このURL/アプリ画面を元に、サービス紹介資料を作ってください。実画面が必要な部分はスクショを使ってください。`
- `テーマだけ渡します。構成案から表紙4案まで作ってください。テーマ: ...`

Source branches:

1. File-first:
   - Read the provided PDF, PPTX, screenshots, slide images, markdown, text, or URLs.
   - Treat supplied material as the strongest source of truth.
   - Extract reliable facts, exact copy, screenshot needs, uncertain claims, and weak design that should be improved.
   - If the supplied file is already a reasonably complete presentation, create the SSOT deck YAML and go directly to four cover candidates. Skip the HTML outline preview unless the deck is structurally unclear or the user asks to review the outline first.

2. Topic-first:
   - If the user only gives a topic, research before making claims.
   - Use live search for public/current facts, product context, competitors, market context, laws, pricing, or external claims when needed.
   - Save source notes to `work/reports/research_notes.md`.
   - Do not invent facts to make the deck stronger.
   - Before cover candidates, create a Canva-level visual blueprint for every slide. Add `visual_richness` and per-slide `richness_plan` fields to the SSOT so text-only input still produces rich, layered slide images.

3. Mixed:
   - Use supplied files as source of truth.
   - Use search only to fill clearly needed gaps.

Harness gates:

1. Create or update `deck/*.deck.yaml` as the SSOT.
2. Before the first outline preview, create a screenshot capture plan in the SSOT for every slide that might need real product/page/map/dashboard/document evidence.
3. For rough files, topic-first requests, mixed briefs, or unclear decks, create `preview/outline.html` from the SSOT and open it in the Codex in-app browser when available. The preview must include the screenshot capture plan.
4. Before cover candidates, run the design calibration gate. Add `design_calibration` to the SSOT so the four cover candidates test the right axes for this app/page/product/audience.
5. For topic-first/text-first requests, run the visual richness gate before cover candidates. Each slide needs a hero visual, supporting visual modules, layers, text-safe density, and enough product/story context to compete with a Canva skeleton without becoming cluttered.
6. For already reasonably complete presentation files, skip the outline preview by default and proceed directly to cover candidates, but still extract design calibration and screenshot capture requirements from the supplied material.
7. Generate four cover candidate PNG images before full production. Prompt files alone do not count:
   - `01_editorial_rich`
   - `02_product_experience`
   - `03_business_story`
   - `04_bold_campaign`
8. Show the four cover images and ask which direction should become the design anchor. Ask what to keep, what to avoid, and whether to combine directions.
9. After the user chooses, update the design kernel, write `design_genome` into the SSOT, and generate final slide 01.
10. Use slide 01 as the style anchor for all remaining slides.

Runtime capability gate:

- Before final image production, confirm slide-image-worker subagents can be spawned.
- Confirm a slide-image-worker can access Codex built-in gpt-image-2.0 image generation from inside the worker context.
- If not, stop before final image production and return safe deliverables only: SSOT, outline preview, cover/slide prompt queue, and blocker report.

Parent-agent responsibilities:

1. Inspect source material or research notes.
2. Extract accurate facts and separate them from weak design.
3. Separate real business claims from illustrative UI sample data.
4. Create/update the SSOT deck YAML.
5. Add `design_calibration` to the SSOT before cover candidates.
6. For topic-first/text-first decks, enrich the SSOT with Canva-level `visual_richness`, `text_safety`, and slide-level `richness_plan` before cover candidates.
7. Create screenshot requirements and capture plans before the first outline preview.
8. Build the HTML outline preview with its Screenshot Capture Plan section and revise before image generation unless the completed-presentation fast path applies.
9. For completed presentations, generate four cover candidates immediately after SSOT extraction and get user selection.
10. Run a screenshot-captain stage before production where exact app UI is needed.
11. Generate final slide 01 as the style anchor.
12. Spawn slide-image-worker subagents for all cover candidates, the final style anchor, and all slide images.
13. Use one image per worker by default, up to 6 concurrent workers.
14. Recycle finished workers until every slide image is complete.
15. Run PM/QA review for every slide and for deck-wide consistency, then rerun failed slides through revision-worker subagents.
16. Build preview, contact sheet, text manifest, and image-only PPTX.

Subagent policy:

- Use at most 6 concurrently open subagent threads.
- Use `max_depth = 1`; subagents must not spawn subagents.
- Each slide-image worker receives one bounded image assignment by default, invokes gpt-image-2.0 itself, and reports output paths.
- Parent agent collects outputs and decides whether each slide passes.
- If subagents/workers are unavailable, stop before image production and report the required delegated image-generation path is blocked. Do not generate images in the parent thread.

App screenshot policy:

If an app/product screen appears in a slide:

1. Decide screenshot scope first: full-screen exact lock, primary-element lock, reference-only, or mock-only.
2. Capture the required screenshot target before image generation.
3. Save it under `references/app_screenshots/`.
4. Feed the screenshot asset(s) into gpt-image-2.0 as image input/reference for the assigned slide worker.
5. For full exact UI, use `screenshot_lock_composite`.
6. For most feature slides, use `partial_screenshot_lock_composite`: lock the main product evidence element and let surrounding explanatory UI be labeled mock UI.
7. Do not paste screenshots into generated slides after the fact; the screenshot must be part of the gpt-image-2.0 generation request.
8. If screenshot capture is blocked, mark the locked element blocked or redesign the slide as mock-only without implying exact/current UI.

Design requirements:

- Premium, domain-appropriate Japanese presentation deck. Match the user's app, page, product, audience, brand, and goal rather than assuming SaaS, green branding, or storefront/review/map motifs.
- Image-only 16:9 slide PNGs.
- Consistent visual system across every slide.
- Topic-first/text-first decks must be visually rich by default, with Canva-level foreground/midground/background depth, hero objects, supporting cards, icons, and contextual product/story elements.
- Parent PM must verify that all completed slide images look like one coherent deck, not a collection of unrelated image generations.
- Large readable Japanese typography.
- Elegant spacing, hierarchy, and page architecture.
- No real third-party logos unless supplied and explicitly allowed.
- No cheap flyer feeling.
- No unsupported real metrics, prices, logos, screenshots, testimonials, adoption numbers, rankings, guarantees, compliance/security claims, integrations, or capabilities.
- Clearly labeled sample/demo values inside illustrative UI mockups are allowed when they improve comprehension. They must remain inside UI/mock frames and must not appear as headline/body/pricing/testimonial/badge/CTA claims.

Execution commands:

```bash
SKILL_DIR="$HOME/.codex/skills/codex-deck-creator"
PYTHON_BIN="${PYTHON_BIN:-$(command -v python3 || command -v python)}"

"$PYTHON_BIN" "$SKILL_DIR/scripts/validate_deck_spec.py" \
  --spec deck/<project>.deck.yaml \
  --workspace . \
  --stage cover \
  --allow-missing-assets

"$PYTHON_BIN" "$SKILL_DIR/scripts/make_outline_preview.py" \
  --spec deck/<project>.deck.yaml \
  --out preview/outline.html

"$PYTHON_BIN" "$SKILL_DIR/scripts/build_cover_variant_prompts.py" \
  --spec deck/<project>.deck.yaml \
  --out generated/cover_candidate_prompts

# Immediately after prompt generation, spawn four slide-image-worker subagents
# to generate these PNGs. Do not stop at prompt generation:
# generated/cover_candidates/01_editorial_rich.png
# generated/cover_candidates/02_product_experience.png
# generated/cover_candidates/03_business_story.png
# generated/cover_candidates/04_bold_campaign.png

"$PYTHON_BIN" "$SKILL_DIR/scripts/check_cover_candidates.py" \
  --covers generated/cover_candidates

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

# After slide-image workers finish:
"$PYTHON_BIN" "$SKILL_DIR/scripts/check_worker_reports.py" \
  --spec deck/<project>.deck.yaml \
  --reports work/reports
```

Return:

- outline preview path,
- selected cover direction,
- final deck path,
- final slide preview path,
- contact sheet path,
- QA summary,
- blocked screenshots or uncertain facts,
- text manifest path.
