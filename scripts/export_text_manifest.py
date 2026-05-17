#!/usr/bin/env python3
import argparse, pathlib, yaml


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--spec', required=True)
    p.add_argument('--out', required=True)
    args = p.parse_args()
    spec = yaml.safe_load(open(args.spec, encoding='utf-8'))
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    deck = spec.get('deck', {})
    lines.append(f"# Text Manifest — {deck.get('title','Deck')}\n")
    lines.append('This manifest preserves the readable slide text, screenshot modes, and image-only accessibility notes for review.\n')
    for slide in spec.get('slides', []):
        sid = str(slide.get('id')).zfill(2)
        lines.append(f"## Slide {sid}: {slide.get('title','')}\n")
        lines.append(f"Purpose: {slide.get('role','')}\n")
        lines.append('Text:\n')
        for t in slide.get('exact_text', []):
            lines.append(f"- {t}\n")
        ss = slide.get('screenshot', {}) or {}
        lines.append(f"Screenshot mode: {ss.get('mode','none')}\n")
        if ss.get('lock_scope'):
            lines.append(f"Lock scope: {ss.get('lock_scope')}\n")
        if ss.get('desired_state'):
            lines.append(f"Screenshot note: {ss.get('desired_state')}\n")
        lines.append(f"Visual brief: {slide.get('visual_brief','')}\n")
        lines.append('\n')
    out.write_text(''.join(lines), encoding='utf-8')
    print(f'Wrote {out}')

if __name__ == '__main__':
    main()
