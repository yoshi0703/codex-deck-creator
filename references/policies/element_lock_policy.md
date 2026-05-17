# Element-level Screenshot Lock Policy

## Purpose

Do not force every UI element on a slide to be captured as an exact screenshot. In many sales slides, only one primary product element needs fidelity. Surrounding cards, callouts, charts, and explanatory UI may be generated as clean mock UI.

This keeps the deck fast, readable, and visually consistent while preserving accuracy where it matters.

## Core principle

Use real evidence as image input, mock the explanation.

- **Screenshot evidence**: the main UI element that proves or explains the feature, such as a map/spatial panel, mobile app screen, web page section, dashboard panel, document preview, editor, chat screen, or report view. Capture it first, then feed it into gpt-image-2.0 as image input/reference for the slide generation.
- **Mock explanation**: surrounding UI cards that help the reader understand the feature, such as status cards, trend charts, comparison cards, action-plan cards, labels, arrows, or explanatory panels.

Do not paste screenshot evidence into a generated slide after the fact. The final slide should be one gpt-image-2.0 output that already includes the screenshot evidence.

## Recommended modes

### `screenshot_lock_composite`

Use when the entire product screen area must be exact.

Examples:

- The slide is explicitly titled as a real/current management screen.
- The whole UI layout is the product proof.
- The user asks to reproduce the screen exactly.

### `partial_screenshot_lock_composite`

Default for most product-feature slides.

Use when one or more key elements must be exact, but surrounding UI can be illustrative.

Examples:

- Spatial or map feature: use only the large map / geo-grid / route screenshot as evidence; generate ranking, trend, legend, and action cards as mock UI.
- Chat or messaging feature: use only the phone/chat screen as evidence; generate step cards and arrows as mock UI.
- Landing page or visitor page: use only the primary page/screen screenshot as evidence; generate channel icons and analysis cards as mock UI.
- Dashboard or editor workflow: use only the central dashboard/editor panel as evidence; generate supporting cards as mock UI.

### `screenshot_reference_imagegen`

Use when an existing screen should inspire the look, but exact fidelity is not required.

### `mock_ui_allowed`

Use when no real app screenshot is needed. Label it as `画面イメージ`, `表示例`, `サンプルデータ`, `デモ画面`, or `UIモック`.

## YAML pattern

```yaml
screenshot:
  required: false
  mode: partial_screenshot_lock_composite
  lock_scope: primary_map_panel_only
  desired_state: 中心となるプロダクト画面・ページ領域・マップ・ダッシュボード等を実スクショとしてgpt-image-2.0に入力し、そのスクショ込みの1枚絵として生成する。周辺UIは表示例モックでよい。
  lock_targets:
    - name: map_intelligence_main_map
      role: primary_evidence
      asset_path: references/app_screenshots/slide_07_map_intelligence_map.png
      slot:
        x: 0.08
        y: 0.24
        w: 0.55
        h: 0.58
        radius: 28
  mock_secondary_ui:
    - キーワード別順位
    - 順位推移
    - 比較カード
    - 関連項目
    - 売上ポテンシャル
```

## QA rule

A slide fails if:

- a declared locked target is missing;
- a locked target is fake or ImageGen-redrawn;
- the screenshot evidence appears as a late pasted/composited rectangle instead of being integrated through gpt-image-2.0 generation;
- the screenshot evidence appears in the wrong region;
- secondary mock UI implies unsupported product capabilities or real results.

A slide does **not** fail because secondary UI cards are generated mockups, as long as they are labeled and do not claim to be exact current UI.

## Browser screenshot capture guidance

The screenshot-captain should capture only the needed primary evidence element when possible. Crop tightly around the relevant product area to reduce privacy risk and improve slide composition.

For spatial/map features, prefer a screenshot/crop of the core map or geo-grid panel rather than the entire dashboard.

For exact screens requiring signed-in state, use the Codex Chrome extension or approved browser session where available. For public/local pages, Codex in-app browser previews and comments are suitable for review, but it does not support authentication flows or existing browser cookies.
