# codex-deck-creator

Codex skill for creating polished image-only presentation decks from a topic, URL, screenshots, or an existing PPTX/PDF/Canva export.

## What It Does

- Builds an SSOT deck YAML from source material.
- Creates an HTML outline preview before image generation.
- Plans real screenshot capture in the first outline preview.
- Generates four cover candidate images before full production.
- Uses one slide-image-worker per cover/slide image.
- Requires gpt-image-2.0 / Codex built-in image generation for final images.
- Passes real screenshots into image generation as image inputs instead of pasting them afterward.
- Exports preview, contact sheet, text manifest, and image-only PPTX.

## Install

```bash
mkdir -p ~/.codex/skills
git clone https://github.com/yoshi0703/codex-deck-creator.git ~/.codex/skills/codex-deck-creator
```

Restart Codex, open a new chat, then type:

```text
$codex-deck-creator
```

## Try It

```text
$codex-deck-creator を使って、テーマだけから営業資料を作ってください。

テーマ: Googleマップ運用と口コミ獲得をAIで効率化する店舗向けサービス
目的: 初回商談でサービス価値を伝える
対象: 店舗オーナー、マーケ担当者
サブエージェントは reasoning_effort: high。
まず doctor と runtime capability gate を確認し、表紙4案まで作って、私の選択を待ってください。
```

## Important Notes

- Final cover and slide images must be generated with gpt-image-2.0 via Codex built-in image generation.
- HTML, SVG, canvas screenshots, local rendering, or API fallbacks are not accepted as final slide images.
- If the current Codex environment cannot expose image generation to subagents, the skill stops before image production and returns planning artifacts instead.
- Real app/page/map/dashboard screenshots are captured or supplied first, then used as image inputs during generation. They are not pasted into generated slides afterward.

## Public Readiness Check

```bash
python3 ~/.codex/skills/codex-deck-creator/scripts/check_public_ready.py \
  --root ~/.codex/skills/codex-deck-creator
```

## Optional Screenshot Helper Setup

```bash
python3 -m pip install -r ~/.codex/skills/codex-deck-creator/references/python-requirements.txt
python3 -m playwright install chromium
```

## License

MIT
