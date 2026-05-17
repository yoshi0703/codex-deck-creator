#!/usr/bin/env python3
import argparse, csv, pathlib, yaml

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


def target_assets(ss):
    targets = ss.get('lock_targets') or ss.get('locked_regions') or []
    if targets:
        return [t.get('asset_path','') for t in targets if t.get('asset_path')]
    if ss.get('asset_path'):
        return [ss.get('asset_path')]
    return []


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--spec', required=True)
    p.add_argument('--out', required=True)
    args = p.parse_args()
    spec = yaml.safe_load(open(args.spec, encoding='utf-8'))
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for s in spec.get('slides', []):
        sid = str(s['id']).zfill(2)
        ss = s.get('screenshot', {}) or {}
        mode = ss.get('mode', 'none')
        if mode not in KNOWN_MODES:
            raise SystemExit(f"slide {sid}: unknown screenshot.mode `{mode}`")
        requires = bool(ss.get('required', False)) or mode in LOCK_MODES
        assets = target_assets(ss)
        if sid == '01':
            status = 'style_anchor_first'
        elif requires and mode in LOCK_MODES:
            status = 'needs_screenshot_input_for_imagegen_or_confirm_mock'
        else:
            status = 'ready_for_imagegen'
        rows.append({
            'job_id': f'slide_{sid}',
            'slide_id': sid,
            'title': s.get('title', ''),
            'requires_screenshot': str(requires).lower(),
            'screenshot_mode': mode,
            'lock_scope': ss.get('lock_scope',''),
            'screenshot_assets': ';'.join(assets),
            'prompt_path': f'generated/imagegen_queue/slide_{sid}.imagegen.md',
            'raw_output_path': '',
            'final_output_path': f'generated/slides/slide_{sid}.png',
            'assigned_agent': '',
            'status': status,
            'qa_status': '',
            'notes': ss.get('desired_state', '')
        })
    with out.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f'Wrote {out} with {len(rows)} jobs')

if __name__ == '__main__':
    main()
