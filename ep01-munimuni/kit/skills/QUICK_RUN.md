<!-- PACK:3d-quick-run -->
# 3D Modeling — Maker Quick Run (Low-Cost LLM Edition)

正本は `../SKILL.md` と `../../production/SKILL.md`、Blender MCP 操作は `../../blender-mcp-ops/SKILL.md`。このファイルは制作席が1コール内で迷わず機械ゲートを通過するための実行カード。

## 固定手順（順序固定）

1. **部品表とオーバーライドをテンプレートから作る**
   - 参照三面図があれば、部品表を書く前に次を1回実行し、`work/ref_measure.md` から寸法と位置を写す。画素計測の自作スクリプトは書かない。「要判断」は監督仕様の比率か丸めた値で決め、理由を1行書く。
     ```sh
     python3 <skills>/3d-modeling/tools/ref_measure.py --refs <参照フォルダ> \
       --front-height-mm <既知の正面高さ> --side-face right --top-front down --out work
     ```
     左向きは `--side-face left`、正面が上なら `--top-front up`。既知の縮尺は `--px-per-mm`、色指定は `--regions regions.json`。
   - `PARTS-LIST.md` と `contract_overrides.json` を案件フォルダへコピーし、実対象に合わせて書き換える。
   - 手順1・2の入力書式と修正方法は [CONTRACT_CARD.md](CONTRACT_CARD.md) を参照する。
   - 各部品は `## P-NN 名称` に `- 寸法:` / `- 位置:` / `- 接続:` と機能5項目（働き／接続／動き／経路／形の理由）を書く。
2. **契約生成ゲートを通す（着手前提）**
   ```sh
   python3 <skills>/3d-modeling/tools/build_contract.py PARTS-LIST.md \
     --overrides contract_overrides.json --out contract.lock.json
   ```
   - **exit 0 かつ `startable: true` になるまで造形に入らない。**
   - exit 2（`undefined` あり）が出たら、曖昧な寸法候補や未消化の override を直して再実行する。
3. **Blender MCP で造形する**
   - `../../blender-mcp-ops/SKILL.md` の絶対規則に従う（`read_factory_settings()` 禁止、絶対パス、マイルストーン保存）。
   - 楕円体で組む丸い部品の造形・レビュー修正は [ORGANIC_RECIPES.md](ORGANIC_RECIPES.md) を使う。
   - 「作ったのに見えない」ときは寸法変更の前にレイテスト／断面で埋没やブーリアン蓋フェースを実体確認する。
4. **機械照合チェッカーで受理を取る**
   ```sh
   python3 <skills>/3d-modeling/tools/check_reconcile.py \
     --contract contract.lock.json --maker-table maker_table.json \
     --bbox bbox.json --connections connections.json --cycle 1 \
     --out acceptance.json
   ```
   - `bbox.json`（部品別寸法・座標）、`connections.json`（接続・間隙実測）、`maker_table.json`（制作者照合表）の数値はエクスポート直前の実メッシュ実測値のみ転記する（予測値・過去値の流用禁止）。
5. **視覚証拠を揃えて独立検品へ渡す**
   - 正投影三面図（正面／側面／上面）＋継ぎ目近景（白い被写体は低露出セット併出）＋組み立て状態・実物スケール。
   - 形の照合は `../tools/ref_overlay.py`（全体の輪郭の IoU）。参照が色で塗り分けられている題材は `compare --regions regions.json --baseline <前の版の overlay_report.json>` で領域ごとの IoU も取り、前の版より下がらないことと目視で判定する（全体の数字だけで合格にしない）。
   - 比較シートは `../annex_presentation.md` の形式で作り、目視判定は必ず非制作者の検品席へ渡す。

## 逃避路と停止規則

- **同一のエラー・述語失敗が 2 回続いたら停止**：推測で値を埋めたり期待値を緩めたりせず、「不能（該当キー・実測値・エラー内容）」を記録して上位席へ返す。
- **残り予算が 2 手になったら**：新規操作を止め、現在状態の保存と `done`（未達項目つき）の出力のみを行う。
<!-- /PACK:3d-quick-run -->
