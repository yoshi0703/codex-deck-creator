#!/usr/bin/env python3
import argparse, pathlib, yaml
from pptx import Presentation
from pptx.util import Inches


def image_path(primary, fallback, sid):
    for d in [primary, fallback]:
        if d:
            p = d / f'slide_{sid}.png'
            if p.exists():
                return p
    return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--spec', required=True)
    p.add_argument('--images', required=True)
    p.add_argument('--fallback', default='')
    p.add_argument('--out', required=True)
    args = p.parse_args()
    spec = yaml.safe_load(open(args.spec, encoding='utf-8'))
    img_dir = pathlib.Path(args.images)
    fallback = pathlib.Path(args.fallback) if args.fallback else None
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    prs = Presentation()
    prs.slide_width = Inches(13.333333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    # remove initial slide if present is handled by creating new only
    for slide in spec.get('slides', []):
        sid = str(slide['id']).zfill(2)
        pth = image_path(img_dir, fallback, sid)
        if not pth:
            raise FileNotFoundError(f'Missing slide image for {sid}')
        s = prs.slides.add_slide(blank)
        s.shapes.add_picture(str(pth), 0, 0, width=prs.slide_width, height=prs.slide_height)
    prs.save(out)
    print(f'Wrote image-only PPTX to {out}')

if __name__ == '__main__':
    main()
