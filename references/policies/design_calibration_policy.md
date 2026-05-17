# Design Calibration Policy

## Purpose

Public/generic deck creation cannot rely on a fixed visual style. Before cover candidates, the parent agent must define what the deck is trying to align on.

The four cover candidates are the main user-facing alignment tool. They are not four random styles; they should test four useful directions for the current deck.

## SSOT Fields

Add this block before cover prompt generation:

```yaml
design_calibration:
  domain_archetype: "app / website / service / report / document / internal tool / physical product / event / other"
  audience: "buyer, executive, user, investor, internal team, applicant, partner, etc."
  tone: "trustworthy, premium, friendly, technical, playful, editorial, bold, calm, etc."
  visual_density: "rich but readable"
  evidence_strategy: "screenshots, product/page mockups, diagrams, photos, documents, charts, abstract visuals, or mixed"
  must_include:
    - "visual assets or motifs that should appear if available"
  avoid:
    - "styles, motifs, colors, claims, logos, or cliches to avoid"
```

## Four Candidate Axes

Use these as the default cover-candidate axes:

1. `01_editorial_rich`: trust, clarity, refined typography, high signal, still visually rich.
2. `02_product_experience`: concrete product/page/service experience, evidence-led composition, strong UI/object/page focus.
3. `03_business_story`: audience pain, workflow, before/after, human or operational context.
4. `04_bold_campaign`: memorable motif, stronger contrast, campaign-like impact, useful when the deck needs attention.

Adapt the visuals to the domain. For example, a legal document workflow should not inherit app-store SaaS motifs; a restaurant deck should not inherit developer dashboard motifs; an internal strategy deck may need diagrams and evidence artifacts rather than product UI.

## User Alignment

After showing the four cover candidates, ask:

- Which direction is closest?
- What should be kept?
- What should be avoided?
- Should two directions be combined?

If the user does not want to choose, the parent PM may select the strongest direction and document the reason in `work/cover_selection.md`.

## Failure Modes

Rerun or recalibrate if:

- all four covers feel like the same style;
- the candidates assume a wrong industry, color, app type, or audience;
- the covers are visually rich but do not communicate the actual deck purpose;
- the user can only reject all four because the calibration was wrong.
