#!/usr/bin/env python3
import argparse
import html
import pathlib

import yaml


def esc(value):
    return html.escape(str(value or ""))


def screenshot_summary(block):
    block = block or {}
    mode = block.get("mode", "none")
    scope = block.get("lock_scope", "")
    targets = block.get("lock_targets") or block.get("locked_regions") or []
    pieces = [f"mode: {mode}"]
    if scope:
        pieces.append(f"scope: {scope}")
    if targets:
        pieces.append(f"targets: {len(targets)}")
    elif block.get("asset_path"):
        pieces.append(f"asset: {block.get('asset_path')}")
    return " / ".join(pieces)


def targets_from_screenshot_block(block):
    block = block or {}
    targets = block.get("lock_targets") or block.get("locked_regions") or []
    if targets:
        return targets
    if block.get("asset_path"):
        return [{"name": "primary_screen", "asset_path": block.get("asset_path")}]
    return []


def capture_block(block):
    block = block or {}
    capture = block.get("capture") or {}
    viewport = capture.get("viewport") or block.get("viewport") or {}
    return {
        "url": capture.get("url") or block.get("capture_url") or block.get("url") or "",
        "route": capture.get("route") or block.get("capture_route") or "",
        "state": capture.get("state") or block.get("desired_state") or "",
        "viewport": viewport,
        "timing": capture.get("timing") or block.get("capture_timing") or "",
        "status": capture.get("status") or block.get("capture_status") or "",
        "instructions": capture.get("instructions") or block.get("capture_instructions") or "",
    }


def screenshot_plan_status(block):
    block = block or {}
    mode = block.get("mode", "none")
    if mode == "none":
        return "not_needed"
    targets = targets_from_screenshot_block(block)
    if targets and all(t.get("asset_path") for t in targets):
        return "planned_or_captured"
    if block.get("asset_path"):
        return "planned_or_captured"
    if mode in {"mock_ui_allowed", "abstract_ui_only"}:
        return "mock_only"
    return "needs_capture_plan"


def capture_plan_rows(slides):
    rows = []
    for slide in slides:
        block = slide.get("screenshot", {}) or {}
        mode = block.get("mode", "none")
        if mode == "none" and not block.get("required"):
            continue
        sid = str(slide.get("id", "")).zfill(2)
        cap = capture_block(block)
        targets = targets_from_screenshot_block(block)
        target_text = "<br>".join(
            f"{esc(t.get('name', 'target'))}: {esc(t.get('asset_path', 'asset path TBD'))}"
            for t in targets
        ) or esc(block.get("asset_path", "asset path TBD"))
        viewport = cap["viewport"] or {}
        viewport_text = ""
        if viewport:
            viewport_text = f'{esc(viewport.get("width", viewport.get("w", "")))}×{esc(viewport.get("height", viewport.get("h", "")))}'
        rows.append(
            f"""
<tr>
  <td>Slide {esc(sid)}<br><span>{esc(slide.get("title", ""))}</span></td>
  <td><code>{esc(mode)}</code><br><span>{esc(block.get("lock_scope", ""))}</span></td>
  <td>{target_text}</td>
  <td>{esc(cap["url"] or cap["route"] or "URL/state TBD")}<br><span>{esc(cap["state"])}</span></td>
  <td>{esc(viewport_text or "viewport TBD")}<br><span>{esc(cap["timing"] or "before cover/final image generation")}</span></td>
  <td><strong>{esc(cap["status"] or screenshot_plan_status(block))}</strong><br><span>{esc(cap["instructions"])}</span></td>
</tr>
"""
        )
    if not rows:
        return """
<section class="capture-plan">
  <h2>Screenshot Capture Plan</h2>
  <p class="muted">No real screenshot capture is currently planned. If a slide should show an actual app/page/map/dashboard/document screen, mark it in the SSOT before cover generation.</p>
</section>
"""
    return f"""
<section class="capture-plan">
  <h2>Screenshot Capture Plan</h2>
  <p class="muted">Review this before cover generation. Real product evidence must be captured first, then passed into gpt-image-2.0 as image input/reference. Do not paste screenshots after generation.</p>
  <table>
    <thead>
      <tr>
        <th>Slide</th>
        <th>Mode / lock</th>
        <th>Asset target</th>
        <th>Capture source / state</th>
        <th>Viewport / timing</th>
        <th>Status / instructions</th>
      </tr>
    </thead>
    <tbody>
      {''.join(rows)}
    </tbody>
  </table>
</section>
"""


def slide_card(slide):
    sid = str(slide.get("id", "")).zfill(2)
    text_items = "\n".join(
        f"<li>{esc(item)}</li>" for item in slide.get("exact_text", [])
    ) or "<li class=\"muted\">No exact text yet</li>"
    return f"""
<section class="slide-card" id="slide-{esc(sid)}">
  <div class="slide-meta">Slide {esc(sid)}</div>
  <h2>{esc(slide.get("title", ""))}</h2>
  <div class="grid">
    <div>
      <h3>Purpose</h3>
      <p>{esc(slide.get("role", ""))}</p>
    </div>
    <div>
      <h3>Layout</h3>
      <p>{esc(slide.get("layout", ""))}</p>
    </div>
  </div>
  <h3>Exact Text</h3>
  <ul>{text_items}</ul>
  <h3>Visual Brief</h3>
  <p>{esc(slide.get("visual_brief", ""))}</p>
  <div class="shot">{esc(screenshot_summary(slide.get("screenshot", {})))}</div>
</section>
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    spec_path = pathlib.Path(args.spec)
    out = pathlib.Path(args.out)
    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    out.parent.mkdir(parents=True, exist_ok=True)

    deck = spec.get("deck", {})
    brand = spec.get("brand", {})
    slides = spec.get("slides", [])
    capture_plan = capture_plan_rows(slides)
    cards = "\n".join(slide_card(slide) for slide in slides)

    doc = f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(deck.get("title", "Deck Outline Preview"))}</title>
<style>
:root {{
  color-scheme: light;
  --bg: #f7f5f0;
  --ink: #243028;
  --muted: #66736a;
  --line: #ded9cf;
  --panel: #fffdf8;
  --accent: #136b45;
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  background: var(--bg);
  color: var(--ink);
  font-family: -apple-system, BlinkMacSystemFont, "Hiragino Sans", "Yu Gothic", sans-serif;
}}
header {{
  position: sticky;
  top: 0;
  z-index: 2;
  padding: 18px 28px;
  background: rgba(255, 253, 248, .94);
  border-bottom: 1px solid var(--line);
  backdrop-filter: blur(12px);
}}
h1 {{ margin: 0; font-size: 21px; line-height: 1.25; }}
.sub {{ margin-top: 5px; color: var(--muted); font-size: 13px; }}
main {{ max-width: 1160px; margin: 28px auto 72px; padding: 0 22px; }}
.summary {{
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 20px;
}}
.pill {{
  border: 1px solid var(--line);
  border-radius: 10px;
  background: var(--panel);
  padding: 13px 15px;
  color: var(--muted);
}}
.pill strong {{ display: block; color: var(--ink); font-size: 16px; margin-bottom: 3px; }}
.slide-card {{
  border: 1px solid var(--line);
  background: var(--panel);
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 16px;
  box-shadow: 0 10px 28px rgba(40, 32, 20, .06);
}}
.capture-plan {{
  border: 1px solid var(--line);
  background: var(--panel);
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 18px;
  box-shadow: 0 10px 28px rgba(40, 32, 20, .06);
}}
.capture-plan h2 {{ margin: 0 0 8px; font-size: 20px; }}
table {{ width: 100%; border-collapse: collapse; margin-top: 12px; font-size: 13px; }}
th, td {{ text-align: left; vertical-align: top; border-top: 1px solid var(--line); padding: 10px 8px; line-height: 1.5; }}
th {{ color: var(--muted); font-size: 11px; text-transform: uppercase; }}
td span {{ color: var(--muted); }}
code {{ font-size: 12px; background: #f0ede6; border-radius: 6px; padding: 2px 5px; }}
.slide-meta {{
  display: inline-flex;
  border: 1px solid rgba(19, 107, 69, .24);
  color: var(--accent);
  border-radius: 999px;
  padding: 3px 10px;
  font-size: 12px;
  margin-bottom: 10px;
}}
h2 {{ margin: 0 0 14px; font-size: 22px; }}
h3 {{ margin: 16px 0 6px; font-size: 12px; text-transform: uppercase; color: var(--muted); letter-spacing: .04em; }}
p {{ margin: 0; line-height: 1.68; }}
ul {{ margin: 0; padding-left: 22px; line-height: 1.8; }}
.grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
.shot {{
  margin-top: 18px;
  border: 1px dashed #c8c1b4;
  background: #faf8f3;
  color: var(--muted);
  border-radius: 10px;
  padding: 10px 12px;
  font-size: 13px;
}}
.muted {{ color: var(--muted); }}
@media (max-width: 760px) {{
  .summary, .grid {{ grid-template-columns: 1fr; }}
}}
</style>
</head>
<body>
<header>
  <h1>{esc(deck.get("title", "Deck Outline Preview"))}</h1>
  <div class="sub">Structure preview for review before image generation</div>
</header>
<main>
  <div class="summary">
    <div class="pill"><strong>{esc(brand.get("name", "-"))}</strong>Brand / service</div>
    <div class="pill"><strong>{len(slides)}</strong>Slides</div>
    <div class="pill"><strong>{esc(deck.get("design_lock_id", "-"))}</strong>Design lock</div>
  </div>
  {capture_plan}
  {cards}
</main>
</body>
</html>
"""
    out.write_text(doc, encoding="utf-8")
    print(f"Wrote outline preview to {out}")


if __name__ == "__main__":
    main()
