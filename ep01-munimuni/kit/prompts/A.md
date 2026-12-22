工程 A（造形）を実行してください。席：{{SEAT}}。作業フォルダ（WORKDIR）：{{WORKDIR}}（絶対パス）。
規則は AGENTS.md に従うこと。監督は見た目の指摘をしない。応答は短く、1 回に 1 つのことだけをする。

1. `spec/IMPL-SPEC.md` を読む（全 62 行）。数値の正本は spec.json だが、IMPL-SPEC の表で足りる。形の目安 `shape_hint` は次の 1 行で読む（spec.json の全文は読まない）：
   `python3 -c "import json;[print(p['name'],p.get('shape_hint','')) for p in json.load(open('spec/spec.json'))['parts']]"`
2. 参照画像 `refs/small/front.jpg`・`side.jpg`・`back.jpg`・`p19.jpg` の 4 枚を 1 回ずつ読み、形の雰囲気（頭と胴のつながり、垂れ耳、腕・脚・尾の付き方）を見る。寸法は測らない（数値は spec だけ）。
3. `skills/ORGANIC_RECIPES.md` の §1（5〜63 行）と §3（97〜129 行）と §4（131〜142 行）を読む。`skills/safety-and-env.md` を読む。ほかのスキルは困った時に該当ファイルだけ読む。
4. `mkdir -p scripts check` のあと、共通コード（§1・§3 の関数。最後の動作例の行は除く）を `scripts/lib.py` に写す。部品のスクリプトは次の順に、1 ファイル 1〜2 部品で書いて `bin/bmcp exec` する。各ファイルの先頭で `exec(open("{{WORKDIR}}/scripts/lib.py").read())`。
   - 各ファイルの最初に、そのファイルで作る部品の古い物体（同じ名前と `名前.001` など）を `bpy.data.objects.remove(o, do_unlink=True)` で消す（やり直しても重複を残さない）。
   1) `scripts/p1_body_head.py`：BODY と HEAD
   2) `scripts/p2_ears.py`：EAR_R・EAR_L　3) `scripts/p3_arms.py`：ARM_R・ARM_L
   4) `scripts/p4_legs.py`：LEG_R・LEG_L　5) `scripts/p5_tail_mat.py`：TAIL とマテリアル `MUNI_BODY`（全 9 部品に付ける）
   - 名前は表どおり（`ellipsoid("HEAD", ...)` のように prefix を付けない）。外接箱の中心・寸法は表の値に合わせる。_L は _R の X 鏡像。
   - 形は表の「形」列と `shape_hint` に合わせる（洋梨形の胴、下がふくらむ頭、傾いた平たい耳と腕、角の丸い円柱の脚など）。作り方（§1 の楕円体、§4 の頂点の変形、傾き、ほかの形からの作成）はあなたが選ぶ。
   - 傾ける部品（EAR・ARM）の表の寸法は傾けた後の外接箱。傾けたあとに `fit_bbox(ob, 表の寸法, 表の中心)` で合わせ直す。
   - 9 部品をそろえて保存することを先にする。ある部品の形の工夫が 2 回うまくいかなければ、その部品は楕円体のまま次へ進む。
   - 各ファイルの最後で、作った部品の評価後の中心と寸法、宿主との `gap_mm` を print し、`out/model.blend` に保存する。
5. 9 部品がそろったら `bin/gate out/model.blend --out check/gate.json > check/gate.txt 2>&1; echo exit=$?` を回し、AGENTS.md §2 の 1 行で FAIL の項目だけを見る。
6. FAIL があれば、その部品のスクリプトだけを直して exec → 保存 → ゲート、を 1 項目ずつ繰り返す。同じ項目が 2 回直しても FAIL なら BLOCKED の規則に従う。
7. 最後に `out/model.blend` に保存されていることを確かめ（Blender のシーンと保存ファイルを一致させる）、PRODUCTION-LOG.md に「工程 A」を追記し、AGENTS.md §8 の最後の 1 行だけを返して終える。
