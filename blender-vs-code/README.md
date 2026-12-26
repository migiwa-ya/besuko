# 「Blender は、もう要らない？ AIに27本作らせて比べた」：プロンプト・数字・プログラム

説明は https://migiwa-ya.github.io/besuko/blender-vs-code/ にあります。

- `prompts/`：AIに渡したプロンプト9つ（全文）
- `results.csv`：27本の採点（11項目）、時間、トークン、費用
- `scripts/`：27本を作ったプログラム。AI（Astra 6.3）が書いたままの物です

名前は、題材（hand＝手、bike＝自転車）、作り方の番号（1 Blenderの全機能、2 Blenderのモデリング機能、3 計算した形をBlenderに渡すだけ、4 Pythonだけ、5 C++だけ）、何本目か、の順です。`hand4-2` は、手・Pythonだけ・2本目です。

プログラムは、検証のときの場所（`/work/src` と `/work/out`）で動かす前提で書かれています。4 と 5 は `build.sh` で `model.obj` が、1〜3 は `model.blend` ができます。1 は、ブラシを動かす自作の道具（`sculptkit`）を使うので、この置き場所だけでは動きません。

プログラムは MIT License です。
