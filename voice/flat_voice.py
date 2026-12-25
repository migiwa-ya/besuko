"""Koyori-TTS の声の、高さの上がり下がりだけを弱める。
使い方： python flat_voice.py "読ませる文" 出力.wav [k] [基準の高さHz]
k は 1 で元の抑揚、0 で上がり下がりなし。基準の高さを省くと、その文の元の高さのまま。
動作確認： koyori-tts 2.0.1（Python 3.12、CPU）。中の関数 _smooth_f0 に足すので、ほかの版では動かないことがある。
"""
import sys
import numpy as np
import koyori_tts

text, out = sys.argv[1], sys.argv[2]
k = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
base = float(sys.argv[4]) if len(sys.argv) > 4 else None

original = koyori_tts._smooth_f0          # AIが数値を出した直後、波にする前に呼ばれる


def flatten(controls):
    original(controls)
    f = controls.reshape(-1, 270)[:, 0]   # 270列のうち、1列目が声の高さ（Hz）
    mid = np.median(f)                    # その文の、真ん中の高さ
    f[:] = (base or mid) * (f / mid) ** k


koyori_tts._smooth_f0 = flatten
with koyori_tts.Koyori("large") as voice:
    voice.save(text, out)
