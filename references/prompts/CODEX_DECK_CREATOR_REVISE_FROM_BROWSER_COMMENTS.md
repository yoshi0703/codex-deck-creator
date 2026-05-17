# Revise From Browser Comments — Parallel Image-only Deck Factory

Use the `$codex-deck-creator` skill.

I left comments in Codex in-app browser on `preview/index.html`.

Task:
1. Read the browser comments.
2. Map each comment to the affected slide ID.
3. Decide whether the fix is:
   - slide prompt only,
   - SSOT content,
   - design kernel,
   - screenshot capture / screenshot-informed image regeneration,
   - global deck style.
4. Fix only affected slides unless the comment affects the whole design system.
5. Delegate any needed image regeneration to revision-worker subagents and use gpt-image-2.0 via Codex built-in image generation only.
6. Do not call the OpenAI API.
7. If gpt-image-2.0 is unavailable, stop and report BLOCKED. Do not use HTML, SVG, canvas screenshots, screenshots of HTML, local rendering, or another substitute as revised slide images.
8. If the comment relates to an exact app UI screenshot, do not fake the screenshot. Capture or re-crop the real screenshot, then feed it into gpt-image-2.0 as image input/reference for a regenerated integrated slide. Do not paste or compose the screenshot after generation. If the comment relates to illustrative UI only, mock UI with sample values is allowed.
9. Rebuild preview, contact sheet, and image-only PPTX.

Quality gate:
Before finalizing, verify that each revised slide:
- preserves exact SSOT facts,
- keeps the same style anchor design system,
- has readable Japanese text,
- uses exact app screenshots where required,
- does not introduce unsupported claims.
- allows sample/demo values inside UI mockups when they are clearly contextual and not presented as real results.
- was regenerated through the required delegated gpt-image-2.0 path rather than an HTML/SVG/canvas/local-render substitute.

Report:
- comments addressed,
- slides regenerated,
- screenshots recaptured and used as gpt-image-2.0 inputs,
- files rebuilt,
- remaining risks.
