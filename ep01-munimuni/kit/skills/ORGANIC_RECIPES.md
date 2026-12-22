# 丸い部品の造形・修正カード

対象は、楕円体を基本に組む有機的な形（キャラクター、ぬいぐるみ、丸みのある製品など）。Blender 5.3、1 シーン単位 = 1 mm、X 左右・−Y 正面・+Z 上。共通コードと必要な節を順に `.py` に写し、`bmcp exec /絶対パス/recipe.py`。既存の部品を使うなら共通コード末尾を `body = bpy.data.objects["BODY"]` などに替える。このカードは作り方と直し方の道具であり、題材ごとの形（どの部品がどんな輪郭か）は案件の監督仕様と参照から決める。コード中の数値と部品名は動作確認用の例。

## 1. 楕円体と評価済み BBox（共通コード）

`fit_bbox` は正の XYZ 寸法を持つ、親・制約のない単一ユーザーのメッシュ（Subdivision まで）用。回転後もワールド XYZ に合わせられる。中心は評価済み BBox の中点。接合後に寸法や中心を変えたら隙間を再確認する。部品の寸法は正面だけで決めず、側面・上面の参照で 3 軸を確かめる（正面で丸い塊が、側面では前後に短いことも長いこともある）。

```python
import bpy, bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

prefix = globals().get("prefix", "Organic_")
def evaluated(ob):
    return ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
def world_points(ev):
    return [ev.matrix_world @ v.co for v in ev.data.vertices]
def bbox(ob):
    pts = world_points(evaluated(ob))
    return tuple(Vector([extreme(p[i] for p in pts) for i in range(3)])
                 for extreme in (min, max))

def fit_bbox(ob, size, center, tol=0.01):
    size, center = Vector(size), Vector(center)
    for _ in range(3):
        lo, hi = bbox(ob)
        span, mid = hi - lo, (lo + hi) / 2
        if max((span - size).length, (mid - center).length) <= tol:
            return span, mid
        scale = Matrix.Diagonal(Vector([size[i] / span[i] for i in range(3)] + [1]))
        world = ob.matrix_world.copy()
        ob.data.transform(world.inverted() @ Matrix.Translation(mid)
                          @ scale @ Matrix.Translation(-mid) @ world)
        ob.location += center - mid
        ob.data.update()
        bpy.context.view_layer.update()
    raise RuntimeError(f"{ob.name}: BBox が目標に収束しない {bbox(ob)}")

def mesh_object(name):
    ob = bpy.data.objects.new(name, bpy.data.meshes.new(name))
    bpy.context.collection.objects.link(ob)
    return ob

def ellipsoid(name, size, center, deform=None):
    ob = mesh_object(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1)
    bm.to_mesh(ob.data)
    bm.free()
    if deform:
        deform(ob)
    ob.data.transform(Matrix.Diagonal(Vector([d / 2 for d in size] + [1])))
    ob.location = center
    sub = ob.modifiers.new("Subdivision", 'SUBSURF')
    sub.levels = sub.render_levels = 2
    for face in ob.data.polygons:
        face.use_smooth = True
    bpy.context.view_layer.update()
    fit_bbox(ob, size, center)
    return ob
body = ellipsoid(prefix + "Body", (140, 120, 160), (0, 0, 80))
```

## 2. 宿主の表面に沿う帯・模様

帯・模様・色の切り替えは、宿主の評価済み表面を写して作り、別の立体（トーラス、半分埋めた楕円体など）を重ねて代用しない。重ねた立体は、宿主の曲面から出る部分だけが見え、細い輪や欠けた形に見える。帯は表面を写してワールド法線に沿って少し浮かせ、上下で切る。帯が覆う範囲（上下端）は参照の色の境界から決める。厚み不要なら宿主面の色分けにもできる。閉じた輪郭の模様は、面を写して輪郭で切ると境界が折れて抜けるので、輪郭内の極座標格子の各点から正面へ `tree.ray_cast` して宿主表面の当たり点を取り、法線方向へ浮かせた点で面を張る（Subdivision は付けない）。輪郭が非対称な模様は、格子の半径を角度に応じて伸縮して作る。模様の上に載る小部品は、模様の表面に当てて置く。浮かせ幅ははみ出し許容値より小さくする。数 mm の浮かせ幅を撮るときは、カメラの `clip_start` を被写体の手前まで上げる（既定 0.1 のまま 1 m 以上離すと奥行の分解能が粗くなり、模様と下地がちらつく）。はみ出しは、正面・側面・上面それぞれ同じ固定カメラで宿主単体と帯付きの正投影マスクを重ね、宿主の輪郭から外に出た最遠画素までの距離に `ortho_scale / 画像幅` を掛けて mm で記録する。

```python
def surface_band(name, host, z_lo, z_hi, lift, material):
    ev = evaluated(host)
    bm = bmesh.new()
    bm.from_mesh(ev.data)
    bm.transform(ev.matrix_world)
    bm.normal_update()
    for v in bm.verts:
        v.co += lift * v.normal
    for z, remove_below in ((z_lo, True), (z_hi, False)):
        bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces],
                              dist=0.00001, plane_co=(0, 0, z), plane_no=(0, 0, 1),
                              clear_inner=remove_below, clear_outer=not remove_below)
    band = mesh_object(name)
    bm.to_mesh(band.data)
    bm.free()
    band.data.materials.append(material)
    for face in band.data.polygons:
        face.material_index = 0
        face.use_smooth = True
    return band
ink = bpy.data.materials.new(prefix + "Ink")
ink.diffuse_color = (0.025, 0.025, 0.025, 1)
ink.use_nodes = True
ink.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = ink.diffuse_color
band = surface_band(prefix + "Band", body, 94, 134, 0.5, ink)
```

## 3. 突き出す部品の接合

腕・脚・耳・取っ手のように宿主から突き出す部品は、継ぎ目の狙い位置 `near` に最も近い宿主の表面を取り、部品のローカル +Z 端を宿主へ傾けて法線の内側に沈める。差し込み代は契約を優先する。試作では接合部の厚みの 1 割程度から始め、内外判定・継ぎ目の見え方で調整する。部品の軸と接点の法線が鈍角になる置き方（宿主に沿って垂れる部品など）でも同じ式で沈むので、角度では弾かず `gap_mm` と目視で判定する。`gap_mm` は BVH の面交差で 0、離れていれば両側の頂点→相手表面の最短値（メッシュ上の近似で、辺同士の最近接は上振れしうる）。0 は 1 点で触れているだけでも出る。傾けた部品は端だけが触れて残りが離れて見えることがあるので、0 だけで接合を決めず、正面と側面で継ぎ目の長さと隙間の見え方を確かめる。

```python
def surface(ob):
    ev = evaluated(ob)
    pts = world_points(ev)
    return BVHTree.FromPolygons(pts, [tuple(p.vertices) for p in ev.data.polygons]), pts

def gap_mm(a, b):
    ta, pa = surface(a)
    tb, pb = surface(b)
    if ta.overlap(tb):
        return 0.0
    return min(tree.find_nearest(p)[3] for tree, pts in ((ta, pb), (tb, pa)) for p in pts)

def attach_tip(part, host, near, axis, depth):
    tree, _ = surface(host)
    contact, normal, _, _ = tree.find_nearest(Vector(near))
    axis = Vector(axis).normalized()
    if depth <= 0:
        raise ValueError("正の差し込み代を指定する")
    part.rotation_mode = 'QUATERNION'
    part.rotation_quaternion = axis.to_track_quat('Z', 'Y')
    bpy.context.view_layer.update()
    tip = max(world_points(evaluated(part)), key=axis.dot)
    part.location += contact - depth * normal - tip
    bpy.context.view_layer.update()
arm = ellipsoid(prefix + "Arm", (38, 40, 84), (100, 0, 60))
attach_tip(arm, body, (64, 0, 116), (-0.65, 0, 1), 4)
print("gap_mm", gap_mm(arm, body))
```

## 4. 前後・上下で非対称な形

楕円体から外れる形は、単位球の頂点を変形してから Subdivision と BBox 補正を行う（例：顔の下部のように、−Z 側の −Y を前へ出す）。片側だけを縮める変形は BBox 補正で元の楕円に戻され、別方向の絞りを重ねると尖ったくさび形になる。片側を細くしたいときは、変形ではなく寸法と中心で決める。正面が角の丸い四角など、球から外れる輪郭は、Z ごとの目標半幅（参照から測る）と球の半幅の比を X と Y に掛けて寄せる。比をそのまま掛けると箱形になるので、球との中間（倍率 = 1 + 0.5 ×（比 − 1））から始める。目標の幅は、本体から突き出す部品を除いて測る。上に載る部品は下の部品から浮かせず、接する面を少しめり込ませる。

```python
def shape_head(ob, lower=0.20):
    for v in ob.data.vertices:
        x, y, z = v.co
        if y < 0:
            v.co = (x, y * (1 + lower * max(-z, 0)), z)
head = ellipsoid(prefix + "Head", (160, 130, 104), (0, -7, 198), shape_head)
```

## 5. 指摘・自己点検を 1 項目ずつ直す

1. 指摘と既存の `overlay_report.json`・該当の `*_overlay_small.jpg`・BBox を見る。青はモデルだけ、赤は参照だけ。新しい計測スクリプトを書く前に、この結果から直す部品とパラメーターを決める。自分で直す項目を選ぶときは、画素の差の大きさだけで選ばない。参照と見比べて、部品の形の特徴（帯や模様が覆う範囲、輪郭の形、部品どうしの接し方）が違う所を先に挙げる。
2. 該当部品の生成コードだけを修正し `bmcp exec`。作り直す場合は対象の旧部品を置き換え、重複を残さない。造形の方法を替えるときは、このカードの該当節の作り方に寄せる。契約値を変える場合は部品表と overrides を更新し、先に `build_contract.py` の exit 0 と `startable: true` を確認する。
3. 案件の `bmcp exec /絶対パス/measure_bbox.py` と `ref_overlay.py capture --out /絶対パス/版別出力` → `compare --capture /絶対パス/版別出力 --refs /絶対パス/参照 --out /絶対パス/版別出力` を回す。`GATE=…` と `overlay_report.json` の各面 IoU・該当画像を確認する。塗り分けのある題材は `compare` に `--regions` と `--baseline`（前の版の報告）を付け、領域ごとの IoU と `<view>_regions_small.jpg` で直す部品を決める。IoU を上げるために、参照に見える形の特徴を崩さない（帯を細くする、部品を縮めるなど）。数値が上がっても見た目が参照から離れる変更は採らない。
4. 部品名・変更値・寸法と中心・IoU の前後・残る指摘を制作ログに記録する。検査スクリプトの判定（対象・閾値・例外）は制作者が緩めない。例外が要るときは理由を記録して監督の確認を受ける。1 応答では長い分析を挟まず修正と実測まで行う。同じ失敗が 2 回続いたら QUICK_RUN の停止規則に従う。
