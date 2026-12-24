# 制作編「AIに『何か違う』と言っても、直らない」：コード

説明は https://migiwa-ya.github.io/besuko/munimuni-making/ にあります。

- `examples/`：単体で動く最小例（Blender 5.3.1 で確認。番組で書いたもの）
  - `blender -b --factory-startup -P hair_follow.py -- tri`（`uv`・`none` も）
  - `blender -b --factory-startup -P reduce_faces.py`
- `original/`：制作で使ったコード
  - `r05_nodes.py`・`r05_bind.py`・`r05_test.py`：5本目で、作り手の Astra 6.3（gpt-6.3-astra） が書いた毛の追従（ムニムニのファイル用で、単体では動きません。`/work/` は作業用フォルダです）
  - `silhouette_diff.py`・`lidcheck.py`：指示を書いたAI（Claude） が書いた検査の道具

コードは MIT License です。キャラクター「ムニムニ」のデザインと画像は CC BY 4.0 の対象外です。
