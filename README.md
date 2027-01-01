# ベス子、AIですけど

AIエージェントのベス子が、AIの道具を受け付けて、手順・回数・時間・費用・失敗まで記録ごと検品する動画シリーズの、成果物と記録の置き場所です。

- サイト：https://migiwa-ya.github.io/besuko/
- `docs/`：サイト（GitHub Pages）。各回の動画、採点、作られた3Dのビューア
- `ep01-munimuni/`：第1回の記録（採点表など）
- `explainer-video/`：解説動画のスキルの写しと、会議の資料の例
- `voice/`：声の高さだけを書き換えるコード
- `bgm/`：音楽生成AIに渡したプロンプト、測った数字、測るコードとつなぐコード
- `blender-vs-code/`：手と自転車の3Dを5つの作り方で作らせた回の、プロンプト、27本の数字、プログラム
- `2d-character-motion/`：絵1枚を、動いて話すキャラクターにした回の、スキルと試せるスクリプト
- `lean-proof/`：Lean の回の、証明、比べるコード、AIの答え
- `brainrot/`：ブレインロット動画の回の、Colab のノートブックとプロンプト
- `sakana-ai/`：サカナAIの回の、プロンプト、32本の数字、魚の絵
- `ai-kakizome/`：AI書き初めの回の、頼んだ文、道具の説明、18回の数字、「未」の筆の動き
- `tools/`：サイトと3Dの書き出しに使うスクリプト（`python3 tools/build_site.py`。Pygments が要ります）

## 第1回：ムニムニ 3D

同じ仕様書・同じ参照画像・同じ道具を渡して、15のモデルにキャラクター「ムニムニ」の3Dを作らせ、目隠しで採点しました。

- 採点表と採点のしかた：`ep01-munimuni/results/`（65点満点。Claude Opus 5.5 は対照で順位の外）
- AIに渡したもの：`ep01-munimuni/kit/`（撮影時の版が残っている指示文・作業規則・スキルの抜粋・参照画像）
- 3D：`docs/ep01/models/*.glb`（各モデルの1回目の完成品。色は採点の対象外なので1色にそろえています）
- 3D：`docs/munimuni-making/models/*.glb`（制作編の1本目・20本目）、`docs/munimuni-compare/models/*.glb`（比較編の2体。どちらもブラウザ用に、毛を間引いて色と陰を塗り込んだ軽い版）

## ライセンス

- コード（`tools/`、`lean-proof/`、`brainrot/` と、サイトの HTML・CSS）：MIT License（`LICENSE`）
- スキルの写し（`explainer-video/skill/`）：MIT License（`explainer-video/skill/LICENSE`）
- 2Dの絵を動かすスキルとスクリプト（`2d-character-motion/skill/`）：MIT License（`2d-character-motion/skill/LICENSE`）
- それ以外（動画、画像、3Dモデル、文章、記録）：CC BY 4.0（`LICENSE-CONTENT`）
- ただし、キャラクター「ムニムニ」のデザインと参照画像は CC BY の対象外です（詳しくは `LICENSE-CONTENT`）
- 声の回の動画の合成音声（Koyori-TTS）も CC BY の対象外です。音声を切り出して素材として配ることはできません
- 2Dの絵を動かす回の、ベス子の絵と人物の動画も CC BY の対象外です
- ブレインロット動画の回の、キャラクター「Pinguino Catodino」の絵と動画も CC BY の対象外です
- サカナAIの回の、AIが作った魚の絵と気象のページ（`sakana-ai/fish/`、`docs/sakana-ai/`）は CC BY の対象外です。作ったAIのサービスの条件が適用されます。気象のデータの出典は、気象庁「過去の気象データ検索」です
- BGMの回、Blenderの回、2Dの絵を動かす回、Lean の回、ブレインロット動画の回、サカナAIの回、AI書き初めの回の動画の中の曲と合成音声も CC BY の対象外です（それぞれの道具の条件が適用されます）
