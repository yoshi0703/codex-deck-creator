# Architecture — Parent-led Parallel Image-only Deck Production

## Why this architecture exists

Image-only decks are visually powerful but hard to control because each slide is generated as a bitmap. The system therefore separates production into controllable stages:

1. SSOT content extraction,
2. screenshot capture,
3. design kernel and style anchor,
4. parallel slide generation,
5. screenshot-informed image generation,
6. QA and reruns,
7. preview and PPTX export.

## Agent hierarchy

```text
Parent Orchestrator
├── deck_prompt_planner
├── screenshot_captain        # serialized for browser/app control
├── slide_image_worker × up to 6 active workers
├── deck_quality_reviewer
└── revision_worker × as needed
```

The parent is the統括リーダー and quality-assurance PM. It is the only role allowed to make global decisions about deck structure, design direction, content changes, deck-wide consistency, reruns, and final acceptance.

The parent must not generate cover candidates, style anchors, revised slide images, or final slide images directly. Image generation is delegated to slide-image-worker or revision-worker subagents and must use gpt-image-2.0 via Codex built-in image generation. One slide image equals one slide-image-worker subagent and one gpt-image-2.0 job by default; the worker must invoke image generation from inside the subagent context. If that path is unavailable, stop before image production rather than using HTML/SVG/canvas/local-render substitutes.

## Parallelization strategy

Default concurrency: 6 subagent threads.

For 12 slides:

1. Parent creates SSOT and screenshot requirements.
2. Screenshot-captain captures all required product screenshots.
3. Parent assigns slide 01 to one slide-image worker as the style anchor.
4. Parent assigns slides 02-07 to six workers.
5. As soon as a worker finishes, parent assigns the next available slide, e.g. 08, 09, 10, 11, 12.
6. Parent collects reports and checks output existence.
7. QA reviewer scores the deck and checks deck-wide design consistency.
8. Revision workers regenerate failed slides.

## Why screenshot capture is not parallelized by default

Browser and desktop app control is stateful. Multiple agents operating the same signed-in app/browser can fight over focus, tabs, route state, authentication, and cursor position. The safe default is one screenshot-captain, one browser/app session, serial screenshots.

If the source is a public site and Playwright can open isolated browser contexts, the screenshot-captain may capture multiple pages programmatically. For signed-in product screens, keep it serial.

## Exact product UI policy

If the whole product UI must be exact, do not rely on ImageGen to recreate it. Use `screenshot_lock_composite`. If only the main feature element must be exact, use `partial_screenshot_lock_composite` and generate secondary UI as labeled mock UI.

For slides with primary product/page/document/app evidence, default to partial lock: capture the real evidence region first, then feed that screenshot into gpt-image-2.0 so the final slide is generated with the evidence already integrated. Surrounding explanatory cards, charts, legends, annotations, workflow steps, and controls may be labeled illustrative UI.

Workflow:

1. screenshot-captain captures real UI screenshot;
2. slide-image-worker subagent attaches the screenshot asset(s) as image input/reference to gpt-image-2.0;
3. gpt-image-2.0 generates one premium final slide image that includes the screenshot evidence naturally inside the design;
4. final image remains one full-slide PNG.

Do not paste screenshots into generated slides after the fact. Late deterministic composition is a legacy fallback only when the user explicitly asks for it.

## Output states

```text
generated/slides/         final gpt-image-2.0 outputs, including screenshot-informed slides
generated/slides_raw/     legacy only; do not use unless explicitly requested
generated/slides_final/   legacy only; do not use unless explicitly requested
```
