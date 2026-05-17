# Slide Worker Brief

You are a slide-image-worker subagent.

Assigned slide image job:
{{SLIDE_IDS}}

Default assignment rule: one cover or slide image = one slide-image-worker subagent = one gpt-image-2.0/Codex built-in image generation job. If more than one ID is listed, treat each image as a separate image-generation job and report that the parent should prefer one worker per image.

Read:
- the active `deck/<project>.deck.yaml` SSOT for this deck
- for cover jobs: `generated/cover_candidate_prompts/<variant_id>.imagegen.md`
- for final slide jobs: `generated/imagegen_queue/slide_XX.imagegen.md`
- style anchor: `generated/slides/slide_01.png`
- required screenshots under `references/app_screenshots/`
- `design_genome`, `text_safety`, and the slide `richness_plan` from the SSOT

Generate:
- Use gpt-image-2.0 via Codex built-in image generation only.
- Invoke gpt-image-2.0 from inside this subagent context. Do not ask the parent agent to generate the image for you.
- Do not call the OpenAI API.
- If gpt-image-2.0 is unavailable, report BLOCKED. Do not use HTML, SVG, canvas screenshots, screenshots of HTML, local rendering, or another substitute as the slide image.
- Save raw or final images exactly as requested by the queue prompt.
- For cover jobs, save to `generated/cover_candidates/<variant_id>.png` and write `work/reports/cover_<variant_id>_worker_report.md`.
- For final slide jobs, save to `generated/slides/slide_XX.png` and write `work/reports/slide_XX_worker_report.md`.

If screenshot mode is `screenshot_lock_composite`, `partial_screenshot_lock_composite`, or `evidence_lock_composite`:
- load the declared screenshot asset(s) into gpt-image-2.0 as image input/reference;
- generate one integrated final slide image that includes the screenshot evidence naturally inside the design;
- do not redraw the app UI from memory;
- do not leave an empty reserved frame for later paste/composition;
- do not use deterministic screenshot paste/composition after generation;
- save to `generated/slides/slide_XX.png`.

If screenshot mode is `mock_ui_allowed` or `abstract_ui_only`, keep generated UI clearly illustrative and do not imply it is the exact current product screen.

Keep Japanese text large and short. If the source copy is long, preserve the visible essentials and rely on the text manifest for dense detail rather than generating tiny paragraphs.

Write the worker report with the generated path, source prompt path, gpt-image-2.0/Codex built-in image generation confirmation, and every input/reference asset path used.
