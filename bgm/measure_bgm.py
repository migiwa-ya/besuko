"""曲が、頼んだ長さ・テンポ・音量のとおりかを測る。
使い方： python measure_bgm.py 曲.wav --sec 45 --bpm 100
要る物： pip install numpy soundfile librosa pyloudnorm
"""
import argparse
import librosa
import numpy as np
import pyloudnorm
import soundfile as sf

p = argparse.ArgumentParser()
p.add_argument("file")
p.add_argument("--sec", type=float, required=True, help="頼んだ長さ（秒）")
p.add_argument("--bpm", type=float, help="頼んだテンポ。拍のない曲では省く")
a = p.parse_args()

x, sr = sf.read(a.file, always_2d=True)
mark = lambda ok: "○" if ok else "×"

# 長さ：頼んだ長さの ±10% まで
sec = len(x) / sr
print(f"長さ   {sec:.1f} 秒 {mark(abs(sec / a.sec - 1) <= .10)}")

head = x[: int(a.sec * sr)]               # テンポと音量は、頼んだ長さの分だけ見る

# テンポ：音の立ち上がりから拍を拾い、間隔の中央値で決める。±5% まで。半分と2倍は同じ速さと数える
if a.bpm:
    mono = librosa.resample(head.mean(axis=1).astype(np.float32), orig_sr=sr, target_sr=22050)
    _, beats = librosa.beat.beat_track(y=mono, sr=22050, units="time")
    if len(beats) > 3:
        bpm = 60 / np.median(np.diff(beats))
        ok = any(abs(bpm * k / a.bpm - 1) <= .05 for k in (.5, 1, 2))
        print(f"テンポ {bpm:.1f} BPM {mark(ok)}")
    else:
        print("テンポ 拍を拾えない")

# 音量：3秒ごとの大きさ（LUFS）の、最大と最小の差。始めと最後の3秒は除く。6 LU まで
meter = pyloudnorm.Meter(sr, block_size=3.0)
loud = [meter.integrated_loudness(head[t * sr:(t + 3) * sr]) for t in range(3, int(len(head) / sr) - 5, 3)]
if loud:
    gap = round(max(loud), 1) - round(min(loud), 1)
    print(f"音量差 {gap:.1f} LU {mark(round(gap, 1) <= 6)}")
