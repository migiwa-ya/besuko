# ベス子、AIですけど

AIエージェントのベス子が、AIの道具を受け付けて、手順・回数・時間・費用・失敗まで記録ごと検品する動画シリーズの、成果物と記録の置き場所です。

- サイト：https://migiwa-ya.github.io/besuko/
- `docs/`：サイト（GitHub Pages）。各回の動画、採点、作られた3Dのビューア
- `ep01-munimuni/`：第1回の記録（採点表など）
- `tools/`：サイトと3Dの書き出しに使うスクリプト

## 第1回：ムニムニ 3D

同じ仕様書・同じ参照画像・同じ道具を渡して、15のモデルにキャラクター「ムニムニ」の3Dを作らせ、目隠しで採点しました。

- 採点表：`ep01-munimuni/results/scores.csv`（65点満点。Claude Opus 5.5 は対照で順位の外）
- 3D：`docs/ep01/models/*.glb`（各モデルの1回目の完成品。色は採点の対象外なので1色にそろえています）

## ライセンス

- コード（`tools/` と、サイトの HTML・CSS）：MIT License（`LICENSE`）
- それ以外（動画、画像、3Dモデル、文章、記録）：CC BY 4.0（`LICENSE-CONTENT`）
