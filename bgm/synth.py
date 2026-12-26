#!/usr/bin/env python3
"""BGM 3曲を計算で作る。録音された音は使わず、波形を計算式で作って、音符の順に並べる。
使い方： python synth.py 出力フォルダ  → a1.wav a2.wav a3.wav（48kHz、ステレオ、16ビット、45秒）
a1 検品室（100 BPM）、a2 夜の事務所、a3 真顔の行進（92 BPM）。prompts/ の文を設計の指示として、AI（Claude）が書いた。要る物： pip install numpy scipy soundfile
"""
import sys, pathlib
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR = 48000
DUR = 45.0
N = int(SR * DUR)
rng = np.random.default_rng(20261225)


def hz(m):  # MIDI -> Hz
    return 440.0 * 2 ** ((m - 69) / 12)


def t_(n):
    return np.arange(n) / SR


def lp(x, fc, order=2):
    return sosfilt(butter(order, fc, "low", fs=SR, output="sos"), x)


def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, "high", fs=SR, output="sos"), x)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)


def env_adsr(n, a, d, s, r):
    """n samples; a,d,r in s; s level. release starts at end-r."""
    e = np.full(n, s, dtype=float)
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    na = min(na, n); e[:na] = np.linspace(0, 1, na, endpoint=False)
    nd = min(nd, n - na); e[na:na + nd] = np.linspace(1, s, nd, endpoint=False)
    nr = min(nr, n)
    if nr: e[n - nr:] *= np.linspace(1, 0, nr)
    return e


def square(f, n, duty=0.5):
    ph = (np.cumsum(np.full(n, f)) / SR) % 1.0
    return np.where(ph < duty, 1.0, -1.0)


def triangle(f, n):
    ph = (np.cumsum(np.full(n, f)) / SR) % 1.0
    return 4 * np.abs(ph - 0.5) - 1


def add(buf, x, start, gain=1.0, pan=0.0):
    i = int(start * SR)
    if i >= buf.shape[1]: return
    x = x[: buf.shape[1] - i]
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    buf[0, i:i + len(x)] += x * gain * l * np.sqrt(2)
    buf[1, i:i + len(x)] += x * gain * r * np.sqrt(2)


def finish(buf, peak=0.5):
    buf = buf - buf.mean(axis=1, keepdims=True)
    m = np.max(np.abs(buf))
    return (buf / m * peak).T


# ---------------- 1 検品室：8ビット風、短い型を淡々と、100 BPM、乾いた音 -------------
def piece1():
    buf = np.zeros((2, N))
    bpm = 100; e8 = 60 / bpm / 2          # 8分音符
    # 2小節の型（8分×16）。C の上で淡々と。0 は休み
    lead = [72, 0, 76, 0, 79, 76, 0, 72, 74, 0, 77, 0, 79, 77, 0, 74]
    # 4小節ごとにコードだけ変える（C, Am, F, G）。リードは同じ型を移すだけ
    roots = [48, 45, 41, 43]
    shift = [0, -3, -7, -5]
    steps = int(DUR / e8) + 1
    for k in range(steps):
        t0 = k * e8
        bar4 = (k // 32) % 4                   # 4小節(=32個)で1周
        m = lead[k % 16]
        if m:
            mm = m + shift[bar4]
            n = int(e8 * 0.55 * SR)
            x = square(hz(mm), n, 0.25) * env_adsr(n, 0.002, 0.03, 0.6, 0.02)
            add(buf, lp(x, 5000), t0, 0.16, -0.2)
        # 三角波のベース：4分ごと、根音と5度を交互
        if k % 2 == 0:
            q = (k // 2) % 2
            b = roots[bar4] + (7 if q else 0)
            n = int(e8 * 1.6 * SR)
            x = triangle(hz(b), n) * env_adsr(n, 0.003, 0.05, 0.8, 0.03)
            add(buf, x, t0, 0.34, 0.1)
        # 機械の刻み：短い雑音を8分ごと、表を少し強く
        n = int(0.025 * SR)
        x = hp(rng.standard_normal(n), 6000) * np.exp(-t_(n) / 0.006)
        add(buf, x, t0, 0.05 if k % 2 else 0.08, 0.3)
    return finish(buf)


# ---------------- 2 夜の事務所：低く長い音、ときどき小さな音が1つ、旋律なし -------------
def pad_note(f, n, bright=900):
    t = t_(n)
    x = np.zeros(n)
    for det in (-0.12, 0.0, 0.13):           # わずかにずらして厚く
        ff = f * 2 ** (det / 12 / 10)
        for h, a in ((1, 1.0), (2, 0.35), (3, 0.12)):
            x += a * np.sin(2 * np.pi * ff * h * t + rng.uniform(0, 6.28))
    return lp(x, bright)


def piece2():
    buf = np.zeros((2, N))
    # 長い和音を約11秒ごとに重ねて移す（Dm9 系 → Bbmaj7 → Gm9 → A7sus 風）
    chords = [[38, 45, 53, 57], [34, 41, 50, 57], [31, 38, 46, 53], [33, 40, 47, 52]]
    seg = 11.5
    for i, ch in enumerate(chords):
        t0 = max(0.0, i * seg - 1.5)
        n = int((seg + 3.0) * SR)
        e = env_adsr(n, 0.6 if i == 0 else 3.0, 0.1, 1.0, 3.0)
        for j, m in enumerate(ch):
            add(buf, pad_note(hz(m), n) * e, t0, 0.10 if j else 0.13, (-0.4, 0.4, -0.15, 0.2)[j])
    # ときどき1つだけ鳴る小さな音（柔らかい鐘）。間隔は不揃いに固定
    hits = [(2.4, 74), (8.9, 69), (14.1, 77), (21.7, 72), (27.3, 74), (33.8, 81), (39.2, 69)]
    for t0, m in hits:
        n = int(3.5 * SR); t = t_(n)
        f = hz(m)
        x = (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.4))
        x *= np.exp(-t / 1.1) * np.minimum(1, t / 0.004)
        add(buf, x, t0, 0.09, rng.uniform(-0.5, 0.5))
    # 部屋の空気：ごく小さな低い雑音
    air = lp(rng.standard_normal(N), 300, 4)
    buf += 0.015 * air / np.max(np.abs(air))
    # 短い残響（遅延の重ね）
    out = buf.copy()
    for d, g in ((0.071, 0.35), (0.113, 0.28), (0.197, 0.2), (0.293, 0.14)):
        k = int(d * SR)
        out[0, k:] += g * buf[1, :-k]; out[1, k:] += g * buf[0, :-k]
    return finish(out, 0.45)


# ---------------- 3 真顔の行進：少し不器用、規則的、乾いた撥弦と木管風、軽い打楽器、92 BPM -------------
def pluck(f, n, damp=0.996, bright=0.5):
    """Karplus-Strong"""
    p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p)
    buf = lp(buf, 1500 + 6000 * bright) if p > 20 else buf
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = damp * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    return out


def reed(f, n):
    """木管風：奇数倍音が多い音に軽い揺れ、帯域を絞る"""
    t = t_(n)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.15)
    ph = np.cumsum(f * vib) / SR
    x = sum(np.sin(2 * np.pi * h * ph) / h for h in (1, 3, 5, 7, 9))
    x += 0.02 * rng.standard_normal(n)
    return bp(x, 250, 3500)


def piece3():
    buf = np.zeros((2, N))
    bpm = 92; q = 60 / bpm
    bars = int(DUR / (4 * q)) + 1
    prog = [(43, [55, 59, 62]), (38, [54, 57, 62]), (43, [55, 59, 62]), (38, [54, 57, 60]),
            (36, [55, 60, 64]), (38, [54, 57, 62]), (43, [55, 59, 62]), (38, [54, 57, 60])]  # G 調
    # 旋律（4分=1、8分=.5）。真面目に歩くが、ところどころ一拍遅れたり装飾が転ぶ
    mel = [(67, 1), (67, .5), (69, .5), (71, 1), (67, 1),
           (69, 1), (66, .5), (67, .5), (69, 2),
           (71, 1), (71, .5), (72, .5), (74, 1), (71, 1),
           (69, .5), (67, .5), (66, 1), (67, 2),
           (0, 1), (74, .5), (72, .5), (71, 1), (69, 1),
           (67, 1), (69, .5), (71, .5), (69, 2),
           (67, 1), (66, 1), (64, 1), (66, 1),
           (67, 3), (0, 1)]
    plucks = {}
    def pk(m, dur, damp):
        key = (m, round(dur, 3), damp)
        if key not in plucks:
            plucks[key] = pluck(hz(m), int(dur * SR), damp)
        return plucks[key]
    for b in range(bars):
        root, chord = prog[b % len(prog)]
        t0 = b * 4 * q
        for beat in range(4):
            tb = t0 + beat * q
            if beat in (0, 2):     # ベース：1・3拍、根音と5度
                m = root if beat == 0 else root + 7
                add(buf, pk(m, q * 0.9, 0.994), tb, 0.30, -0.1)
            else:                  # 和音の撥弦：2・4拍、短く乾いて
                for j, m in enumerate(chord):
                    add(buf, pk(m, q * 0.45, 0.985), tb + j * 0.006, 0.10, 0.35)
            # 打楽器：小太鼓風を1拍目弱め・2・4拍、木魚風を裏に
            if beat in (1, 3):
                n = int(0.09 * SR)
                x = bp(rng.standard_normal(n), 1200, 6000) * np.exp(-t_(n) / 0.025)
                add(buf, x, tb, 0.09, 0.15)
            n = int(0.05 * SR); tt = t_(n)
            wb = np.sin(2 * np.pi * 900 * tt) * np.exp(-tt / 0.012)
            add(buf, wb, tb + q / 2, 0.05, -0.4)
    # 旋律を繰り返し流す
    tm = 0.0; k = 0
    while tm < DUR:
        m, d = mel[k % len(mel)]
        dur = d * q
        if m:
            late = 0.035 if (k % 11 == 5) else 0.0          # ときどき少し遅れる
            n = int(dur * 0.62 * SR)                        # 短く切る（真顔）
            x = reed(hz(m), n) * env_adsr(n, 0.02, 0.05, 0.75, 0.04)
            if k % 13 == 7 and n > 4000:                    # 転ぶ装飾音
                g = int(0.05 * SR)
                gx = reed(hz(m + 2), g) * env_adsr(g, 0.005, 0.01, 0.7, 0.01)
                add(buf, gx, tm + late - 0.05, 0.10, -0.25)
            add(buf, x, tm + late, 0.13, -0.25)
        tm += dur; k += 1
    return finish(buf)


def main():
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for i, f in ((1, piece1), (2, piece2), (3, piece3)):
        y = f()
        sf.write(out / f"a{i}.wav", y.astype(np.float32), SR, subtype="PCM_16")
        print(f"a{i}.wav", y.shape)


if __name__ == "__main__":
    main()
