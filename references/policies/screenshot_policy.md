# Screenshot Policy for App Screens in Image-only Decks

## Core principle

A real product screen should be treated as evidence, not as decoration. If the deck claims to show the app, the screen should be captured from the actual app or a controlled demo/staging environment.

If a slide includes or implies a real app screen, dashboard, admin UI, product UI, map, geo-grid, chat transcript, review list, or current service screen, classify screenshot needs before image generation. Do not allow ImageGen to invent the primary product evidence.

Do not paste screenshots into generated slides after the fact. Screenshot assets must be provided to gpt-image-2.0 as image input/reference so the final slide is produced as one integrated generated image that includes the screenshot evidence.

## Outline-preview planning

Screenshot planning starts before the first `preview/outline.html`, not after cover generation.

For any slide that may need real evidence, add a `screenshot.capture` plan to the SSOT so the outline preview can show:

```yaml
screenshot:
  mode: partial_screenshot_lock_composite
  lock_scope: primary map panel
  capture:
    url: "http://localhost:3000/map"
    state: "demo account, target store selected, map panel visible"
    viewport: { width: 1440, height: 900 }
    timing: "before cover candidates"
    status: "planned"
    instructions: "capture/crop only the primary map panel"
  lock_targets:
    - name: map_panel
      role: primary_evidence
      asset_path: references/app_screenshots/slide_04_map_panel.png
      slot: { x: 0.50, y: 0.22, w: 0.40, h: 0.52, radius: 24 }
```

Allowed capture statuses:

- `planned`: exact target and future asset path are defined.
- `captured`: the asset already exists.
- `needs_access`: URL, login, user session, or source file is missing.
- `blocked`: the target cannot be captured yet.
- `mock_only`: the slide will not claim exact/current product fidelity.

The outline preview should make this plan visible to the user so they can approve the screenshot scope or provide access before image generation.

## Recommended modes

Canonical `screenshot.mode` values are:

- `none`
- `screenshot_reference_imagegen`
- `screenshot_lock_composite`
- `partial_screenshot_lock_composite`
- `evidence_lock_composite`
- `mock_ui_allowed`
- `abstract_ui_only`

Any other mode is invalid and should fail preflight validation.

### 1. screenshot_lock_composite — screenshot-informed image generation

Use when the screen must be accurate.

- Capture real screenshot.
- Attach the screenshot asset(s) to the slide-image-worker as gpt-image-2.0 image input/reference.
- Generate one final full-slide PNG that includes the screenshot naturally inside the design.
- Do not create an empty product frame for later paste.
- Do not compose the screenshot into the image after generation.

Use this when the whole app screen is the evidence, such as an exact admin dashboard, settings page, app workflow screen, or user-visible current UI state.

### 2. screenshot_reference_imagegen — use for stylized concepts

Use when exact UI is not required.

- Attach screenshot as a reference for the slide-image-worker.
- Ask the worker to use gpt-image-2.0 via Codex built-in image generation to create a stylized product mockup inspired by it.
- Clearly treat it as illustrative, not exact.

Do not use this mode for the primary evidence region of a slide that claims to show real/current product UI.

### 3. abstract_ui_only — use when no access is available

Use when you cannot access the app.

- Do not fake current app screens when the slide claims to show a real/current product UI.
- Use abstract cards, diagrams, or blurred generic UI.
- Avoid implying it is a real product screenshot.

## Privacy

Before using screenshots:

- remove personal data,
- avoid real customer names,
- use demo accounts where possible,
- crop or mask sensitive areas.

## File naming

```text
references/app_screenshots/slide_04_interview_chat_1440x900.png
references/app_screenshots/slide_05_visitor_page_1440x900.png
references/app_screenshots/slide_06_gbp_dashboard_1440x900.png
```


## Illustrative mock UI exception

If the slide only needs to communicate the shape or usability of the product and does not claim to show the exact current app, generated mock UI is allowed. In that case:

- mark the slide as `abstract_ui_only` or `mock_ui_allowed`;
- use labels such as `画面イメージ`, `表示例`, or `サンプルデータ`;
- sample values like `12,345`, `4.7`, or dummy chart values may be used inside the mock UI;
- do not present those values as real product performance or customer results.




## Element-level lock: exact primary, mock secondary

Do not make full-screen fidelity the default for every slide. Most sales slides should use `partial_screenshot_lock_composite`:

- capture the slide's primary product evidence element;
- provide that screenshot to gpt-image-2.0 as image input/reference;
- generate the surrounding explanation, metric cards, labels, flows, and charts as clean, labeled mock UI around the screenshot evidence;
- keep the final slide image-only as one gpt-image-2.0 output, not a screenshot pasted into a generated frame.

Example: For a spatial, map, route, dashboard, web-page, document, editor, report, or app-screen slide, the central evidence region should be a real screenshot when available. Surrounding KPI cards, trend charts, legends, alerts, notes, and action-plan cards can be generated mock UI because they explain the feature rather than prove the exact current screen.

For the common "real evidence screenshot plus explanatory widgets" composition:

- set `screenshot.mode` to `partial_screenshot_lock_composite`;
- set `lock_scope` to the exact primary evidence region;
- put the real captured asset under `references/app_screenshots/`;
- define the intended evidence placement in `lock_targets`;
- attach the screenshot to the gpt-image-2.0 slide generation request;
- list surrounding cards under `mock_secondary_ui`;
- label generated widgets as `表示例`, `サンプルデータ`, `画面イメージ`, or equivalent when they contain sample numbers.

Reject outputs that look like a late pasted rectangle, leave visible cut edges, omit the screenshot evidence, or materially redraw the primary evidence from memory instead of using the supplied screenshot as the visual source.

Use full `screenshot_lock_composite` only when the entire app screen is the main evidence or the user explicitly requests full-screen reproduction.

## Screenshot vs mock UI decision matrix

Use `screenshot_lock_composite` when:

- the slide says or implies `実際の画面`, `現在の画面`, `管理画面`, or product UI accuracy for the whole screen;
- screen text, UI state, customer data, app settings, or product behavior must be exact;
- the user supplied an app URL or screenshot asset and expects fidelity.

Use `partial_screenshot_lock_composite` when:

- a single primary product element must be exact;
- secondary UI cards are explanatory;
- the slide needs both fidelity and strong visual storytelling.
- the slide's hero evidence is a map, geo-grid, trade area, route area, dashboard panel, chat transcript, review list, or other app-derived region, while nearby KPI cards, charts, controls, or legends may be illustrative.

Use `mock_ui_allowed` or `abstract_ui_only` when:

- the screen is only meant to explain the user experience;
- sample values help comprehension;
- exact current UI is unavailable or unnecessary;
- the frame is clearly labeled `画面イメージ`, `表示例`, or `サンプルデータ`.

Never let mock UI imply unreleased or unsupported capabilities. If the product is beta, mock data may demonstrate intended usage, but must not imply real adoption or proven outcomes.
