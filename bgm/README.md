# 「AIに「45秒のBGM」を頼んだら、何秒の曲が来たか」：プロンプト・数字・コード

説明は https://migiwa-ya.github.io/besuko/bgm/ にあります。

- `prompts/`：使ったプロンプト3つ（全文）
- `results.csv`：4つの作り方×3つのプロンプト×2回、24曲の長さ・テンポ・音量の差
- `measure_bgm.py`：曲の長さ・テンポ・音量の差を測る
- `loop_bgm.py`：曲の一部を繰り返して、動画の長さに合わせる
- `synth.py`：波形を計算で作る、自作のプログラム（3曲）

コードは MIT License です。Linux・Python 3.12 で確認しました。作った曲のファイルは置いていません。
