# Quality Gate

A slide passes only when all critical checks are satisfied.

## Critical checks

1. Factual accuracy
   - no unsupported business claim, real-world metric, price, testimonial, feature, guarantee, capability, integration, security/compliance claim, ranking, customer count, adoption number, or contact detail.
   - all headline/body/CTA/pricing/testimonial/badge copy must match or faithfully simplify the SSOT.
   - clearly labeled sample/demo values inside UI mockups are allowed and are not factual errors.

2. Japanese text quality
   - readable at presentation size.
   - no broken glyphs, fake pseudo-text, random English filler, or typo-like artifacts.
   - main headline remains readable in the contact sheet.
   - generated UI labels are short; long text belongs in the text manifest.

3. Design consistency
   - same color palette, spacing, card style, icon style, and typography feeling as slide 01.
   - the whole deck must feel like one coherent design system, not separate unrelated image generations.
   - parent PM must compare slides together for color, typography feeling, spacing, card treatment, icon language, screenshot framing, density, and Japanese text hierarchy.
   - topic-first/text-first decks must meet Canva-level visual richness: hero object, supporting modules, layered depth, and contextual visuals.
   - richness must have a clear upper bound: supporting modules may not bury the headline or primary evidence.
   - motifs must fit the domain rather than defaulting to a generic app/SaaS/dashboard look.
   - no cheap flyer design.
   - no excessive AI glow or cyberpunk styling.

4. Screenshot fidelity and UI mode
   - if `screenshot_lock_composite`, the actual full-screen screenshot asset must be used as gpt-image-2.0 input/reference and appear naturally integrated in the generated slide.
   - if `partial_screenshot_lock_composite` or `evidence_lock_composite`, each declared primary screenshot/evidence asset must be used as gpt-image-2.0 input/reference and appear naturally integrated in the final slide.
   - a late pasted screenshot rectangle, visible cut edge, empty screenshot frame, or deterministic composition output is a failure unless the user explicitly requested legacy composition.
   - generated fake UI is a failure only when it replaces a declared locked target or when the slide claims/requires exact real app UI.
   - generated illustrative UI is allowed for secondary cards, charts, controls, maps, and labels when the slide declares them as mock/explanatory UI.

5. Visual hierarchy
   - one main message per slide.
   - important headline is dominant.
   - supporting cards do not overwhelm.
   - the declared `primary_focus` is obvious within three seconds.
   - every declared `must_not_compete_with` element still has visual priority.

6. Brand/legal hygiene
   - no unauthorized third-party logos.
   - abstract map/social icons only unless assets are supplied and allowed.

7. Generation method compliance
   - cover candidates, style anchor, revised images, and final slide images must be generated with gpt-image-2.0 via Codex built-in image generation.
   - HTML, SVG, canvas screenshots, screenshots of HTML, local rendering, or other substitute outputs must not be accepted as final slide images.
   - if required generation evidence is missing or the output appears to be a substitute, mark RERUN or BLOCKED.
   - worker reports must confirm gpt-image-2.0/Codex built-in image generation.
   - for screenshot/reference modes, worker reports must list every screenshot asset passed as image input/reference.

## Scoring

Score 0-5:

- 5 = ready to present.
- 4 = acceptable; minor polish only.
- 3 = usable but should rerun if time allows.
- 2 = must rerun.
- 1 = severe failure.
- 0 = missing output.

## Concrete QA Checklist

Mark a slide PASS only when all apply:

- output is a single full-slide gpt-image-2.0 image, not HTML/SVG/canvas/local rendering;
- worker report confirms gpt-image-2.0/Codex built-in image generation and required input/reference assets;
- headline and primary labels are readable in the contact sheet;
- visible text matches `exact_text` closely enough to present;
- the slide includes its declared hero visual, supporting modules, and layers;
- supporting visuals stay within `max_supporting_visuals` or remain clearly hierarchical;
- `primary_focus` is visually obvious;
- domain motifs match `design_calibration.domain_archetype`;
- screenshot lock modes use supplied screenshot assets as image input/reference and do not look pasted afterward;
- mock UI is labeled when it uses sample/demo values;
- no unsupported fact, logo, metric, customer proof, guarantee, ranking, compliance/security claim, or product capability appears.

Automatic RERUN triggers:

- a sample/demo value is presented as a real business claim, adoption number, customer count, performance result, guarantee, testimonial, pricing detail, compliance/security claim, ranking, or badge;
- a mock UI shows unsupported product capabilities, integrations, automations, or screens not in the SSOT;
- a required locked screenshot target is replaced by hallucinated UI;
- a required screenshot target appears as a late paste/composite instead of being integrated through gpt-image-2.0 generation;
- a topic-first/text-first slide is sparse, mostly text-only, or missing the declared `richness_plan` hero/supporting/layered elements;
- core Japanese text is unreadable or materially wrong;
- a feature/capability appears that is not in the SSOT.
- a slide image was generated by HTML/SVG/canvas/local rendering instead of gpt-image-2.0;
- deck-wide design consistency breaks across multiple slides.

Do NOT rerun solely because a UI mock contains sample values such as `12,345`, `4.7`, chart placeholders, dummy review counts, sample dates, or generic sample users, as long as they are clearly inside an illustrative UI context and not framed as real facts.
