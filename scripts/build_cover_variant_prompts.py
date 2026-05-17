#!/usr/bin/env python3
import argparse
import pathlib

import yaml


VARIANTS = [
    (
        "01_editorial_rich",
        "Editorial rich cover: asymmetrical layout and refined presentation typography, but still with layered hero imagery, supporting cards, and contextual visual objects. Do not make it sparse text-only.",
        "Trust, clarity, and refined editorial polish while keeping visual richness.",
    ),
    (
        "02_product_experience",
        "Product-led cover: premium product or service composition, one strong product-like visual area, crisp cards, and a modern domain-appropriate operational feeling.",
        "Concrete product, page, service, or evidence-led experience.",
    ),
    (
        "03_business_story",
        "Business story cover: human business context without stock-photo cliches, confident proposal mood, elegant diagrammatic elements.",
        "Before/after, workflow value, and audience pain-to-outcome story.",
    ),
    (
        "04_bold_campaign",
        "Bold campaign cover: high-contrast title architecture, memorable graphic motif, energetic but still executive-grade.",
        "Memorability, campaign impact, and strong first impression.",
    ),
]

KNOWN_MODES = {
    "none",
    "screenshot_reference_imagegen",
    "screenshot_lock_composite",
    "partial_screenshot_lock_composite",
    "evidence_lock_composite",
    "mock_ui_allowed",
    "abstract_ui_only",
}

LOCK_MODES = {
    "screenshot_lock_composite",
    "partial_screenshot_lock_composite",
    "evidence_lock_composite",
}


def first_slide(spec):
    slides = spec.get("slides", [])
    if not slides:
        raise SystemExit("Spec has no slides.")
    return slides[0]


def list_text(values, fallback):
    if not values:
        return fallback
    if isinstance(values, str):
        return f"- {values}"
    return "\n".join(f"- {x}" for x in values)


def targets_from_screenshot_block(ss):
    targets = ss.get("lock_targets") or ss.get("locked_regions") or []
    if targets:
        return targets
    if ss.get("asset_path"):
        return [
            {
                "name": "primary_screen",
                "role": "primary_evidence",
                "asset_path": ss.get("asset_path"),
                "slot": ss.get("slot"),
                "fit": ss.get("fit", "cover"),
            }
        ]
    return []


def screenshot_text(slide):
    ss = slide.get("screenshot", {}) or {}
    mode = ss.get("mode", "none")
    if mode not in KNOWN_MODES:
        raise ValueError(f"slide {slide.get('id')}: unknown screenshot.mode `{mode}`")
    targets = targets_from_screenshot_block(ss)
    if mode in LOCK_MODES:
        target_lines = "\n".join(
            f"- {t.get('name', 'unnamed')}: asset={t.get('asset_path', '')}; role={t.get('role', 'primary_evidence')}; slot={t.get('slot', '')}"
            for t in targets
        ) or "- missing target; stop and ask for asset"
        return f"""SCREENSHOT / EVIDENCE INPUT:
- Mode: {mode}
- Lock scope: {ss.get("lock_scope", "")}
- Use the declared screenshot asset(s) as gpt-image-2.0 image input/reference for this cover candidate if the cover shows that real evidence region.
- Do not paste screenshots after generation; the cover must be one integrated gpt-image-2.0 output.
Targets:
{target_lines}
"""
    if mode == "screenshot_reference_imagegen":
        return f"""SCREENSHOT / EVIDENCE INPUT:
- Mode: screenshot_reference_imagegen
- Use this screenshot only as visual reference, not as a claim of exact UI fidelity: {ss.get("asset_path", "")}
"""
    if mode in {"mock_ui_allowed", "abstract_ui_only"}:
        return f"""SCREENSHOT / EVIDENCE INPUT:
- Mode: {mode}
- Generate only clearly illustrative UI/diagram elements. Do not imply exact current product fidelity.
"""
    return "SCREENSHOT / EVIDENCE INPUT:\n- Mode: none\n"


def calibration_text(spec):
    c = spec.get("design_calibration", {}) or {}
    if not c:
        return """DESIGN CALIBRATION:
- No explicit calibration was provided. Infer the domain, audience, tone, evidence strategy, and avoid-list from the SSOT. Do not assume a fixed industry, color palette, or SaaS style.
"""
    return f"""DESIGN CALIBRATION:
- Domain archetype: {c.get("domain_archetype", "infer from SSOT")}
- Audience: {c.get("audience", "infer from SSOT")}
- Tone: {c.get("tone", "domain-appropriate premium")}
- Visual density: {c.get("visual_density", "rich but readable")}
- Evidence strategy: {c.get("evidence_strategy", "product/page visuals, diagrams, or other SSOT-appropriate evidence")}

Must include:
{list_text(c.get("must_include"), "- infer the important visual elements from the SSOT")}

Avoid:
{list_text(c.get("avoid"), "- avoid unsupported claims, irrelevant motifs, and off-brand visual cliches")}

Cover-candidate purpose:
Use the four covers to test meaningfully different directions for this specific deck: trust/editorial clarity, product or service experience, human/business story, and bold campaign memorability.
"""


def design_genome_text(spec):
    genome = spec.get("design_genome", {}) or {}
    if not genome:
        return "DESIGN GENOME:\n- Not selected yet. Let this cover candidate propose a coherent design DNA that could scale across the whole deck.\n"
    lines = ["DESIGN GENOME:"]
    for key, value in genome.items():
        if isinstance(value, list):
            value = "; ".join(str(v) for v in value)
        lines.append(f"- {key}: {value}")
    return "\n".join(lines) + "\n"


def text_safety_text(spec):
    safety = spec.get("text_safety", {}) or {}
    return f"""TEXT SAFETY:
- Render only the exact Japanese text listed below.
- Headline maximum: {safety.get("headline_max", 1)}.
- Subhead maximum: {safety.get("subhead_max", 1)}.
- Short UI labels maximum: {safety.get("label_max", 5)}.
- No tiny generated paragraphs, pseudo-Japanese, random English filler, or unreadable microcopy.
"""


def prompt_for(spec, variant_id, direction):
    deck = spec.get("deck", {})
    brand = spec.get("brand", {})
    slide = first_slide(spec)
    text = "\n".join(f"- {line}" for line in slide.get("exact_text", []))
    kernel = spec.get("prompt_kernel", "")
    calibration = calibration_text(spec)
    richness = spec.get("visual_richness", {}) or {}
    plan = slide.get("richness_plan", {}) or {}
    supporting = plan.get("supporting_visuals") or []
    supporting_text = "\n".join(f"- {x}" for x in supporting) if supporting else "- create at least 6 supporting visual elements appropriate to the deck"
    screenshot = screenshot_text(slide)
    genome = design_genome_text(spec)
    text_safety = text_safety_text(spec)
    return f"""# Cover candidate prompt: {variant_id}

Use gpt-image-2.0 via Codex built-in image generation.
Do not call the OpenAI API.
Do not require `OPENAI_API_KEY`.
Do not use HTML, SVG, canvas screenshots, screenshots of HTML, local rendering, or any non-gpt-image-2.0 substitute as the cover image.
If gpt-image-2.0 is unavailable, report BLOCKED instead of creating a fallback image.

Create one 16:9 full-slide PNG cover candidate.

DECK:
- Title: {deck.get("title", "")}
- Service: {brand.get("name", "")}
- Design Lock ID: {deck.get("design_lock_id", "")}

EXACT JAPANESE TEXT:
{text}

BASE DESIGN KERNEL:
{kernel}

{calibration}

{genome}

{screenshot}

{text_safety}

VISUAL RICHNESS / CANVA PARITY:
- Target: {richness.get("target", "canva-polished")}
- Density: {plan.get("richness_level", richness.get("density", "rich"))}
- Hero visual: {plan.get("hero_visual", "dominant product/story object")}
- Minimum supporting visuals: {plan.get("min_supporting_visuals", richness.get("min_supporting_visuals_per_slide", 6))}
- Maximum supporting visuals: {plan.get("max_supporting_visuals", richness.get("max_supporting_visuals_per_slide", 10))}
- Primary focus: {plan.get("primary_focus", plan.get("hero_visual", "the core cover evidence or story object"))}
- Text-safe density: {plan.get("text_safe_density", richness.get("text_safe_density", "large headline, short labels, no paragraph-heavy generated text"))}

Supporting visuals:
{supporting_text}

Make the cover feel as rich as a polished Canva draft, not a sparse text slide. Use foreground/midground/background depth, overlapping cards, product/story objects, icons, contextual UI, connector paths, and a strong visual hook when appropriate.

VARIANT DIRECTION:
{direction}

REQUIREMENTS:
- Make this candidate intentionally different from the other cover directions.
- Use premium Japanese presentation design, not a cheap flyer.
- Do not create a sparse text-only composition.
- Render Japanese text clearly and accurately.
- Do not invent business claims, numbers, testimonials, rankings, pricing, compliance/security claims, integrations, or unsupported capabilities.
- Keep the slide image-only and presentation-ready.

SAVE INSTRUCTION:
Save as generated/cover_candidates/{variant_id}.png.
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    spec = yaml.safe_load(pathlib.Path(args.spec).read_text(encoding="utf-8"))
    outdir = pathlib.Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)

    comparison_lines = [
        "# Cover Candidate Comparison\n",
        "Use this with the four generated cover images. Pick the closest direction, traits to keep, traits to avoid, and whether to combine two directions.\n",
    ]
    for variant_id, direction, purpose in VARIANTS:
        (outdir / f"{variant_id}.imagegen.md").write_text(
            prompt_for(spec, variant_id, direction),
            encoding="utf-8",
        )
        comparison_lines.append(f"## {variant_id}\n\nPurpose: {purpose}\n\nImage: `generated/cover_candidates/{variant_id}.png`\n\n")
    comparison_lines.append("## Parent PM recommendation\n\nAfter viewing the four images, recommend one direction in one sentence, then ask the user what to keep, avoid, or combine.\n")
    (outdir / "cover_candidate_comparison.md").write_text("".join(comparison_lines), encoding="utf-8")
    print(f"Wrote {len(VARIANTS)} cover candidate prompts to {outdir}")


if __name__ == "__main__":
    main()
