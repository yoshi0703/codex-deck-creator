# Claim vs Mock UI Data Policy

## Purpose

The system must prevent factual hallucination without removing useful UI sample data. A generated slide should be rejected for inventing real business facts, not for showing clearly illustrative values inside a mock dashboard or app screen.

## Core distinction

### Real claims

Real claims are statements the reader may interpret as true about the company, product, customers, pricing, results, market position, certifications, launch status, or roadmap.

These must exist in the SSOT or approved source material before appearing anywhere in a slide.

Examples that must be rejected unless sourced:

- `1万ユーザー突破`
- `成果が3倍に増加`
- `売上30%UP`
- `地域No.1`
- `導入企業一覧`
- `SOC 2取得`, `ISO27001取得`
- unsupported integrations, features, or support claims
- testimonials or case studies from real or named customers
- pricing or contract terms not in the SSOT

### Illustrative mock UI data

Illustrative mock data exists only to make an interface understandable. It is not a factual claim when it stays inside a UI mock, dashboard card, chart, table, wireframe, app preview, or screenshot-like frame.

Allowed examples:

- `12,345` inside a dashboard card
- `4.7` inside a sample rating widget
- `98件` inside a mock review list
- `87%` inside a demo sentiment card
- dummy chart values
- sample rows such as `サンプル項目A`, `レビュー例`, `デモデータ`
- sample dates/times inside UI tables

## Required labeling

Whenever possible, label illustrative UI with one of:

- `画面イメージ`
- `表示例`
- `サンプルデータ`
- `デモ画面`
- `UIモック`

If the slide is visually crowded, the label may appear as a small caption on the UI frame title.

## Placement rules

Sample data is allowed in:

- dashboard cards
- mock app screens
- chart cards
- tables
- review list examples
- wireframes
- abstract map panels

Sample data is not allowed in:

- main headline
- body claim
- pricing card
- testimonial quote
- customer case study
- achievement badge
- CTA
- legal/compliance/security claim
- comparison table presented as actual market proof

## Similar edge cases

### Charts and graphs

Allowed when labeled as sample/demo UI. Reject only if the chart is framed as actual product performance, customer outcome, or market result.

### Reviews and testimonials

Mock review rows are allowed when labeled `レビュー例` or `サンプル`. Do not create named customer testimonials, star ratings, or quotes that look like real endorsements.

### Customer names and avatars

Use generic labels such as `サンプル項目A`, `デモデータ`, or `ユーザー例`. Do not invent real company names, real people, real places, or real logos.

### Product capabilities

A UI mock may show existing SSOT-approved features. It must not show unsupported new features, integrations, automations, compliance badges, payment functions, or analytics modules unless approved.

### Exact product screenshots

If the slide claims to show the real app or current product UI, use `screenshot_lock_composite` for full-screen fidelity or `partial_screenshot_lock_composite` for the primary evidence element. Feed the captured screenshot asset(s) into gpt-image-2.0 as image input/reference. Do not ask ImageGen to redraw declared locked targets from memory, and do not paste screenshots into generated slides after the fact.

If the slide only needs an illustrative app feel, use `mock_ui_allowed` or `abstract_ui_only` and label it as a sample.

### Maps, rankings, and competitive views

Abstract map pins and heatmaps are allowed. Do not claim actual rankings, competitor weaknesses, or market share unless sourced.

### Beta products

If the product is beta or under development, do not imply production-scale adoption, proven ROI, certifications, or full feature maturity unless the SSOT says so. It is acceptable to show sample UI data to demonstrate intended usability.

## QA decision rule

Do not rerun a slide solely because it contains mock values like `12,345`, `4.7`, `87%`, or dummy chart lines.

Rerun only when:

1. a sample value appears outside a UI/mock context;
2. a sample value is framed as a real achievement or guarantee;
3. a mock screen displays unsupported product capabilities;
4. a fake screenshot is presented as the real current app;
5. personal/customer/third-party details are invented.
