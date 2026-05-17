#!/usr/bin/env python3
"""
Optional helper for public/local URLs. This script does not use OpenAI APIs.
For signed-in apps, prefer Codex Computer Use / Chrome extension with user approval.
"""
import argparse, pathlib, asyncio

async def main_async():
    p = argparse.ArgumentParser()
    p.add_argument('--url', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--width', type=int, default=1440)
    p.add_argument('--height', type=int, default=900)
    p.add_argument('--full-page', action='store_true')
    args = p.parse_args()
    try:
        from playwright.async_api import async_playwright
    except Exception as e:
        raise SystemExit('Playwright is not installed. Install with: pip install playwright && playwright install chromium') from e
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        page = await browser.new_page(viewport={'width': args.width, 'height': args.height})
        await page.goto(args.url, wait_until='networkidle')
        await page.screenshot(path=str(out), full_page=args.full_page)
        await browser.close()
    print(f'Captured {out}')

if __name__ == '__main__':
    asyncio.run(main_async())
