# 「AIの声から『感情』だけを抜く方法」：コード

説明は https://migiwa-ya.github.io/besuko/voice/ にあります。

- `flat_voice.py`：Koyori-TTS の声の、高さの上がり下がりだけを弱める短い例（番組で書いたもの）
  - `python flat_voice.py "報告は以上です。" out.wav 0 238`（番組の声と同じ設定）
  - Koyori-TTS の入れ方は[配布ページ](https://huggingface.co/yossy79/Koyori-TTS-Large)にあります。初めて動かすときに、モデルがダウンロードされます。
  - Linux・Python 3.12・koyori-tts 2.0.1 で確認しました。

コードは MIT License です。Koyori-TTS の本体・モデルと、作った音声には、Koyori-TTS の条件が適用されます。
