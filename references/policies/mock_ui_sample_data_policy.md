# Mock UI Sample Data Policy

This deck system distinguishes **business facts** from **illustrative UI sample data**.

## Business facts

Business facts are claims that the reader may reasonably interpret as true about the company, product, customers, results, price, or capabilities. Examples:

- `1万ユーザー突破`
- `成果が3倍に増加`
- `月額9,980円`
- `契約期間縛り無し`
- `AIアシスタント搭載`
- customer testimonials
- real app screenshots
- contact details

These must come from the SSOT/source material. Do not invent them.

## Illustrative UI sample data

Illustrative UI sample data is allowed when it appears inside mock dashboards, wireframes, chart cards, tables, review cards, or app-screen examples. Examples:

- `12,345` inside an impressions card
- `4.7` inside a sample rating card
- `98件` inside a mock review count
- `87%` inside a sample sentiment card
- chart lines and bars with placeholder values
- sample customer/review rows

These values help readers understand the app experience. They are acceptable if they are not presented as real-world results.

## Required labeling

When possible, add one of these small labels near mock UI:

- `画面イメージ`
- `表示例`
- `サンプルデータ`
- `デモデータ`
- `UIモック`

## Placement rules

Allowed placements:

- inside dashboard cards
- inside charts
- inside mock app screens
- inside sample review cards
- inside UI tables

Forbidden placements unless sourced:

- slide headline
- hero claim
- pricing card
- customer proof / case study
- testimonial
- CTA
- body copy that reads as a real business claim

## QA rule

Do not rerun a slide merely because it contains sample UI numbers. Rerun only if a value appears to be an unsupported fact, a real result, or a misleading product claim.
