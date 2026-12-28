#!/usr/bin/env python3
"""部品に分けた絵を動かす、最小の見本。

  python3 puppet.py sample           # 見本のキャラクターの部品を parts/ に描く
  python3 puppet.py render out.gif   # 動かして書き出す（.gif か、連番PNGのフォルダ）
  python3 puppet.py render out --wav voice.wav   # 声の大きさで口を開く

要る物: Python 3.10以降、numpy、opencv-python-headless、pillow
自分の絵で試す: parts/ の同じ名前のPNGを差し替え、parts/rig.json の位置を合わせる。
"""
import argparse, json, wave
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PARTS = HERE / "parts"
FPS, SECONDS = 24, 4
GRID = 8                       # 網の点の間隔（ピクセル）


# ---------- 1 重ねる ----------
def load(name):
    """透明なPNGを読む。色に不透明度を掛けておくと、縁が黒ずまない。"""
    a = np.asarray(Image.open(PARTS / f"{name}.png").convert("RGBA"), np.float32) / 255
    a = a.copy()
    a[..., :3] *= a[..., 3:]
    return a


def over(below, above):
    """下の絵に、上の絵を重ねる。"""
    return above + below * (1 - above[..., 3:])


# ---------- 2 網で曲げる ----------
def warp(img, move):
    """網の点ごとに動かす量を決め、間は補間して絵を曲げる。

    move(x, y) は、その点が動く量 (dx, dy) を返す。動きが小さく、なめらかな時の近似。
    """
    h, w = img.shape[:2]
    gx, gy = np.meshgrid(np.arange(0, w + GRID, GRID, np.float32), np.arange(0, h + GRID, GRID, np.float32))
    dx, dy = (np.broadcast_to(np.asarray(v, np.float32), gx.shape) for v in move(gx, gy))
    scale = np.float32([[GRID, 0, 0], [0, GRID, 0]])
    full = lambda v: cv2.warpAffine(np.ascontiguousarray(v), scale, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    x, y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return cv2.remap(img, x - full(dx), y - full(dy), cv2.INTER_LINEAR)


def weight(y, root, tip):
    """ウェイト。付け根は0、毛先は1。間はなめらかにつなぐ。"""
    u = np.clip((y - root) / (tip - root), 0, 1)
    return u * u * (3 - 2 * u)


def turn(center, degrees):
    """1点を軸に回す動き。頭のように、形を変えたくない部品に使う。"""
    r = np.deg2rad(degrees)

    def move(x, y):
        dx, dy = x - center[0], y - center[1]
        return dx * np.cos(r) - dy * np.sin(r) - dx, dx * np.sin(r) + dy * np.cos(r) - dy
    return move


def add(*moves):
    return lambda x, y: tuple(sum(v) for v in zip(*(m(x, y) for m in moves)))


# ---------- 3 ばねで遅らせる ----------
def spring(target, speed, damping):
    """元の動きを、ばねで追いかけさせる。戻り値は、元の動きからの遅れ。

    speed は1秒に揺れる回数、damping は減衰（0に近いほど長く揺れ、1で揺れ戻しがなくなる）。
    """
    steps, dt = 4, 1 / FPS / 4
    k = 2 * np.pi * speed
    pos, vel, lag = target[0], 0.0, []
    for goal in target:
        for _ in range(steps):
            vel += (k * k * (goal - pos) - 2 * damping * k * vel) * dt
            pos += vel * dt
        lag.append(pos - goal)
    return np.array(lag)


# ---------- 4 瞳を隠す ----------
def eye(white, iris, look, openness, top, bottom):
    """白目の形の内側だけに、瞳を描く。まばたきは、上のまぶたの線を下げる。"""
    moved = warp(iris, lambda x, y: (look, 0))
    face = over(white, moved * white[..., 3:])          # 白目の外は隠れる
    y = np.arange(white.shape[0], dtype=np.float32)[:, None, None]
    tall = (bottom - top) * (1 - openness)
    lid, low = top + tall * 0.7, bottom - tall * 0.3       # 閉じると、上から7割の所で合わさる
    inside = np.clip(y - lid + 0.5, 0, 1) * np.clip(low - y + 0.5, 0, 1)
    lash = np.clip(3 - np.abs(y - lid), 0, 1) * white[..., 3:]
    ink = np.concatenate([np.broadcast_to(np.float32([0.21, 0.19, 0.24]), white.shape[:2] + (3,)) * lash, lash], 2)
    return over(face * inside, ink)


# ---------- 5 声で口を開く ----------
def loudness(path, frames):
    """1コマごとに40ミリ秒の声を切り出し、RMS（2乗の平均の平方根）で大きさを測る。"""
    with wave.open(str(path)) as f:
        if f.getsampwidth() != 2:
            raise SystemExit("16ビットのWAVにしてください")
        rate, ch = f.getframerate(), f.getnchannels()
        a = np.frombuffer(f.readframes(f.getnframes()), np.int16).reshape(-1, ch)[:, 0] / 32768
    half, out = rate // 50, []
    for i in range(frames):
        c = int(i / FPS * rate)
        s = a[max(0, c - half):c + half]
        out.append(np.sqrt((s ** 2).mean()) if len(s) else 0.0)
    out = np.array(out)
    loud = out[out > 0.01]
    return np.clip(out / np.percentile(loud, 90), 0, 1) if len(loud) else out * 0


# ---------- 動かす ----------
def render(out, wav=None):
    rig = json.loads((PARTS / "rig.json").read_text(encoding="utf-8"))
    p = {n: load(n) for n in ("back_hair", "body", "head", "eye_white", "eye_iris", "mouth", "front_hair")}
    n = FPS * SECONDS
    if wav:
        with wave.open(str(wav)) as f:
            n = int(np.ceil(f.getnframes() / f.getframerate() * FPS))
    t = np.arange(n) / FPS
    tilt = 7 * np.sin(2 * np.pi * t / 2) * (np.sin(2 * np.pi * t / 4) > 0)   # 前半は首を傾け、後半は止まる
    look = 9 * np.sin(2 * np.pi * t / 4)
    blink = np.min([np.clip(abs(t - b) / 0.12, 0, 1) for b in np.arange(1.2, t[-1] + 3, 2.6)], axis=0)
    mouth = loudness(wav, n) if wav else np.clip(np.sin(2 * np.pi * 3 * t), 0, 1) * (t % 4 > 2)
    front = spring(tilt, speed=1.4, damping=0.16)
    back = spring(tilt, speed=1.0, damping=0.12)
    neck, top, bottom = rig["neck"], rig["eye_top"], rig["eye_bottom"]
    mx, my = rig["mouth"]

    def hair(lag, root, tip):
        return lambda x, y: (-lag * 3.0 * weight(y, root, tip), 0)

    frames = []
    for i in range(n):
        nod = turn(neck, tilt[i])
        # 顔は、頭と同じ動きをする物を先に1枚に重ねてから回す
        face = over(p["head"], eye(p["eye_white"], p["eye_iris"], look[i], blink[i], top, bottom))
        opened = 0.15 + 0.85 * mouth[i]
        m = cv2.warpAffine(p["mouth"], np.float32([[1, 0, 0], [0, opened, my * (1 - opened)]]), face.shape[1::-1])
        face = over(face, m)
        img = warp(p["back_hair"], add(nod, hair(back[i], *rig["back_hair"])))
        img = over(img, p["body"])
        img = over(img, warp(face, nod))
        img = over(img, warp(p["front_hair"], add(nod, hair(front[i], *rig["front_hair"]))))
        a = img[..., 3:]
        frames.append((np.clip(np.concatenate([img[..., :3] / np.maximum(a, 1e-4), a], 2), 0, 1) * 255).round().astype(np.uint8))
    out = Path(out)
    if out.suffix.lower() == ".gif":
        flat = []
        for f in frames[::2]:                             # GIFは1秒12コマにして軽くする
            bg = Image.new("RGBA", (f.shape[1], f.shape[0]), (238, 237, 233, 255))
            flat.append(Image.alpha_composite(bg, Image.fromarray(f)).convert("RGB"))
        flat[0].save(out, save_all=True, append_images=flat[1:], duration=round(2000 / FPS), loop=0)
    else:
        out.mkdir(parents=True, exist_ok=True)
        for i, f in enumerate(frames):
            Image.fromarray(f).save(out / f"{i:04d}.png")
    print(f"{n}コマを書き出しました: {out}")
    return frames


# ---------- 見本の部品 ----------
def sample():
    """丸と四角だけの、見本のキャラクター。隠れる所（前髪の下の顔、首の下）も描いてある。"""
    W, H, S = 480, 560, 3
    PARTS.mkdir(exist_ok=True)

    def save(name, draw):
        im = Image.new("RGBA", (W * S, H * S))
        draw(ImageDraw.Draw(im), lambda *v: [k * S for k in v])
        im.resize((W, H), Image.LANCZOS).save(PARTS / f"{name}.png")

    line, hair_c, skin = (54, 48, 60, 255), (226, 138, 92, 255), (255, 226, 205, 255)
    w = 4 * S

    def body(d, k):
        d.rounded_rectangle(k(205, 360, 275, 460), 12 * S, skin, line, w)
        d.rounded_rectangle(k(130, 420, 350, 620), 60 * S, (72, 146, 150, 255), line, w)

    def front(d, k):
        arc = [(240 + 122 * np.cos(q), 214 - 122 * np.sin(q)) for q in np.linspace(np.pi, 0, 60)]
        zig = [(338, 276), (314, 216), (290, 264), (266, 216), (240, 268), (214, 216), (190, 264), (166, 216), (142, 276)]
        pts = [v for xy in arc + zig for v in k(*xy)]
        d.polygon(pts, hair_c)
        d.line(pts + pts[:4], line, w, joint="curve")

    def both(shape, fill, edge=None):
        return lambda d, k: [d.ellipse(k(cx + shape[0], shape[1], cx + shape[2], shape[3]), fill, edge, w if edge else 0) for cx in (190, 290)]

    save("back_hair", lambda d, k: d.rounded_rectangle(k(100, 110, 380, 470), 120 * S, (196, 108, 70, 255), line, w))
    save("body", body)
    save("head", lambda d, k: d.ellipse(k(128, 120, 352, 400), skin, line, w))
    save("eye_white", both((-24, 268, 24, 324), (255, 255, 255, 255), line))
    save("eye_iris", both((-14, 274, 14, 318), (58, 104, 122, 255)))
    save("mouth", lambda d, k: d.ellipse(k(222, 344, 258, 374), (178, 74, 78, 255), line, 3 * S))
    save("front_hair", front)
    rig = {"neck": [240, 400], "eye_top": 266, "eye_bottom": 326, "mouth": [240, 344],
           "front_hair": [205, 276], "back_hair": [220, 470]}
    (PARTS / "rig.json").write_text(json.dumps(rig, indent=2) + "\n", encoding="utf-8")
    print(f"見本の部品を描きました: {PARTS}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("sample")
    r = sub.add_parser("render")
    r.add_argument("out")
    r.add_argument("--wav")
    a = ap.parse_args()
    if a.cmd == "sample":
        sample()
    else:
        if not (PARTS / "rig.json").is_file():
            sample()
        render(a.out, a.wav)


if __name__ == "__main__":
    main()
