# Design Genome Policy

After the user chooses a cover direction, convert the chosen look into reusable design DNA. This prevents the remaining slides from becoming unrelated image generations.

## SSOT Block

```yaml
design_genome:
  source_cover: "02_product_experience"
  palette_ratio: "70% warm paper, 20% deep ink, 10% green accent"
  type_scale: "large bold Japanese headline, compact labels, no tiny paragraphs"
  card_shape: "8-16px radius, soft shadow, crisp white panels"
  icon_style: "simple line icons in accent color"
  screenshot_treatment: "real evidence appears inside integrated device/browser/card frame"
  photo_style: "bright, natural, non-stock, domain-specific"
  background_system: "soft wash plus subtle dotted connectors"
  composition_rules:
    - "one dominant hero object"
    - "supporting cards orbit but never compete with headline"
  avoid_after_cover_selection:
    - "new accent colors"
    - "unrelated mascot or industry motif"
```

## Rules

- Add `design_genome` after cover selection and before final slide prompt generation.
- Use it with the slide 01 style anchor; the genome describes the system, the anchor shows the visible reference.
- If the user combines two covers, record which traits came from each.
- If a later slide needs a different layout, keep the genome stable and vary composition, not the brand language.
