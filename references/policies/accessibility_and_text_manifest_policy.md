# Image-only Deck Accessibility and Text Manifest Policy

## Why this exists

The final deck is intentionally image-only, but the project should still preserve a machine-readable text manifest for QA, internal review, speaker notes, accessibility support, and copy correction.

## Rule

For every deck build, export:

```bash
"$PYTHON_BIN" scripts/export_text_manifest.py \
  --spec deck/<project>.deck.yaml \
  --out generated/text_manifest.md
```

The text manifest should include:

- slide title,
- slide purpose,
- exact Japanese text,
- screenshot mode,
- lock scope,
- visual brief.

## How to use it

Use the manifest to verify that:

- image-generated Japanese text matches the SSOT;
- sample/mock UI values remain separate from real claims;
- screenshot lock scopes are correct;
- the final deck can be explained even if text is embedded in images.

## Design implication

Because text is baked into images, slide prompts should keep visible text large and concise. Avoid tiny UI text unless it is clearly decorative or part of a non-essential mock.
