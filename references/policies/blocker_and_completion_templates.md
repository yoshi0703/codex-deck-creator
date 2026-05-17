# Blocker And Completion Templates

Use short, actionable messages when the harness cannot proceed or when delivery is ready.

## Blocked States

### BLOCKED_IMAGEGEN_UNAVAILABLE

```text
BLOCKED_IMAGEGEN_UNAVAILABLE
完成画像の生成だけ止まっています。この環境ではサブエージェント側から gpt-image-2.0 / Codex built-in image generation を呼び出せません。ルール上、HTML/SVG/ローカル描画/API代替で「作ったことにする」ことはできないため、画像生成フェーズの手前で止めています。
ここまで出せるもの: SSOT、構成プレビュー、表紙/スライド生成プロンプト、必要スクショ一覧、未確定事項。
次の選択肢: 画像生成ツールが使えるCodex環境で再実行する / 画像生成なしでプロンプト一式まで受け取る / ルールを変更して別方式を明示許可する。
```

### BLOCKED_WORKER_UNAVAILABLE

```text
BLOCKED_WORKER_UNAVAILABLE
完成画像の生成だけ止まっています。このワークフローは「1枚のスライド画像 = 1サブエージェント = 1 gpt-image-2.0 ジョブ」を前提にしていますが、現在サブエージェントを使えません。親スレッドで代替生成すると再現性と検証境界が崩れるため、画像生成前で止めています。
ここまで出せるもの: SSOT、構成プレビュー、表紙/スライド生成プロンプト、必要スクショ一覧、未確定事項。
次の選択肢: サブエージェント利用可能な環境で再実行する / 生成キューだけ出力する。
```

### BLOCKED_SCREENSHOT_ACCESS

```text
BLOCKED_SCREENSHOT_ACCESS
このスライドは実画面のロック対象がありますが、スクショ素材を取得できませんでした。実スクショを後から貼り付けることは禁止です。gpt-image-2.0 に画像入力として渡せる素材が必要です。
次の選択肢: URL/ログイン/スクショ素材を共有する / そのスライドを `mock_ui_allowed` または `abstract_ui_only` に変更して、実画面とは言わない構成にする。
```

## Completion Template

```text
完了しました。そのまま共有できる画像のみPPTXと、修正確認に使えるプレビュー/コンタクトシート/テキストマニフェストを出力しています。

- Preview: preview/index.html
- Contact sheet: generated/contact_sheets/contact_sheet.png
- PPTX: generated/final_image_only_deck.pptx
- Text manifest: generated/text_manifest.md
- QA: work/reports/deck_quality_review.md

未確定の事実や取得できなかったスクショがある場合は、ここに短く列挙します。
```
