#!/usr/bin/env python3
import argparse, pathlib, math
from PIL import Image, ImageDraw, ImageFont


def find_image(img_dir, fallback, sid):
    for d in [img_dir, fallback]:
        if d:
            p = d / f'slide_{sid}.png'
            if p.exists():
                return p
    return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--images', required=True)
    p.add_argument('--fallback', default='')
    p.add_argument('--out', required=True)
    p.add_argument('--count', type=int, default=12)
    args = p.parse_args()
    img_dir = pathlib.Path(args.images)
    fallback = pathlib.Path(args.fallback) if args.fallback else None
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    thumbs = []
    for i in range(1, args.count + 1):
        sid = f'{i:02d}'
        pth = find_image(img_dir, fallback, sid)
        if pth:
            im = Image.open(pth).convert('RGB')
        else:
            im = Image.new('RGB', (1600, 900), '#EEEAE3')
            d = ImageDraw.Draw(im)
            d.text((650, 420), f'Missing {sid}', fill='#564C51')
        im.thumbnail((480, 270), Image.LANCZOS)
        canvas = Image.new('RGB', (500, 310), '#FFFFFF')
        canvas.paste(im, ((500-im.width)//2, 20))
        d = ImageDraw.Draw(canvas)
        d.text((20, 285), sid, fill='#414042')
        thumbs.append(canvas)

    cols = 3
    rows = math.ceil(len(thumbs)/cols)
    sheet = Image.new('RGB', (cols*500, rows*310), '#F3F1EC')
    for idx, im in enumerate(thumbs):
        x = (idx % cols) * 500
        y = (idx // cols) * 310
        sheet.paste(im, (x, y))
    sheet.save(out, quality=95)
    print(f'Wrote contact sheet to {out}')

if __name__ == '__main__':
    main()
