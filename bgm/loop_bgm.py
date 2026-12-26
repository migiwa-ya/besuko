"""曲の一部を繰り返して、動画の長さに合わせる。つなぎ目は20ミリ秒だけ重ねる。
使い方： python loop_bgm.py 曲.flac 10.8 20.4 600 出力.wav
        （曲の頭から始め、20.4秒まで来たら10.8秒へ戻る。全部で600秒）
2つの時刻は、同じ拍の位置で、音がよく似た所を選ぶ。拍の数がちょうどになる長さにする。
  例： 100 BPM は1拍0.6秒なので、16拍ぶんは9.6秒
要る物： pip install numpy soundfile
"""
import sys
import numpy as np
import soundfile as sf

src, start, end, total, out = sys.argv[1], *map(float, sys.argv[2:5]), sys.argv[5]
x, sr = sf.read(src, always_2d=True)
a, z, need, fade = (int(round(v * sr)) for v in (start, end, total, .02))
assert fade <= a < z <= len(x), "2つの時刻は、0.02秒より後ろで、曲の中に収める"

up = np.linspace(0, 1, fade)[:, None]
part = x[a:z].copy()                                       # 繰り返す部分
part[-fade:] = part[-fade:] * (1 - up) + x[a - fade:a] * up  # 終わりを、戻り先の直前の音へ溶かす
rest = max(0, need - a)
y = np.concatenate([x[:a], np.tile(part, (rest // len(part) + 1, 1))])[:need]

tail = min(len(y), int(2 * sr))                            # 最後の2秒で消す
y[-tail:] *= np.linspace(1, 0, tail)[:, None]
sf.write(out, y, sr)
print(f"{len(y) / sr:.1f} 秒")
