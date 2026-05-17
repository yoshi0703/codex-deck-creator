# Text Safety Policy

gpt-image-2.0 is strongest when slide text is short, deliberate, and high-contrast. Do not ask it to render paragraph-heavy slides.

## SSOT Defaults

```yaml
text_safety:
  headline_max: 1
  subhead_max: 1
  label_max: 5
  max_chars_per_line: 38
  max_total_chars: 140
```

## Rules

- Keep exact slide text to one main headline, one optional subhead, and a small number of short labels.
- Put long explanations, citations, dense bullets, and accessibility text in `generated/text_manifest.md`.
- UI mockups may contain short labels such as `表示例`, `サンプルデータ`, `画面イメージ`, or sample row labels, but should not contain tiny Japanese paragraphs.
- If a supplied deck has many bullets, rewrite the slide into a visual structure and keep only the essential visible text.
- Reject outputs with pseudo-Japanese, random English filler, repeated glyphs, or text that cannot be read in a contact sheet.

## QA Cue

At contact-sheet size, the main headline and primary labels should still be understandable. If not, rerun the slide with fewer text elements and stronger hierarchy.
