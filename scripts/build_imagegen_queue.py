#!/usr/bin/env python3
import argparse, pathlib, yaml

LOCK_MODES = {
    'screenshot_lock_composite',
    'partial_screenshot_lock_composite',
    'evidence_lock_composite',
}

KNOWN_MODES = LOCK_MODES | {
    'none',
    'screenshot_reference_imagegen',
    'mock_ui_allowed',
    'abstract_ui_only',
}


def targets_from_screenshot_block(ss):
    targets = ss.get('lock_targets') or ss.get('locked_regions') or []
    if targets:
        return targets
    if ss.get('asset_path') and ss.get('slot'):
        return [{
            'name': 'primary_screen',
            'role': 'primary_evidence',
            'asset_path': ss.get('asset_path'),
            'slot': ss.get('slot'),
            'fit': ss.get('fit', 'cover'),
        }]
    return []


def format_targets(targets):
    lines = []
    for t in targets:
        slot = t.get('slot', {}) or {}
        lines.append(
            f"- {t.get('name','unnamed')} ({t.get('role','locked_element')}): "
            f"asset={t.get('asset_path','')}; "
            f"slot x={slot.get('x')}, y={slot.get('y')}, w={slot.get('w')}, h={slot.get('h')}, radius={slot.get('radius')}; "
            f"fit={t.get('fit','cover')}"
        )
    return '\n'.join(lines) if lines else '- none'


def format_list(values):
    if not values:
        return '- none specified'
    if isinstance(values, str):
        return f'- {values}'
    return '\n'.join(f'- {v}' for v in values) if values else '- none specified'


def format_dict_section(title, values):
    if not values:
        return f"{title}:\n- none specified"
    lines = [f"{title}:"]
    for key, value in values.items():
        if isinstance(value, list):
            rendered = '; '.join(str(v) for v in value)
        else:
            rendered = str(value)
        lines.append(f"- {key}: {rendered}")
    return '\n'.join(lines)


def format_design_genome(spec):
    genome = spec.get('design_genome', {}) or {}
    if not genome:
        return """
DESIGN GENOME:
No post-cover design_genome is present yet. Use the selected cover/style anchor and prompt kernel as the design lock, and keep this slide consistent with slide 01.
"""
    return f"""
DESIGN GENOME:
{format_dict_section('Design DNA to preserve', genome)}
"""


def selected_design_genome(spec):
    genome = spec.get('design_genome', {}) or {}
    source = str(genome.get('source_cover', '')).lower()
    return bool(genome) and source not in {
        '',
        'selected after cover candidate gate',
        'selected-after-cover-candidate-gate',
        'tbd',
        'none',
    }


def format_text_safety(spec, slide):
    safety = spec.get('text_safety', {}) or {}
    return f"""
TEXT SAFETY:
- Render only the exact Japanese text listed for this slide.
- Prioritize large, legible Japanese typography over adding extra text-like marks.
- Headline maximum: {safety.get('headline_max', 1)}.
- Subhead maximum: {safety.get('subhead_max', 1)}.
- Short UI labels maximum: {safety.get('label_max', 5)}.
- If the slide concept needs more explanatory text, show it in the text manifest or speaker notes, not as tiny generated paragraphs.
- Avoid pseudo-Japanese, random English filler, repeated glyphs, and unreadable microcopy.
"""


def format_richness_plan(spec, slide):
    global_richness = spec.get('visual_richness', {}) or {}
    plan = slide.get('richness_plan', {}) or {}
    if not global_richness and not plan:
        return """
VISUAL RICHNESS:
No explicit richness plan was provided. Avoid sparse text-only composition. Add a strong hero visual, layered depth, and multiple supporting explanatory elements as long as they do not invent unsupported claims.
"""

    return f"""
VISUAL RICHNESS / CANVA PARITY REQUIREMENTS:
- Target: {global_richness.get('target', 'canva-polished')}
- Density: {plan.get('richness_level', global_richness.get('density', 'rich'))}
- Minimum supporting visuals: {plan.get('min_supporting_visuals', global_richness.get('min_supporting_visuals_per_slide', 4))}
- Maximum supporting visuals: {plan.get('max_supporting_visuals', global_richness.get('max_supporting_visuals_per_slide', 10))}
- Primary focus: {plan.get('primary_focus', plan.get('hero_visual', 'the hero visual or primary evidence region'))}
- Hero visual: {plan.get('hero_visual', 'dominant product/story object')}
- Text-safe density: {plan.get('text_safe_density', global_richness.get('text_safe_density', 'large headline, short labels, no paragraph-heavy generated text'))}

Must not compete with:
{format_list(plan.get('must_not_compete_with'))}

Supporting visuals to include:
{format_list(plan.get('supporting_visuals'))}

Layering and depth:
{format_list(plan.get('layers'))}

Connectors / motion paths:
{format_list(plan.get('motion_paths_or_connectors'))}

Texture and depth cues:
{format_list(plan.get('texture_and_depth'))}

Do not output a sparse text slide. The result should feel as rich as a polished Canva draft: foreground/midground/background, overlapping cards, product/story objects, icons, and contextual UI or scene elements where appropriate.
"""


def slide_prompt(spec, slide):
    sid = str(slide['id']).zfill(2)
    deck = spec['deck']
    brand = spec['brand']
    prompt_kernel = spec.get('prompt_kernel', '')
    text = '\n'.join(f'- {t}' for t in slide.get('exact_text', []))
    ss = slide.get('screenshot', {}) or {}
    mode = ss.get('mode', 'none')
    if mode not in KNOWN_MODES:
        raise ValueError(f"slide {sid}: unknown screenshot.mode `{mode}`")
    mock_policy = spec.get('mock_ui_policy', {}) or {}
    targets = targets_from_screenshot_block(ss)
    richness_note = format_richness_plan(spec, slide)
    genome_note = format_design_genome(spec)
    text_safety_note = format_text_safety(spec, slide)

    if mode == 'screenshot_lock_composite':
        screenshot_note = f"""
SCREENSHOT MODE: screenshot_lock_composite.
The entire declared product screen area must be accurate.
Use the real app screenshot asset(s) below as image input/reference for gpt-image-2.0.
Generate the final slide as one integrated image that includes the screenshot content naturally inside the design.
Do NOT leave an empty frame for later paste/composition.
Do NOT use deterministic paste/composition after generation.
Do NOT hallucinate or redraw the product screen from memory; preserve the supplied screenshot as the visual source of truth inside the generated slide.
If surrounding visual explanation is needed, it may be generated around the screenshot.

Screenshot input targets:
{format_targets(targets)}

Output path: generated/slides/slide_{sid}.png
"""
    elif mode in {'partial_screenshot_lock_composite', 'evidence_lock_composite'}:
        mock_secondary = slide.get('screenshot', {}).get('mock_secondary_ui', []) or []
        mock_secondary_text = '\n'.join(f'- {x}' for x in mock_secondary) if mock_secondary else '- secondary explanatory cards, controls, charts, labels, and diagrams as needed'
        screenshot_note = f"""
SCREENSHOT MODE: {mode}.
Use the primary evidence screenshot asset(s) below as image input/reference for gpt-image-2.0.
Generate the final slide as one integrated image that includes the screenshot evidence naturally inside the design.
Do NOT leave an empty region for later paste/composition.
Do NOT use deterministic paste/composition after generation.
Do NOT try to recreate or redraw the primary evidence from memory; preserve the supplied screenshot as the visual source of truth inside the generated slide.
Generate the rest of the slide as a premium, coherent, labeled mock/explanatory UI around that screenshot evidence.
This means secondary UI panels may be illustrative mockups when clearly labeled as 表示例 / サンプルデータ / 画面イメージ.
For app, webpage, dashboard, document, editor, report, map/spatial, chat, table, or list evidence, embed the real captured evidence into the generated slide via gpt-image-2.0 input/reference. Surrounding cards, charts, legends, annotations, workflow steps, and controls may be generated illustrative UI.

Primary screenshot input targets:
{format_targets(targets)}

Allowed mock secondary UI elements:
{mock_secondary_text}

Output path: generated/slides/slide_{sid}.png
"""
    elif mode == 'screenshot_reference_imagegen':
        screenshot_note = f"""
SCREENSHOT MODE: screenshot_reference_imagegen.
Use the attached screenshot as a visual reference only. Exact UI fidelity is not guaranteed.
Reference screenshot path: {ss.get('asset_path','')}
Output path: generated/slides/slide_{sid}.png
"""
    elif mode == 'mock_ui_allowed':
        screenshot_note = f"""
SCREENSHOT MODE: mock_ui_allowed.
No exact app screenshot is required. Generate illustrative product/page/UI elements only when they are clearly labeled as 画面イメージ / 表示例 / サンプルデータ / UIモック.
Do not imply the mock UI is the current real product screen.
Output path: generated/slides/slide_{sid}.png
"""
    elif mode == 'abstract_ui_only':
        screenshot_note = f"""
SCREENSHOT MODE: abstract_ui_only.
No exact app screenshot is required. Use abstract cards, diagrams, blurred/generic UI, documents, charts, or conceptual objects.
Do not imply exact current product fidelity.
Output path: generated/slides/slide_{sid}.png
"""
    else:
        screenshot_note = f"""
SCREENSHOT MODE: {mode}.
No exact app screenshot is required.
Output path: generated/slides/slide_{sid}.png
"""

    style_anchor_note = ''
    if sid != str(spec['render']['style_anchor']['slide_id']).zfill(2):
        style_anchor_note = """
STYLE ANCHOR:
Use slide 01 as the design reference. Match its color palette, whitespace, card system, typography feeling, icon language, and level of polish. Do not copy its content.
"""
    else:
        style_anchor_note = """
STYLE ANCHOR:
This is slide 01. Generate it as the anchor for the entire deck. It must define the premium visual system for this specific brand, product, audience, and deck purpose. Follow the SSOT `prompt_kernel`, brand notes, and design lock rather than assuming any fixed color, industry, or SaaS style.
"""

    mock_note = ''
    if mock_policy.get('allowed'):
        mock_note = '''
CLAIM TRUTH VS MOCK UI SAMPLE DATA POLICY:
The deck forbids invented real business facts, but illustrative mock UI data is allowed.
Allowed inside UI/dashboard/chart/table/map/review-example frames: sample/demo values such as 12,345, 4.7, 87%, 98件, dummy chart lines, sample dates, generic sample users, and placeholder rows. These values help readers understand app usability.
Label illustrative UI as 画面イメージ, 表示例, サンプルデータ, デモデータ, or UIモック when possible.
Do NOT move sample values into headline, body claim, pricing, testimonial, case study, achievement badge, guarantee, CTA, compliance/security claim, or ranking positions.
Do NOT use mock UI to imply unsupported features, integrations, automations, certifications, or real product performance.
Use generic labels such as サンプル項目A, デモデータ, 表示例, ユーザー例, or レビュー例 when contextually appropriate; do not invent real customers, real people, real places, or third-party logos.
'''

    return f"""# gpt-image-2.0 prompt — slide {sid}: {slide.get('title','')}

This prompt is for a slide-image-worker subagent.
Default assignment rule: one slide image = one slide-image-worker subagent = one gpt-image-2.0/Codex built-in image generation job.
Use gpt-image-2.0 via Codex built-in image generation.
Invoke gpt-image-2.0 from inside the assigned subagent context. Do not ask the parent agent to generate this image.
Do not call the OpenAI API.
Do not require `OPENAI_API_KEY`.
Do not use HTML, SVG, canvas screenshots, screenshots of HTML, local rendering, or any non-gpt-image-2.0 substitute as the final slide image.
If gpt-image-2.0 is unavailable to the assigned subagent, report BLOCKED instead of creating a fallback image.

{prompt_kernel}

DECK:
- Title: {deck.get('title')}
- Service: {brand.get('name')}
- Design Lock ID: {deck.get('design_lock_id')}

SLIDE PURPOSE:
{slide.get('role','')}

LAYOUT:
{slide.get('layout','')}

EXACT JAPANESE TEXT TO RENDER:
{text}

VISUAL BRIEF:
{slide.get('visual_brief','')}

{genome_note}

{text_safety_note}

{richness_note}

{style_anchor_note}

{screenshot_note}

{mock_note}

NEGATIVE PROMPT:
No unsupported business facts. No fake pricing. No invented adoption numbers. No invented customer counts. No invented testimonials. No invented rankings. No fake No.1 badges. No unsupported compliance/security badges. No unsupported integrations or capabilities. No unauthorized real logos. No tiny unreadable text. No cheap flyer design. No cyberpunk glow. No pseudo-Japanese. No random English filler. No hallucinated exact app UI when screenshot lock mode is active. No empty screenshot placeholder intended for later paste. No cut-and-paste compositing. No sparse text-only slide unless explicitly requested. Sample/demo numbers are allowed inside clearly illustrative UI mockups, dashboards, charts, tables, maps, and review examples.

SAVE INSTRUCTION:
After generation, save the image to the output path specified above.
In the worker report, confirm that the image was generated through gpt-image-2.0/Codex built-in image generation.
"""


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--spec', required=True)
    p.add_argument('--out', required=True)
    args = p.parse_args()
    spec = yaml.safe_load(open(args.spec, encoding='utf-8'))
    if not selected_design_genome(spec):
        raise SystemExit('Final imagegen queue requires selected `design_genome.source_cover` after the cover candidate gate.')
    outdir = pathlib.Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    for slide in spec.get('slides', []):
        sid = str(slide['id']).zfill(2)
        path = outdir / f'slide_{sid}.imagegen.md'
        path.write_text(slide_prompt(spec, slide), encoding='utf-8')
    print(f'Wrote {len(spec.get("slides", []))} imagegen prompts to {outdir}')

if __name__ == '__main__':
    main()
