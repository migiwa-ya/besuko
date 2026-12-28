# 「絵1枚を、動いて話すキャラにする。いちばん直したのは、腕でした」：スキルとスクリプト

説明は https://migiwa-ya.github.io/besuko/2d-character-motion/ にあります。

- `skill/SKILL.md`：2Dの絵を部品に分けて動かす手順（AIに渡す文書。人が読んでも使えます）
- `skill/reference/`：部品と曲げ方、動画からの動きの読み取り、別の体への移し方、点検
- `skill/example/puppet.py`：最小の見本。重ねる・網で曲げる・ばねで遅らせる・瞳を隠す・声で口を開く、の5つだけが入っています

## 試す

Python 3.10 以降が要ります。

```
cd skill/example
pip install numpy opencv-python-headless pillow
python puppet.py sample
python puppet.py render out.gif
```

`parts/` の PNG を同じ名前の自分の絵に差し替え、`parts/rig.json` の位置を合わせると、その絵が動きます。声に合わせて口を開くときは `--wav 声.wav`（16ビット）を足します。

腕と手を動かすプログラム、動画から動きを読み取るプログラム、動画に出るベス子の絵の部品は入っていません。

## ライセンス

`skill/` の中の文書とスクリプト、スクリプトが描く見本の絵は MIT License です（`skill/LICENSE`）。スキルは 2026-12-28 時点の写しで、ここでは更新しません。文中の `pixel-codegen` は、ここには入っていない別のスキルです。
