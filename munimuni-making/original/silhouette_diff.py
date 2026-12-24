#!/usr/bin/python3
"""参照とモデルの外形を、高さをそろえて重ねる。
usage: silhouette_diff.py <ref.png> <model.png> <out-prefix> [--axis-ref X] 
出力：<prefix>.png（灰＝両方、赤＝参照だけ＝モデルに足りない、青＝モデルだけ＝はみ出し）、<prefix>.md（高さ 5% ごとの左右端と幅の差、mm）
高さは足元から頭頂まで 240 mm として換算する。"""
import sys, numpy as np
from PIL import Image
H_MM = 240
def mask(p):
    a = np.asarray(Image.open(p).convert('RGB')).astype(int)
    m = (a.min(axis=2) < 245)
    ys, xs = np.nonzero(m); return m[ys.min():ys.max()+1, xs.min():xs.max()+1]
def fit(m, h):
    w = round(m.shape[1]*h/m.shape[0])
    return np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((w, h), Image.Resampling.LANCZOS)) > 127
r, mo = mask(sys.argv[1]), mask(sys.argv[2]); out = sys.argv[3]
h = 900; r, mo = fit(r, h), fit(mo, h)
W = max(r.shape[1], mo.shape[1]) + 40
def pad(m):
    c = np.zeros((h, W), bool); o = (W - m.shape[1])//2; c[:, o:o+m.shape[1]] = m; return c
r, mo = pad(r), pad(mo)
img = np.full((h, W, 3), 255, np.uint8)
img[r & mo] = (170, 170, 170); img[r & ~mo] = (220, 40, 40); img[~r & mo] = (40, 90, 220)
Image.fromarray(img).save(out + '.png')
mmpx = H_MM / h
L = [f'# 外形の差（{sys.argv[1].split("/")[-1]}）', '', '上からの % ・高さ mm（足元 0）・参照の左端/右端/幅・モデルの左端/右端/幅（mm、画像の左右）・差（モデル−参照）', '',
     '|上から%|Z mm|参照 左|参照 右|参照 幅|モデル 左|モデル 右|モデル 幅|左端の差|右端の差|幅の差|', '|'+'---:|'*11]
for k in range(0, 101, 5):
    y = min(h-1, round(k/100*(h-1)))
    def edges(m):
        xs = np.nonzero(m[y])[0]; return (xs.min(), xs.max()) if len(xs) else (None, None)
    (a0, a1), (b0, b1) = edges(r), edges(mo)
    if a0 is None or b0 is None: continue
    c = W/2
    f = lambda v: round((v - c)*mmpx, 1)
    L.append(f'|{k}|{round((h-1-y)*mmpx)}|{f(a0)}|{f(a1)}|{round((a1-a0)*mmpx,1)}|{f(b0)}|{f(b1)}|{round((b1-b0)*mmpx,1)}|{round((b0-a0)*mmpx,1)}|{round((b1-a1)*mmpx,1)}|{round(((b1-b0)-(a1-a0))*mmpx,1)}|')
iou = (r & mo).sum() / (r | mo).sum()
L += ['', f'IoU {iou:.3f}、参照だけ {(r&~mo).sum()*mmpx*mmpx:.0f} mm²、モデルだけ {(~r&mo).sum()*mmpx*mmpx:.0f} mm²']
open(out + '.md', 'w').write('\n'.join(L) + '\n'); print(L[-1])
