#!/usr/bin/env python3
import argparse
import pathlib
import sys

import yaml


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

REFERENCE_MODES = LOCK_MODES | {"screenshot_reference_imagegen"}

DEFAULT_TEXT_LIMITS = {
    "headline_max": 1,
    "subhead_max": 1,
    "label_max": 5,
    "max_chars_per_line": 38,
    "max_total_chars": 140,
}


def as_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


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


def resolve_asset(workspace, asset_path):
    path = pathlib.Path(asset_path)
    if path.is_absolute():
        return path
    return workspace / path


def text_len(value):
    return len(str(value).strip())


def selected_design_genome(genome):
    if not genome:
        return False
    source = str(genome.get("source_cover", "")).lower()
    placeholders = {
        "",
        "selected after cover candidate gate",
        "selected-after-cover-candidate-gate",
        "tbd",
        "none",
    }
    return source not in placeholders


def validate_text_safety(slide, limits):
    errors = []
    warnings = []
    exact_text = [str(x).strip() for x in as_list(slide.get("exact_text")) if str(x).strip()]
    max_lines = int(limits.get("headline_max", 1)) + int(limits.get("subhead_max", 1)) + int(limits.get("label_max", 5))
    max_chars_per_line = int(limits.get("max_chars_per_line", DEFAULT_TEXT_LIMITS["max_chars_per_line"]))
    max_total_chars = int(limits.get("max_total_chars", DEFAULT_TEXT_LIMITS["max_total_chars"]))

    if len(exact_text) > max_lines:
        errors.append(f"too many exact_text lines ({len(exact_text)} > {max_lines}); move dense copy to text_manifest")
    long_lines = [line for line in exact_text if text_len(line) > max_chars_per_line]
    if long_lines:
        errors.append(f"exact_text has lines over {max_chars_per_line} chars; shorten visible text or move detail to text_manifest")
    total = sum(text_len(line) for line in exact_text)
    if total > max_total_chars:
        errors.append(f"exact_text total chars too high ({total} > {max_total_chars}); reduce generated visible text")
    if len(exact_text) > 5:
        warnings.append("more than five visible text lines; verify Japanese remains readable")
    return errors, warnings


def validate(spec, workspace, allow_missing_assets=False, stage="outline"):
    errors = []
    warnings = []

    for required in ("deck", "brand", "render", "slides"):
        if required not in spec:
            errors.append(f"missing top-level `{required}`")

    slides = spec.get("slides") or []
    if not isinstance(slides, list) or not slides:
        errors.append("`slides` must be a non-empty list")
        return errors, warnings

    if not spec.get("prompt_kernel"):
        errors.append("missing `prompt_kernel`; slide prompts need a shared visual direction")

    calibration = spec.get("design_calibration") or {}
    if not calibration:
        errors.append("missing `design_calibration`; public/generic decks need a calibration gate before covers")
    else:
        for key in ("domain_archetype", "audience", "tone", "evidence_strategy"):
            if not calibration.get(key):
                errors.append(f"design_calibration missing `{key}`")

    genome = spec.get("design_genome") or {}
    if stage == "production" and not selected_design_genome(genome):
        errors.append("production stage requires selected `design_genome.source_cover` after the cover candidate gate")

    text_limits = DEFAULT_TEXT_LIMITS.copy()
    text_limits.update(spec.get("text_safety") or {})

    richness = spec.get("visual_richness") or {}
    if richness:
        if "min_supporting_visuals_per_slide" not in richness:
            warnings.append("visual_richness is present but lacks `min_supporting_visuals_per_slide`")
        if "max_supporting_visuals_per_slide" not in richness:
            warnings.append("visual_richness is present but lacks `max_supporting_visuals_per_slide`")

    style_anchor = ((spec.get("render") or {}).get("style_anchor") or {}).get("slide_id")
    if style_anchor is None:
        errors.append("missing `render.style_anchor.slide_id`")
    elif style_anchor not in [slide.get("id") for slide in slides]:
        errors.append(f"render.style_anchor.slide_id `{style_anchor}` does not match any slide id")

    mock_policy = spec.get("mock_ui_policy") or {}
    if mock_policy.get("allowed") and not as_list(mock_policy.get("labels")):
        errors.append("mock_ui_policy.allowed is true but no labels are declared")

    seen_ids = set()
    for index, slide in enumerate(slides, start=1):
        label = f"slide[{index}]"
        sid = slide.get("id")
        if sid is None:
            errors.append(f"{label}: missing `id`")
            sid = index
        sid_label = f"slide {sid}"
        if sid in seen_ids:
            errors.append(f"{sid_label}: duplicate slide id")
        seen_ids.add(sid)

        if not slide.get("title"):
            warnings.append(f"{sid_label}: missing title")
        if not as_list(slide.get("exact_text")):
            warnings.append(f"{sid_label}: no `exact_text`; final image may be hard to audit")
        text_errors, text_warnings = validate_text_safety(slide, text_limits)
        errors.extend(f"{sid_label}: {message}" for message in text_errors)
        warnings.extend(f"{sid_label}: {message}" for message in text_warnings)

        plan = slide.get("richness_plan") or {}
        if richness and not plan:
            errors.append(f"{sid_label}: missing `richness_plan` despite visual_richness gate")
        if plan:
            if not plan.get("hero_visual"):
                errors.append(f"{sid_label}: richness_plan missing `hero_visual`")
            if not as_list(plan.get("supporting_visuals")):
                errors.append(f"{sid_label}: richness_plan missing `supporting_visuals`")
            if not as_list(plan.get("layers")):
                errors.append(f"{sid_label}: richness_plan missing `layers`")
            min_support = plan.get("min_supporting_visuals")
            max_support = plan.get("max_supporting_visuals")
            if min_support is not None and max_support is not None and int(max_support) < int(min_support):
                errors.append(f"{sid_label}: max_supporting_visuals is lower than min_supporting_visuals")

        ss = slide.get("screenshot") or {}
        mode = ss.get("mode", "none")
        if mode not in KNOWN_MODES:
            errors.append(f"{sid_label}: unknown screenshot.mode `{mode}`")
            continue

        targets = targets_from_screenshot_block(ss)
        if mode in LOCK_MODES and not targets:
            errors.append(f"{sid_label}: {mode} requires lock_targets or asset_path")
        if mode in LOCK_MODES and not ss.get("lock_scope"):
            errors.append(f"{sid_label}: {mode} requires `lock_scope`")
        if mode == "screenshot_reference_imagegen" and not targets:
            errors.append(f"{sid_label}: screenshot_reference_imagegen requires an asset_path or lock_targets")

        if mode in REFERENCE_MODES:
            for target in targets:
                asset_path = target.get("asset_path")
                if not asset_path:
                    errors.append(f"{sid_label}: screenshot target `{target.get('name', 'unnamed')}` missing asset_path")
                    continue
                if mode in LOCK_MODES and not target.get("slot"):
                    errors.append(f"{sid_label}: locked target `{target.get('name', asset_path)}` missing slot")
                resolved = resolve_asset(workspace, asset_path)
                if not allow_missing_assets and not resolved.exists():
                    errors.append(f"{sid_label}: screenshot asset not found: {asset_path}")

        if mode in {"mock_ui_allowed", "abstract_ui_only"} and ss.get("lock_targets"):
            warnings.append(f"{sid_label}: {mode} should not carry lock_targets; remove them or switch to a lock mode")
        if mode in {"mock_ui_allowed", "abstract_ui_only"} and not as_list(mock_policy.get("labels")):
            errors.append(f"{sid_label}: {mode} requires mock_ui_policy.labels such as 表示例 or 画面イメージ")

    return errors, warnings


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", required=True)
    parser.add_argument("--workspace", default=".")
    parser.add_argument("--allow-missing-assets", action="store_true")
    parser.add_argument("--stage", choices=["outline", "cover", "production"], default="outline")
    args = parser.parse_args()

    spec_path = pathlib.Path(args.spec)
    workspace = pathlib.Path(args.workspace).resolve()
    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    errors, warnings = validate(spec, workspace, args.allow_missing_assets, args.stage)

    for warning in warnings:
        print(f"WARNING: {warning}")

    if errors:
        print("Deck spec validation failed:")
        for error in errors:
            print(f"- {error}")
        sys.exit(2)

    print(f"Deck spec validation passed: {spec_path}")


if __name__ == "__main__":
    main()
