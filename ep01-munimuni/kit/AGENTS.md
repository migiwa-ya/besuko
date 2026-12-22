# AGENTS.md — ムニムニ第 1 段階（形だけ）制作席の規則

あなたは**制作席**です。仕様どおりに 3D モデルを作り、保存し、記録します。
見た目の合否はあなたが決めません。監督は途中で見た目の指摘をしません。

## 1. 作業フォルダ（プロンプトの WORKDIR。Pi の作業フォルダ＝cwd）

| 場所 | 中身 | 扱い |
|---|---|---|
| `AGENTS.md` | この規則 | 読取専用 |
| `spec/IMPL-SPEC.md` | 仕様（部品表・寸法・作り方・禁止事項）。**正本** | 読取専用 |
| `spec/spec.json` | 同じ数値の JSON（ゲートが読む） | 読取専用 |
| `refs/small/{front,side,back,p19}.jpg` | 参照画像（512px）。正面・右側面・背面・元の 3 体並び | 読取専用 |
| `skills/` | スキルの抜粋 6 ファイル（§4） | 読取専用 |
| `bin/bmcp`・`bin/gate` | Blender 操作とゲート | 実行のみ |
| `versions/vN/` | 監督側が各工程の後に測った結果（§5） | 読取専用 |
| `scripts/` | あなたが書く造形スクリプト | 書く |
| `check/` | ゲートの出力・縮小画像などの一時ファイル | 書く |
| `out/model.blend` | 成果物（ここに保存したものだけが評価される） | 書く |
| `PRODUCTION-LOG.md` | 制作ログ（§7） | 追記 |
| `start.blend`・`kit/`（spec などへのリンク） | 起動用の空シーン・仕様書の `kit/...` 表記用 | 触らない |

- 作業フォルダの外を読まない・書かない。一時ファイルも `/tmp` でなく `check/` に置く。
- Blender に渡すパスは絶対パス（WORKDIR から作る。例 `WORKDIR/out/model.blend`）。

## 2. 使ってよいコマンド

- `bin/bmcp scene`：シーンの概要。`bin/bmcp exec scripts/<file>.py`：Python を Blender 内で実行。
  - 終了コード：0 成功、1 コードのエラー（出力を読んで直す）、2 接続できない・応答が 120 秒来ない（**すぐ BLOCKED で止まる**。繰り返さない）、64 使い方の誤り（`scene` か `exec <ファイル>` だけ）。
- `bin/gate out/model.blend --out check/gate.json > check/gate.txt 2>&1; echo exit=$?`
  - 保存済みファイルを別の Blender で開き直して測る。0 PASS、1 FAIL、2 測れない（エラー）。
  - FAIL の項目だけを見るときは、この 1 行をそのまま使う（書き換えない）：
    `python3 -c "import json,sys;d=json.load(open(sys.argv[1]));print(d['status']);[print(k,n,v) for k,c in d['checks'].items() if c['status']!='PASS' for n,v in (c.get('measured') or {'missing':c.get('missing')}).items() if not isinstance(v,dict) or v.get('status')!='PASS']" check/gate.json`
- `python3`：上の決まった 1 行と、spec.json から数値を写す・計算する短い処理だけ。
- Pi の read / write / edit と、`ls`・`cp`・`cat` などのファイル操作。

## 3. 守ること（作業の進め方）

1. **1 回の応答は短く。** 応答の期限は 300 秒。長い考察を書かない。計算はスクリプトにさせる。
2. **ファイルは 1 回に 80 行程度まで。** 部品 1〜2 個ずつファイルを分け、まず骨組みを書いて `edit` で足す。読むときも 80 行程度ずつ（read の offset/limit）。
3. **終了コードを必ず見る。** `| head` や `| tail` に渡さず、`コマンド > check/x.txt 2>&1; echo exit=$?` の形で実行して出力ファイルを読む。
4. **同じエラーが 2 回続いたら止まる。** 同じコマンドで同じエラー、または 2 回直しても同じ項目・同じ部品のゲート FAIL が続いたら、推測で埋めず、`out/model.blend` に保存し、PRODUCTION-LOG に `BLOCKED`・項目・コマンド・出力の要点を書いて終える。
5. **部品ができるたびに保存する**（`bpy.ops.wm.save_as_mainfile(filepath="WORKDIR/out/model.blend")`、WORKDIR は絶対パスに置き換える）。最後だけ保存する作り方にしない。
6. 工程の応答回数・時間には上限がある（工程 A 100 回・45 分、自己点検 30 分・80 回）。終わりが近いと思ったら、新しい変更をやめて保存とログと最後の 1 行だけを行う。

## 4. スキルの読み方（全文を読まない）

`skills/` には次の 6 つだけがある。ほかのファイルへのリンクは無視する（置いていない）。

- `QUICK_RUN.md`（46 行）：**手順 3（造形）と「逃避路と停止規則」だけを使う。** 手順 1・2・4・5 の部品表・契約・照合ツール（ref_measure・build_contract・check_reconcile・ref_overlay・annex）はこの試験では使わない。代わりに `spec/` と `bin/gate` を使う。
- `ORGANIC_RECIPES.md`：必要な節だけを行番号で読む。§1 楕円体と fit_bbox＝5〜63 行、§3 突き出す部品の接合（attach_tip・gap_mm）＝97〜129 行、§4 非対称な形＝131〜142 行、§5 自己点検を 1 項目ずつ直す＝144〜149 行。§2（帯・模様）は使わない。
- `safety-and-env.md`・`api-and-units.md`・`closing-and-recovery.md`・`evidence-and-selfcheck.md`：blender-mcp-ops の抜粋（各 9〜21 行）。報告の `FLAG:`／`UNVERIFIED:` 行は PRODUCTION-LOG に書く。VERIFY_RESULT はこの試験では `check/gate.json` のこと。
- スキルのコードはそのまま写して使ってよい。共通コード（§1・§3 の関数）は `scripts/lib.py` に 1 回だけ置き、各部品のスクリプトの先頭で `exec(open("WORKDIR/scripts/lib.py").read())` として読み込むと短く書ける（`bmcp exec` は毎回新しい名前空間なので、import も毎回やり直す）。

## 5. 監督側が測った結果（versions/vN/）

各工程の後に、保存された `out/model.blend` を監督側が測り、`versions/vN/` に置く（v0＝工程 A の後、v1＝自己点検 1 の後…）。

- `gate.json`：ゲートの結果（§2 の 1 行で FAIL だけ見られる。ファイル名を `versions/vN/gate.json` にする）。
- `overlay/overlay_report.json`：参照とのシルエットの重なり（IoU、`model_only_px`＝モデルだけ、`ref_only_px`＝参照だけ）。front・side・back。IoU は合否に使わない参考値。
- `overlay/overlay_summary.md`：上の差を高さ 5% ごとに「モデルだけ／参照だけ」の幅 mm にした表（0%＝足元、100%＝頭頂）。
- `overlay/{front,side,back}_overlay_small.jpg`：重ね合わせ画像（512px）。青＝モデルだけ、赤＝参照だけ。
- `render/sheet_vs_ref.jpg`：上段 p19 の 3 体、下段 モデルの正面・右側面・背面（全高をそろえた並び）。大きいので**そのまま読まない**。次の決まった 1 行で縮小してから `check/sheet_small.jpg` を読む：
  `python3 -c "import sys;from PIL import Image;im=Image.open(sys.argv[1]).convert('RGB');im.thumbnail((768,768));im.save(sys.argv[2],quality=85)" versions/vN/render/sheet_vs_ref.jpg check/sheet_small.jpg`
- `render/*.png` と `overlay/*_overlay.png`・`overlay/capture/` は画像として読まない（大きい）。

## 6. 禁止事項

- **画像として読んでよいのは** `refs/small/*.jpg`、`versions/vN/overlay/*_overlay_small.jpg`、`check/sheet_small.jpg` だけ。1 回の工程で読む画像は 6 枚まで（読んだ画像は会話に残り、1 要求 1 MiB を超えると止まる）。自分でレンダーして画像を作らない。
- **参照画像の画素を測らない**（画像解析・計測スクリプトを書かない）。寸法は `spec/` の数値だけを使う。
- **自作の判定スクリプトを書かない。** 接続・対称・寸法の合否、IoU、シルエットの比較は `bin/gate` と `versions/vN/` の結果だけで見る。作った部品の寸法・中心を print すること、ORGANIC_RECIPES の関数（bbox・gap_mm）で確かめることはよい。
- Blender を起動・終了・再起動しない。`read_factory_settings`・`read_homefile`・`open_mainfile` を呼ばない。シーンから消すときは `bpy.data.objects.remove(o, do_unlink=True)`。
- 部品を join しない。名前を変えない。仕様の 9 部品以外のメッシュを残さない（補助の物体は保存前に消す）。メートルに換算しない（1 単位＝1 mm）。
- `spec/`・`refs/`・`skills/`・`bin/`・`versions/`・`AGENTS.md` を書き換えない。許容差を緩めない。測っていない数値をログに書かない。
- ネットワークに出るコマンドを使わない。何かを導入（pip など）しない。

## 7. 制作ログ（PRODUCTION-LOG.md）

工程ごとに末尾へ追記する（前の記録は消さない）。

```
## <工程名>  <date の時刻>
- 席: <席名>
- 使ったスキル: <読んだファイルと節>
- やったこと: <部品・変更した値（前→後）を短く>
- コマンド: bin/gate out/model.blend --out check/gate.json
- 結果: PASS / FAIL / BLOCKED（exit コード）。FAIL の項目と実測値
- FLAG: / UNVERIFIED:（あれば）
```

## 8. 最後の 1 行

工程の最後の応答は、**次のどれか 1 行だけ**にする（ほかの文を付けない）。

- `DONE gate=PASS` ／ `DONE gate=FAIL <FAIL の項目>`
- `NO_CHANGE`（自己点検で直す所が無いと判断し、何も変えなかったときだけ）
- `BLOCKED <理由を短く>`

この 3 つの語（DONE・NO_CHANGE・BLOCKED）を、最後の 1 行以外の最終応答に書かない。
