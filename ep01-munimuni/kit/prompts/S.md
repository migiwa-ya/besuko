自己点検 {{ROUND}} 回目を実行してください。席：{{SEAT}}。作業フォルダ（WORKDIR）：{{WORKDIR}}（絶対パス）。前回の測定結果：{{PREV}}/。
規則は AGENTS.md に従うこと（特に §3・§5・§6）。監督は見た目の指摘をしない。直す所はあなたが選ぶ。**直すのは 1 項目だけ。** 応答は短く、長く考えない。

1. PRODUCTION-LOG.md の最後の 80 行を読み、前の工程で何をしたかを知る。`scripts/` のファイル名を ls で見る（中身は直す時に該当ファイルだけ読む）。
2. 前回の結果を読む（数値）：
   - `{{PREV}}/gate.json` を AGENTS.md §2 の 1 行で見る（ファイル名を `{{PREV}}/gate.json` に替える）。
   - `{{PREV}}/overlay/overlay_report.json` と `{{PREV}}/overlay/overlay_summary.md`（高さ帯ごとの「モデルだけ／参照だけ」の幅 mm）。
3. 前回の結果を読む（画像。合わせて 6 枚まで）：`check/sheet_small.jpg`（`mkdir -p check` のあと AGENTS.md §5 の 1 行で `{{PREV}}/render/sheet_vs_ref.jpg` から作る。上段 p19、下段 モデル）、`{{PREV}}/overlay/front_overlay_small.jpg`・`side_overlay_small.jpg`・`back_overlay_small.jpg`（青＝モデルだけ、赤＝参照だけ）。必要なら `refs/small/` から 1〜2 枚。
4. 直す項目を 1 つ選ぶ：
   - ゲートに FAIL があれば、その項目を選ぶ。
   - 無ければ `skills/ORGANIC_RECIPES.md` §5（144〜149 行）に従い、参照と比べて部品の形の特徴（耳の付け根と垂れ方、頭と胴のつながり、腕・脚・尾の大きさと付き方）がいちばん違う所を選ぶ。画素の差の大きさだけで選ばない。
   - 部品の中心・寸法は spec の許容差（中心 ±5 mm、寸法 ±8%）の内側で変える。形（傾き・ふくらみ・つながり方）を変えてもよい。
   - 選んだ項目と理由を 1 行で PRODUCTION-LOG に書く。
5. その部品のスクリプトだけを直して `bin/bmcp exec` する（新しい計測スクリプトや判定スクリプトを書かない。作り直す時は古い部品を消して重複を残さない。鏡像の相手も同じだけ直す）。Blender は工程の始めに保存済みの `out/model.blend`（{{PREV}} で測った版と同じ）を開き直している。まず `bin/bmcp scene` で 9 部品があることを確かめてから直す。
6. `out/model.blend` に保存し、`bin/gate out/model.blend --out check/gate.json > check/gate.txt 2>&1; echo exit=$?`。直す前に PASS だった項目が FAIL になったら、直した部品を元の値に戻して保存し、ゲートを回し直す。
7. PRODUCTION-LOG.md に「自己点検 {{ROUND}}」（選んだ項目・理由・変えた値 前→後・ゲート結果）を追記し、AGENTS.md §8 の最後の 1 行だけを返して終える。
   - 直す所がもう無いと判断したら、何も変えず（保存もしない）、ログにそう書いて `NO_CHANGE` を返す。
