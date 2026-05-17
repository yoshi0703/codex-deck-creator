#!/usr/bin/env python3
"""Legacy screenshot paste/composition helper.

This script is intentionally disabled by default. The deck workflow now requires
real screenshot assets to be passed into gpt-image-2.0 as image input/reference
so the final slide is one integrated generated image, not a late pasted
composite. Use this only when the user explicitly requests legacy composition.
"""
import argparse, pathlib, yaml
from PIL import Image, ImageDraw

LOCK_MODES = {
    'screenshot_lock_composite',
    'partial_screenshot_lock_composite',
    'evidence_lock_composite',
}


def rounded_mask(size, radius):
    mask = Image.new('L', size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([0, 0, size[0]-1, size[1]-1], radius=radius, fill=255)
    return mask


def paste_fit(base, screenshot, box, radius=24, fit='cover'):
    x, y, w, h = box
    sw, sh = screenshot.size
    target_ratio = w / h
    src_ratio = sw / sh

    if fit == 'contain':
        # contain entire screenshot within box; fill unused area with white
        scale = min(w / sw, h / sh)
        nw, nh = max(1, int(sw * scale)), max(1, int(sh * scale))
        resized = screenshot.resize((nw, nh), Image.LANCZOS)
        canvas = Image.new('RGB', (w, h), 'white')
        canvas.paste(resized, ((w - nw) // 2, (h - nh) // 2))
        mask = rounded_mask((w, h), radius)
        base.paste(canvas, (x, y), mask)
        return base

    # cover crop screenshot to box aspect ratio
    if src_ratio > target_ratio:
        new_w = int(sh * target_ratio)
        left = (sw - new_w) // 2
        crop = screenshot.crop((left, 0, left + new_w, sh))
    else:
        new_h = int(sw / target_ratio)
        top = (sh - new_h) // 2
        crop = screenshot.crop((0, top, sw, top + new_h))
    resized = crop.resize((w, h), Image.LANCZOS)
    mask = rounded_mask((w, h), radius)
    base.paste(resized, (x, y), mask)
    return base


def targets_from_screenshot_block(ss):
    """Support v1 single asset_path/slot and v1.3 multi lock_targets."""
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


def norm_box(slot, W, H):
    x = int(float(slot.get('x', 0.5)) * W)
    y = int(float(slot.get('y', 0.2)) * H)
    w = int(float(slot.get('w', 0.3)) * W)
    h = int(float(slot.get('h', 0.5)) * H)
    return x, y, w, h


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--spec', required=True)
    p.add_argument('--raw', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--allow-legacy-composite', action='store_true')
    args = p.parse_args()
    if not args.allow_legacy_composite:
        raise SystemExit(
            'compose_locked_screens.py is legacy-only. Use gpt-image-2.0 with '
            'screenshot image input/reference instead, or pass '
            '--allow-legacy-composite only when the user explicitly requested '
            'direct paste/composition.'
        )
    spec = yaml.safe_load(open(args.spec, encoding='utf-8'))
    raw_dir = pathlib.Path(args.raw)
    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    generated = 0
    warnings = []

    for slide in spec.get('slides', []):
        sid = str(slide['id']).zfill(2)
        ss = slide.get('screenshot', {}) or {}
        mode = ss.get('mode', 'none')
        raw_path = raw_dir / f'slide_{sid}.png'
        final_path = out_dir / f'slide_{sid}.png'
        if not raw_path.exists():
            continue

        base = Image.open(raw_path).convert('RGB')
        if mode in LOCK_MODES:
            targets = targets_from_screenshot_block(ss)
            if not targets:
                warnings.append(f'slide {sid}: lock mode without lock_targets/asset_path')
            for target in targets:
                asset_path = pathlib.Path(target.get('asset_path', ''))
                if not asset_path.exists():
                    warnings.append(f'slide {sid}: screenshot asset missing for target {target.get("name", "unnamed")}: {asset_path}')
                    continue
                screenshot = Image.open(asset_path).convert('RGB')
                slot = target.get('slot', {}) or {}
                W, H = base.size
                x, y, w, h = norm_box(slot, W, H)
                radius = int(slot.get('radius', target.get('radius', 24)))
                fit = target.get('fit', 'cover')
                base = paste_fit(base, screenshot, (x, y, w, h), radius=radius, fit=fit)

        base.save(final_path, quality=95)
        generated += 1

    for w in warnings:
        print('WARNING:', w)
    print(f'Wrote {generated} final slides to {out_dir}')

if __name__ == '__main__':
    main()
