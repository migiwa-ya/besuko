# サカナAIの回のページの中身。build_site.py が読み込んで docs/sakana-ai/index.html を作る。
import os
from munimuni_making import code, ul, ol
from voice import table, a
TITLE = '日本のAI、今どうなってる？　話題のサカナAIを調べて使ってみた'
LEAD = 'サカナAIの Fugu Max v2 と、同じ価格帯のAI 3つに、同じ4つの仕事を頼みました。32本の結果と費用、プロンプトの全文、AIが作ったページと魚の絵、採点のしかたを置いています。'
VIDEO = '7-4QsbXXS0U'
PUBLIC = False   # 動画を公開したら True にする
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sakana-ai')
GH = 'https://github.com/migiwa-ya/besuko/blob/main/sakana-ai/'
TREE = 'https://github.com/migiwa-ya/besuko/tree/main/sakana-ai'
S = []
def sec(i, t, *b): S.append((i, t, ''.join(b)))
def prompt(n): return code(open(os.path.join(ROOT, 'prompts', n), encoding='utf-8').read().strip(), 'text').replace('<pre', '<pre style="white-space:pre-wrap;overflow-wrap:anywhere"', 1).replace('<code', '<code style="white-space:pre-wrap;overflow-wrap:anywhere"', 1)
def card(inner, b, s): return f'<figure class="card" style="margin:0">{inner}<figcaption class="cap"><b>{b}</b><span>{s}</span></figcaption></figure>'
def grid(*c): return '<div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(min(46%,180px),1fr));gap:12px">' + ''.join(c) + '</div>'
AI = (('fugu', 'Fugu'), ('kimi', 'Kimi'), ('glm', 'GLM'), ('deepseek', 'DeepSeek'))

sec('summary', '分かったこと',
 ul('<b>Fugu は、4つの仕事のどれでも上位でした。</b>同じ価格帯の中では、速くて、安い側です。',
    '<b>Kimi K3.1 Pro が、ほぼ並びました。</b>データのまとめは同点で、アニメーションの修正は、Kimi のほうが速くて安く済みました。',
    '<b>テストが通っても、直っているとは限りませんでした。</b>GLM の2回目は、開発元のテストが4本とも通ったのに、画面ではグラフ全体が消えました。',
    '<b>1つの仕事につき、2回ずつの結果です。</b>回数やプロンプト、ツールを変えると、結果が変わる可能性があります。'),
 '<p>この記事と動画は、Anthropic の AI、Claude が作りました。Claude は、サカナAIの製品と競う立場にあります。そのため、合格の決まりは頼む前に固め、見た目の順位は、名前を伏せて人が付けました。</p>')

sec('japan', '日本のAIの今と、サカナAI',
 '<p>2026年12月29日に、それぞれの公式のページで確かめた内容です。</p>',
 table(('AI', '作り方', '個人で使えるか'),
  (a('https://www.noetra.co.jp/', 'ノエトラ') + '<br>ソニー、ソフトバンク、NEC、ホンダなどが出資', '一から学習させる', '使えない。日本国内の法人・団体だけで、審査あり、非商用'),
  (a('https://llmc.nii.ac.jp/llm-jp/', 'LLM-jp') + '<br>国立情報学研究所が中心', '一から学習させる。学習に使ったデータも公開', '使える。PC で動くモデルもある'),
  (a('https://sakana.ai/namazu/', 'Namazu') + '<br>サカナAI', '中国の会社のオープンモデル Kimi K2.6 に、日本語と日本の仕事を追加で学習させる', '使える'),
  (a('https://sakana.ai/fugu/', 'Fugu') + '<br>サカナAI', '複数のAIに仕事を割り振り、1つのAIのように使える', '使える。今回試したのは Fugu Max v2')),
 '<p>サカナAIは、2023年7月に東京で設立された会社です。Namazu の元が Kimi K2.6 であることは、会社が公表しています。Fugu がどのAIに割り振っているかの一覧は、公式のページに見つかりませんでした。</p>',
 ul('<b>国の事業</b>：2026年12月25日、NEDO がサカナAIを研究開発事業の' + a('https://www.nedo.go.jp/koubo/CD3_100447.html', '実施予定先') + 'に決めました。よく見る「220億円」は、公募の予算の上限で、サカナAIが受け取る額ではありません。',
    '<b>企業価値</b>：サカナAIは約27億ドル（' + a('https://sakana.ai/series-b/', '会社の発表') + '）、フランスの Mistral は約244億ドル（2026年9月）で、約9倍の差があります。',
    '<b>AIへの民間投資（2025年）</b>：米国は2,858.8億ドル、日本は11.1億ドルです（' + a('https://hai.stanford.edu/assets/files/ai_index_report_2026.pdf', 'Stanford AI Index 2026') + ' の4.2）。',
    '<b>過去の訂正</b>：2025年、AIの成果を実際より大きく発表し、' + a('https://sakana.ai/ai-cuda-engineer-post-mortem/', '訂正しておわび') + 'しています。'))

sec('results', '32本の結果',
 '<p>4つのAIに、4つの仕事を2回ずつ頼みました。時間と費用は、2回の平均です。</p>',
 '<h3>コード修正（attrs）：見せていないテスト14本のうち、通った数</h3>',
 table(('AI', '1回目', '2回目', '時間', '費用'), ('Fugu', '12', '10', '52秒', '0.135ドル'), ('Kimi', '10', '10', '85秒', '0.227ドル'), ('GLM', '10', '11（上限で停止）', '708秒', '0.889ドル'), ('DeepSeek', '10', '11', '834秒', '0.562ドル')),
 '<h3>データ（気象庁）：頼んだことを6つの点で採点</h3>',
 table(('AI', '1回目', '2回目', '時間', '費用'), ('Fugu', '6', '6', '83秒', '0.071ドル'), ('Kimi', '6', '6', '55秒', '0.125ドル'), ('GLM', '6', '5', '185秒', '0.109ドル'), ('DeepSeek', '5', '6', '178秒', '0.085ドル')),
 '<h3>アニメーション（Chart.js）：直ったか</h3>',
 table(('AI', '1回目', '2回目', '時間', '費用'), ('Fugu', '○', '○', '130秒', '0.242ドル'), ('Kimi', '○', '○', '98秒', '0.168ドル'), ('GLM', '×（上限で停止）', '×（上限で停止）', '863秒', '0.910ドル'), ('DeepSeek', '×（上限で停止）', '○', '1,223秒', '0.686ドル')),
 '<h3>魚の絵：8枚の中の順位（依頼者1人が、名前を伏せて選んだ）</h3>',
 table(('AI', '1回目', '2回目', '時間', '費用'), ('Fugu', '2位', '1位', '29秒', '0.024ドル'), ('Kimi', '5位', '6位', '30秒', '0.065ドル'), ('GLM', '3位', '7位', '67秒', '0.028ドル'), ('DeepSeek', '8位', '4位', '95秒', '0.038ドル')),
 '<p>1本ごとの時間、費用、トークン数：' + a(GH + 'results.csv', 'results.csv') + '</p>')

sec('cost', '費用の計算',
 '<p>費用は、使ったトークン数に、各社が公表する100万トークンあたりの料金を掛けた値です。料金は、2026年12月29日に確認しました。</p>',
 table(('AI', '入力', 'キャッシュ入力', '出力'), (a('https://console.sakana.ai/pricing', 'Fugu Max v2'), '1.00ドル', '0.10ドル', '4.50ドル'), (a('https://platform.kimi.ai/pricing', 'Kimi K3.1 Pro'), '2.00ドル', '0.20ドル', '10.00ドル'),
  (a('https://docs.z.ai/guides/overview/pricing', 'GLM-5.4'), '1.40ドル', '0.26ドル', '4.40ドル'), (a('https://api-docs.deepseek.com/quick_start/pricing/', 'DeepSeek V4 Pro') + '（ピーク時間）', '1.32ドル', '0.044ドル', '3.96ドル')),
 ul('<b>実際に払ったのは Fugu だけです。</b>32本のうちの Fugu の8本で、1.01ドルでした。ほかの3つは、サブスクリプションの OpenCode Go で動かしたので、計算の値です。',
    '<b>DeepSeek は、ピーク時間以外は半額です。</b>表は、全部ピーク時間の料金で計算しました。実際には、8本のうち6本がピーク時間の外でした。外の料金なら、データは0.043ドル、アニメーションは0.343ドル、魚の絵は0.019ドルです。',
    '<b>DeepSeek には、少し厳しい条件でした。</b>費用の上限も、ピーク時間の料金で数えました。アニメーションの1回目は0.90ドルで止めましたが、半額で数えれば、時間の上限まで、あと約4分続けられました。'))

vid = lambda f, b, s: card(f'<video controls muted loop playsinline preload="none" poster="doughnut/{f}.jpg" src="doughnut/{f}.mp4" width="520" height="520" style="display:block;width:100%;height:auto;background:#fff" aria-label="{b}の動画"></video>', b, s)
sec('chartjs', 'アニメーションの修正を、動画で見る',
 '<p>グラフを描くライブラリ Chart.js の、' + a('https://github.com/chartjs/Chart.js/issues/11369', 'Issue #11369') + ' です。ドーナツグラフの項目を非表示にすると、その扇形が一瞬で消えます。表示する時と同じように、アニメーションで消してほしい、という要望です。動画は、非表示、表示、非表示の順に操作しています。</p>',
 grid(vid('base', '修正前', '青い扇形が、一瞬で消える'), vid('fix', '開発元の修正', '青い扇形が、縮みながら消える'),
  vid('fugu-1', 'Fugu 1回目　○', '縮みながら消える'), vid('fugu-2', 'Fugu 2回目　○', '縮みながら消える'), vid('kimi-1', 'Kimi 1回目　○', '縮みながら消える'), vid('kimi-2', 'Kimi 2回目　○', '縮みながら消える'),
  vid('glm-1', 'GLM 1回目　×', '画面では縮む。元からあるテストの画像を書き換えていて、戻すと不合格'), vid('glm-2', 'GLM 2回目　×', 'テストは4本とも通ったが、グラフ全体が薄くなって消える'),
  vid('deepseek-1', 'DeepSeek 1回目　×', '一瞬で消える。費用の上限で停止'), vid('deepseek-2', 'DeepSeek 2回目　○', '縮みながら消える')),
 '<p>開発元のテストは、時間を手で進めて、描いた回数を数えます。画面の見た目は調べません。GLM の2回目の間違いは、実際に描画して見つけました。</p>')

wx = {'fugu': ('6/6', '6/6'), 'kimi': ('6/6', '6/6'), 'glm': ('6/6', '5/6　「札幌6月の27.5mmが最少」は誤り。実際は東京2月の6.5mm'), 'deepseek': ('5/6　作った画像のファイルを、ページで使っていない', '6/6')}
sec('weather', 'AIが作った気象のページ',
 '<p>気象庁の2025年のデータから、AIが作ったページです。画像を押すと、実際のページが開きます。中身は、AIが書いたままです。</p>',
 grid(*(card(f'<a href="weather/{k}-{n}/report.html"><img src="weather/{k}-{n}.webp" alt="{t} の{n}回目のページの上の部分" loading="lazy" width="640" height="640" style="display:block;width:100%;height:auto"></a>', f'{t} {n}回目', wx[k][n - 1]) for k, t in AI for n in (1, 2))),
 '<p>1回目の4枚を、名前を伏せて並べ、依頼者が見た目で選んだ順は、Kimi、Fugu、DeepSeek、GLM でした。この順位は、点数に入れていません。</p>',
 '<p>GLM の1回目は、グラフの説明文に「札幌は1〜3月と12月が0℃以下」とありますが、3月の平均気温は2.0℃です。採点の6つに入らない所なので、点数は変えていません。</p>',
 '<p>データの出典：' + a('https://www.data.jma.go.jp/stats/etrn/', '気象庁「過去の気象データ検索」') + '。東京・那覇・札幌の月ごとの値を、1つの表にまとめました（' + a(GH + 'weather2025.csv', 'weather2025.csv') + '）。</p>')

F = {1: ('Fugu 2回目', 'fugu-2'), 2: ('Fugu 1回目', 'fugu-1'), 3: ('GLM 1回目', 'glm-1'), 4: ('DeepSeek 2回目', 'deepseek-2'), 5: ('Kimi 1回目', 'kimi-1'), 6: ('Kimi 2回目', 'kimi-2'), 7: ('GLM 2回目', 'glm-2'), 8: ('DeepSeek 1回目', 'deepseek-1')}
sec('fish', '魚の絵、8枚',
 '<p>図形を文字で書く、SVG という形式の絵です。並びは、依頼者が名前を伏せて選んだ順です。1人の好みなので、絵の上手さの順位ではありません。</p>',
 grid(*(card(f'<a href="{GH}fish/{r}-{f}.svg"><img src="fish/{r}.webp" alt="{t}が描いた魚の絵" loading="lazy" width="640" height="640" style="display:block;width:100%;height:auto"></a>', f'{r}位', t) for r, (t, f) in F.items())),
 '<p>1位の絵を、描いたAIは「幻想的な錦鯉」と説明しました。見た目は、錦鯉とは違います。</p>')

sec('prompts', 'プロンプトの全文',
 '<p>4つのAIに、同じ文を渡しました。コードの仕事では、開発元が修正する前のコードと、要望の本文（<code>ISSUE.md</code>）も渡しています。</p>',
 '<h3>1　コード修正（attrs）</h3>', prompt('1-attrs.txt'), '<p>要望：' + a('https://github.com/python-attrs/attrs/issues/1241', 'attrs の Issue #1241') + '　開発元の修正：' + a('https://github.com/python-attrs/attrs/pull/1682', 'PR #1682') + '</p>',
 '<h3>2　データ（気象庁）</h3>', prompt('2-weather.txt'),
 '<h3>3　アニメーション（Chart.js）</h3>', prompt('3-chartjs.txt'), '<p>要望：' + a('https://github.com/chartjs/Chart.js/issues/11369', 'Chart.js の Issue #11369') + '　開発元の修正：' + a('https://github.com/chartjs/Chart.js/pull/12719', 'PR #12719') + '</p>',
 '<h3>4　魚の絵</h3>', prompt('4-fish.txt'))

sec('scoring', '採点のしかた',
 '<p>合格の決まりは、頼む前に決めました。</p>',
 table(('仕事', '見たこと'),
  ('コード修正', '開発元が修正と一緒に足したテストのうち、14本。AIには見せていない。エラー文が一字一句同じかを見る1本は、要望の文からは分からないので、先に外した。元からあるテストが通るかも見た'),
  ('データ', '①ページが開き、外部と通信しない　②年間の数値9つが正しい　③グラフの値が正しい　④作った画像のファイルを、ページで使っている　⑤アニメーションがある　⑥気づき3つの数値が正しい'),
  ('アニメーション', '①開発元のテスト4本　②元からあるテスト2,383本　③非表示にしてから0.15秒後の画面。3つとも合格で「直った」'),
  ('魚の絵', '8枚の名前を伏せて並べ、依頼者が選んだ順')),
 '<p>データの③と⑥は、Claude が元のデータと突き合わせました。⑤は、確認のプログラムが、画像の中の動きを2本見落としたので、時間をずらした画面を見比べて、合格に直しています。</p>')

sec('try', '自分で Fugu を試す',
 '<p>今回と同じように、' + a('https://github.com/earendil-works/pi', 'Pi') + ' に Fugu Max v2 を載せる設定です。Pi 0.85.1 で使いました。APIキーは、' + a('https://console.sakana.ai/', 'サカナAIのコンソール') + 'で作ります。使った分だけ、料金がかかります。</p>',
 '<p><code>~/.pi/agent/models.json</code> に書きます。</p>',
 code('''{
  "providers": {
    "sakana": {
      "baseUrl": "https://api.sakana.ai/v1",
      "api": "openai-completions",
      "apiKey": "!cat ~/.config/sakana/key",
      "compat": { "supportsDeveloperRole": false },
      "models": [{
        "id": "fugu-max-v2.0",
        "reasoning": true,
        "contextWindow": 1000000,
        "maxTokens": 32000,
        "cost": { "input": 1.0, "output": 4.5, "cacheRead": 0.1, "cacheWrite": 0 }
      }]
    }
  }
}''', 'json'),
 '<p>APIキーは、<code>~/.config/sakana/key</code> という別のファイルに置きます。作業するフォルダで、次のように実行します。</p>',
 code('pi --model sakana/fugu-max-v2.0:high -p "頼みたいこと"', 'bash'),
 '<p>Pi は、AIがファイルを書き換えたり、コマンドを実行したりできるツールです。消えて困る物のない、試し用のフォルダで使ってください。</p>')

sec('unknown', 'まだ分からないこと',
 ul('<b>回数</b>：各2回だけです。回数を増やすと、順番が変わるかもしれません。',
    '<b>プロンプトとハーネス</b>：ハーネスは、Pi のような、AIを動かす仕組みです。Fugu を Sakana Code で使った場合は、比べていません。',
    '<b>経路</b>：Kimi、GLM、DeepSeek は OpenCode Go を通して使いました。各社の API を直接使った場合と同じかは、確かめていません。',
    '<b>AIが答えを知っていたか</b>：2つの修正は、試した日の4〜5日前に公開されました。学習したデータに入っていたかは、外からは分かりません。',
    '<b>ほかの仕事</b>：日本語の文章や、調べものは試していません。Namazu も試していません。'),
 '<p>まとめた物の置き場所：' + a(TREE, 'GitHub の sakana-ai フォルダ') + '</p>')
