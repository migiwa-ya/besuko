# AI書き初めの回の記録

AIに筆の道具を渡して書き初めをさせた回の、プロンプトと結果です。説明は https://migiwa-ya.github.io/besuko/ai-kakizome/ にあります。アプリは https://ai-kakizome.besuko.workers.dev で試せます。アプリのソースコードは https://github.com/migiwa-ya/ai-kakizome にあります。

- `prompts/ask.txt`：墨の残りを20%にする試しの、頼んだ文（全文）
- `prompts/tools-1.json`〜`tools-3.json`：AIに渡した道具の説明。1は使い方だけ、2は結果の数字を足した物、3は式も足した物
- `results.csv`：18回の答え
- `calls.jsonl`：18回で、AIが道具に渡した値の全部（`info` は渡した情報の番号）
- `mi.json`：Claude Opus 5.6 が書いた「未」の記録。筆の動き、選んだ理由、書いた後の感想
