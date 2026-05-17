#!/usr/bin/env python3
import argparse, html, os, pathlib, yaml


def href_for(path, out):
    try:
        rel = path.resolve().relative_to(out.parent.resolve())
    except ValueError:
        try:
            rel = pathlib.Path(os.path.relpath(path.resolve(), out.parent.resolve()))
        except ValueError:
            rel = path.resolve()
    return str(rel).replace(chr(92), "/")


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

    cards = []
    for slide in spec.get('slides', []):
        sid = str(slide['id']).zfill(2)
        title = html.escape(slide.get('title', ''))
        p1 = img_dir / f'slide_{sid}.png'
        p2 = fallback / f'slide_{sid}.png' if fallback else None
        path = p1 if p1.exists() else p2 if p2 and p2.exists() else None
        if path:
            img = f'<img src="{html.escape(href_for(path, out))}" alt="slide {sid}">'
        else:
            img = '<div class="missing">Missing slide image</div>'
        cards.append(f'<section class="slide-card" id="slide-{sid}"><div class="meta">{sid} / {title}</div>{img}</section>')

    doc = f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(spec["deck"].get("title", "Deck Preview"))}</title>
<style>
body {{ margin:0; background:#f3f1ec; font-family:-apple-system,BlinkMacSystemFont,"Hiragino Sans","Yu Gothic",sans-serif; color:#333; }}
header {{ position:sticky; top:0; background:rgba(255,251,247,.94); backdrop-filter: blur(10px); padding:16px 24px; border-bottom:1px solid #e8e4df; z-index:2; }}
h1 {{ margin:0; font-size:18px; }}
main {{ max-width:1280px; margin:24px auto 80px; padding:0 20px; }}
.slide-card {{ margin:0 0 32px; background:white; border:1px solid #e8e4df; border-radius:18px; padding:14px; box-shadow:0 12px 40px rgba(30,20,10,.08); }}
.meta {{ font-size:14px; color:#564C51; margin:0 0 10px; }}
img {{ width:100%; height:auto; display:block; border-radius:12px; background:#fff; }}
.missing {{ aspect-ratio:16/9; display:flex; align-items:center; justify-content:center; border:2px dashed #c9c2ba; color:#8a817a; border-radius:12px; }}
</style>
</head>
<body>
<header><h1>{html.escape(spec["deck"].get("title", "Deck Preview"))} — Browser Comment Preview</h1></header>
<main>
{''.join(cards)}
</main>
</body>
</html>'''
    out.write_text(doc, encoding='utf-8')
    print(f'Wrote preview to {out}')

if __name__ == '__main__':
    main()
