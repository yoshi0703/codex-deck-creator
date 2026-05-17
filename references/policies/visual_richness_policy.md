# Visual Richness Policy

## Purpose

Text-first decks must not become sparse text slides. When the user provides only a topic, notes, or plain text, the parent agent must create a Canva-level visual blueprint before image generation.

The goal is not to invent unsupported claims. The goal is to invent richer presentation structure: hero objects, illustrative UI, brand devices, background scenes, icons, cards, callouts, and composition depth.

## Core Rule

For topic-first/text-first decks, every slide needs a `richness_plan` in the SSOT before cover candidates or final slide generation.

Minimum `richness_plan` fields:

```yaml
richness_plan:
  richness_level: rich
  primary_focus: "the one visual element the viewer should read first"
  hero_visual: "dominant product/page/app/service scene, device, dashboard, artifact, character, or concept object"
  min_supporting_visuals: 6
  max_supporting_visuals: 10
  supporting_visuals:
    - "floating information card"
    - "CTA or access card"
    - "contextual product/page card"
    - "chart, timeline, or proof card"
    - "icon chip"
    - "photo tile"
  layers:
    - "soft background scene or gradient wash"
    - "large hero object"
    - "midground explanatory cards"
    - "foreground CTA or proof object"
  motion_paths_or_connectors:
    - "connector path showing the user's workflow or story"
  texture_and_depth:
    - "subtle shadows, overlap, perspective, soft depth, decorative but restrained brand shapes"
  must_not_compete_with:
    - "headline"
    - "primary evidence screenshot"
  text_safe_density: "large headline, short labels, no tiny generated paragraphs"
```

## Density Floor

Cover/opening slides:

- one dominant hero object;
- at least 6 supporting visual elements;
- visible product/story context, such as app UI, webpage area, dashboard, document, map, QR/access card, testimonial-style sample card, physical object/photo tile, mascot/brand character, icon chip, or CTA card;
- foreground, midground, and background depth.

Body slides:

- one primary idea or evidence region;
- at least 4 supporting explanatory elements;
- enough visual scaffolding that the slide would still feel designed if the text were partially hidden.

Closing/CTA slides:

- one strong action object;
- at least 4 supporting trust/context elements;
- clear next-step visual hierarchy.

## Allowed Enrichment

Allowed, when clearly illustrative:

- sample UI cards, dashboards, charts, tables, maps, access/QR cards, message/review-style cards, notification bubbles, workflow arrows, icon chips, and product/page mockups;
- brand mascot or simple character if appropriate to the product;
- storefront/photo-like scene when it supports the story and does not claim to be a real customer;
- sample numbers inside UI mockups when labeled `表示例`, `サンプルデータ`, `画面イメージ`, or equivalent.

Not allowed:

- invented customer names, testimonials, rankings, prices, adoption numbers, guarantees, compliance/security badges, real logos, or unsupported features;
- decorative clutter that competes with the headline;
- visual density that hides the primary screenshot/evidence region or makes the user unsure where to look first;
- too many generated cards with tiny Japanese text; rich should mean layered and meaningful, not crowded;
- one-note minimal slides for topic/text-first decks unless the user explicitly chose a minimal direction.

## Richness Upper Bounds

Richness is not an excuse for clutter. Each slide should declare:

- `primary_focus`: the one thing that must dominate;
- `max_supporting_visuals`: the limit for secondary modules;
- `must_not_compete_with`: usually the headline and the primary evidence region;
- `text_safe_density`: how much generated text is safe.

If a slide needs more facts than can fit legibly, keep the slide visually focused and put extra readable text into `generated/text_manifest.md`.

## Canva Parity Check

Before generating cover candidates, ask:

- Would this SSOT give a designer enough visual ingredients to recreate a rich Canva draft?
- Does each slide have a hero object, supporting modules, and layered depth?
- Would the topic-first result be competitive with a deck made from an uploaded Canva skeleton?

If no, enrich the SSOT before image generation.
