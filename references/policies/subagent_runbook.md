# Subagent Runbook

## Parent run sequence

1. Read source material.
2. Update deck SSOT.
3. Run screenshot planning and classify each app screen as full-screen lock, primary-element lock, reference-only, or mock-only.
4. Run a runtime capability probe with one slide-image-worker. If gpt-image-2.0 is unavailable inside the worker, stop before image production.
5. Generate four cover candidate prompt files.
6. Immediately spawn four cover image workers and create the four PNG cover candidates.
7. Run `check_cover_candidates.py` and show the four images to the user for selection.
8. Spawn screenshot-captain and wait for completion when locked evidence is needed.
9. Build job board.
10. Assign slide 01 to one slide-image worker as the style anchor.
11. Spawn slide-image workers in waves up to six, using one worker per slide image by default.
12. Collect worker reports.
13. Verify worker reports list gpt-image-2.0 and required input/reference assets.
14. Verify screenshot-informed generated outputs.
15. Build preview and contact sheet.
16. Spawn QA reviewer.
17. Spawn revision workers for failed slides.
18. Export PPTX.

Parent rule: the parent is統括リーダー and quality-assurance PM. It must not generate final images directly. All cover candidates, style anchors, slide images, and revised images must be delegated to slide-image-worker or revision-worker subagents and generated with gpt-image-2.0 via Codex built-in image generation. One cover or slide image equals one slide-image-worker subagent and one gpt-image-2.0 job by default. The worker must invoke gpt-image-2.0 from inside the subagent context and save the PNG to the declared path. For screenshot lock modes, the worker must attach the real screenshot asset(s) to gpt-image-2.0 and generate one integrated final slide image. If that delegated gpt-image-2.0 path is unavailable, stop and report BLOCKED instead of using HTML/SVG/canvas/local-render substitutes. Do not paste screenshots into generated slides after the fact.

## Wave scheduling example for 12 slides

```text
Stage A: slide 01 style anchor, single worker
Stage B: workers for slides 02,03,04,05,06,07
Stage C: as workers finish, launch slides 08,09,10,11,12
Stage D: QA
Stage E: reruns only where needed
```

## Job board fields

- `job_id`
- `slide_id`
- `title`
- `requires_screenshot`
- `screenshot_mode`
- `prompt_path`
- `raw_output_path`
- `final_output_path`
- `assigned_agent`
- `status`
- `qa_status`
- `notes`
- `lock_scope`
- `screenshot_assets`

## Status values

- `pending`
- `blocked_screenshot`
- `ready_for_imagegen`
- `running`
- `needs_screenshot_input_for_imagegen`
- `generated`
- `qa_pass`
- `qa_rerun`
- `final`
