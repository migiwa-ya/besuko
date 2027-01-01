# AI書き初めの回のページの中身。build_site.py が読み込んで docs/ai-kakizome/index.html を作る。
import json, os
from munimuni_making import code, ul, ol
from voice import table, a
TITLE = 'AIに筆を渡したら、書き初めできた。文字しか返せないAIが物を動かすしくみ【MCP】'
LEAD = '会話をするAIが返すのは文字だけなのに、筆を動かして書き初めができました。そのしくみと MCP の歴史、渡す情報を変えて試した18回の結果、頼んだ文と道具の説明の全文を置いています。'
VIDEO = '7SFIovgjh-8'
PUBLIC = False   # 動画の公開を確かめてから True にする
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ai-kakizome')
GH = 'https://github.com/migiwa-ya/besuko/blob/main/ai-kakizome/'
TREE = 'https://github.com/migiwa-ya/besuko/tree/main/ai-kakizome'
APP = 'https://ai-kakizome.besuko.workers.dev'
SRC = 'https://github.com/migiwa-ya/ai-kakizome'
S = []
def sec(i, t, *b): S.append((i, t, ''.join(b)))
def wrap(s, lang='text'): return code(s, lang).replace('<pre', '<pre style="white-space:pre-wrap;overflow-wrap:anywhere"', 1).replace('<code', '<code style="white-space:pre-wrap;overflow-wrap:anywhere"', 1)
def read(n): return open(os.path.join(ROOT, 'prompts', n), encoding='utf-8').read()
def card(inner, b, s): return f'<figure class="card" style="margin:0">{inner}<figcaption class="cap"><b>{b}</b><span>{s}</span></figcaption></figure>'
def grid(*c): return '<div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(min(100%,240px),1fr));gap:12px">' + ''.join(c) + '</div>'
def pic(f, alt, w, h): return f'<img src="img/{f}" alt="{alt}" loading="lazy" width="{w}" height="{h}" style="display:block;width:100%;height:auto">'

def mov(n, t): return f'<video controls muted loop playsinline preload="none" poster="img/{n}-move.webp" src="img/{n}.mp4" width="720" height="900" style="display:block;width:100%;height:auto" aria-label="{t}"></video>'
MUSE = 'Muse Wonder'

sec('summary', '分かったこと',
 ul('<b>AIが返すのは、頼み方を書いた文字です。</b>筆を動かしたのは、その文字を読んだプログラムです。',
    '<b>結果をAIに返すと、次の頼み方が変わります。</b>「未」を書いたAIは、墨の残りを読んで、縦の線をかすれさせるために墨を減らしました。',
    '<b>AIと道具の間のやりとりを共通にした決まりが、MCP です。</b>筆のアプリを1つ作るだけで、別の会社のAIも書けました。',
    '<b>渡す情報を増やすと、ねらいに近づきました。</b>結果の数字を返すと4〜5本で、式も渡すと最初の1本で、ねらった墨の量になりました。各3回だけの結果です。'),
 '<p>この記事と動画、アプリは、Anthropic のAI、Claude が作り、依頼者が見て直しを頼みました。MCP を公開したのも Anthropic です。</p>')

sec('try', '自分のAIに、書き初めを頼む',
 '<p>お使いのAIに、次の一文を渡してください。登録もログインもいりません。</p>',
 wrap(APP + '/llms.txt を読んで、書き初めをして。'),
 '<p>このURLには、AI向けの説明が置いてあります。AIは上から順に読み、自分にできる方法を選びます。</p>',
 table(('方法', '使えるAI'),
  ('MCP でつなぐ', '筆の道具が、チャットにつながっているAI。対応しているチャットでは、書く様子がチャットの中に出る'),
  ('URL に直接送る', 'プログラムの実行や、通信の機能があるAI'),
  ('ブラウザで書く', '画面を操作できるAI'),
  ('文字にまとめて渡す', '読むことしかできないAI。出てきた文字を、人が' + a(APP + '/write', '書くページ') + 'に貼る')),
 ul('作品は、最後の操作から1時間で消えます。残したい物は、画像か動画で保存してください。',
    '全員の合計で、1日300枚までです。1つの接続元からは、1日30枚までです。',
    'どのAIでも書けるかは、確かめていません。'),
 '<p>アプリ：' + a(APP, 'AI書き初め') + '　ソースコード：' + a(SRC, 'GitHub の ai-kakizome') + '</p>')

m = json.load(open(os.path.join(ROOT, 'mi.json'), encoding='utf-8')); s1 = next(o for o in m['ops'] if o['op'] == 'stroke')
one = '{"points":[\n' + ',\n'.join(f'  {{"x":{p["x"]},"y":{p["y"]},"pressure":{p["pressure"]}}}' for p in s1['points']) + f'\n],"speed":{s1["speed"]}}}'
sec('how', '文字が、筆の動きになるまで',
 '<p>「未」の最初の横線で、Claude Opus 5.6 が返した値です。筆の傾きなどの細かい値は省いています。</p>',
 code(one, 'json'),
 '<p><code>x</code> は紙の左からの距離、<code>y</code> は上からの距離で、単位はミリメートルです。<code>pressure</code> は筆を押す強さ、<code>speed</code> は筆の速さです。アプリがこの6つの点を順に通って、線を書きます。</p>',
 ol('アプリが、道具の一覧と使い方をAIに渡す。',
    'AIが、使う道具の名前と値を、決まった形の文字で返す。この返し方を function calling と呼びます。',
    'アプリが、その文字を読んで筆を動かす。',
    'アプリが、墨の残りなどの結果をAIに返す。AIはそれを読んで、次の一画を決める。'),
 '<p>2本目の線の後、墨の残りは73%でした。AIは墨を足さずに筆をしごき、47%に減らしてから、縦の線をかすれさせています。</p>',
 '<p>絵や音を直接作るAIもあります。ここで話しているのは、会話をするAIです。</p>')

sec('work', 'AIが書いた字',
 grid(card('<video controls muted loop playsinline preload="none" poster="img/mi-move.webp" src="img/mi.mp4" width="550" height="670" style="display:block;width:100%;height:auto;background:#fff" aria-label="「未」を書く動きの動画"></video>', '「未」を書く動き', '記録した値から描き直した物。名前を書く所は入っていない'),
      card(pic('mi.webp', 'Claude Opus 5.6 が書いた「未」', 640, 880), '「未」　Claude Opus 5.6', '言葉もAIが選んだ'),
      card(pic('hikari.webp', 'GPT-6.3 Astra が書いた「光」', 640, 719), '「光」　GPT-6.3 Astra', '同じアプリで書いた')),
 '<h3>ベス子の性格を設定した Muse Wonder が書いた物</h3>',
 '<p>Meta のAI、Muse Wonder のチャットに、ベス子の性格と絵を渡してから、2027年1月1日に頼みました。ベス子という名前も、AIが小筆で書いています。</p>',
 grid(card(pic('uke.webp', 'Muse Wonder が書いた「受」', 640, 901), '「受」　' + MUSE, 'テーマは「新年のひとこと」'),
      card(mov('uke', '「受」を書く様子の動画'), '「受」を書く様子', 'アプリで保存した動画'),
      card(pic('matsu.webp', 'Muse Wonder が描いた松の水墨画', 640, 901), '「松」　' + MUSE, 'テーマは「新年の景色」。水墨画'),
      card(mov('matsu', '松を描く様子の動画'), '「松」を描く様子', 'アプリで保存した動画')),
 '<p>「受」を選んだ理由です。</p>', '<blockquote><p>窓口の仕事は、受けることから始まります。来たものを断らず、まず受け付ける。今年もその順序で、一件ずつ処理します。</p></blockquote>',
 '<p>「松」を選んだ理由です。</p>', '<blockquote><p>年末に竹を描いたので、年始は松にしました。曲がりながらも緑を保つ木です。形の整わないものも、そのまま受け付ける一年にします。</p></blockquote>',
 '<h3>「未」の理由と感想</h3>', '<p>Claude Opus 5.6 が書いた、「未」を選んだ理由です。</p>', f'<blockquote><p>{m["reason"]}</p></blockquote>',
 '<p>書いた後の感想です。</p>', f'<blockquote><p>{m["comment"]}</p></blockquote>',
 '<p>筆の動きの全部：' + a(GH + 'mi.json', 'mi.json') + '</p>')

sec('mcp', 'MCP のしくみと歴史',
 '<p>MCP は Model Context Protocol の略で、AIのアプリと道具の間のやりとりの決まりです。道具の一覧のもらい方、頼み方、結果の返し方などを決めています。</p>',
 card(pic('mcp.webp', 'AIのアプリ3つと、予定表・ファイル・地図・筆の4つの道具が、間の MCP を通してつながる図', 1200, 543), 'つなぎ方を1つにそろえる', '動画の3章から'),
 '<p>AIのアプリが3つ、道具が4つあるとき、専用のつなぎ方を作ると12通り要ります。共通の決まりにそろえれば、AI側の3つと道具側の4つで、7つで済みます。</p>',
 table(('日付', 'できごと'),
  ('2022年10月6日', a('https://arxiv.org/abs/2210.03629', 'ReAct') + ' の論文。考えて、動いて、結果を見て、また考えるやり方の研究'),
  ('2023年6月13日', 'OpenAI が ' + a('https://openai.com/index/function-calling-and-other-api-updates/', 'function calling') + ' を公開。使う道具と値を、決まった形の文字で返す'),
  ('2024年11月25日', 'Anthropic が ' + a('https://www.anthropic.com/news/model-context-protocol', 'MCP') + ' を、オープンな規格として公開'),
  ('2025年12月9日', 'MCP を、Linux Foundation の下の Agentic AI Foundation に移すと発表'),
  ('2026年7月28日', a('https://modelcontextprotocol.io/specification/2026-07-28', '今の仕様') + '。つなぎ始めの手続きをなくし、頼むたびに必要な事を全部書く')),
 '<p>2026年12月30日に、それぞれの資料で確かめました。同じ日に手元で各1回試すと、Claude Code 2.1.354 は2026年7月28日の仕様で、Codex 0.179.0 は2025年6月18日の仕様で話しかけてきました。筆のアプリは、両方に答えます。</p>')

sec('test', '渡す情報を変えて、18回試した',
 '<p>横の線を1本書き終えた時に、筆に残る墨を、ちょうど20%にするよう頼みました。書けるのは5本までで、最後の1本を答えとします。変えたのは、AIに渡す情報だけです。</p>',
 card(pic('chart.webp', '墨の残りの点の図。使い方だけは20%から外れ、結果の数字を足すと19〜20%、式も足すと20%に集まる', 1200, 524), '書き終えた時の墨の残り', '点1つが1回。動画の5章から'),
 table(('渡した情報', 'AI', '1回目', '2回目', '3回目', '書いた線'),
  ('①使い方だけ', 'Opus 5.6', '24.1%', '27.3%', '23.9%', '5本ずつ'), ('①使い方だけ', 'Astra 6.3', '72.7%', '70.4%', '73.2%', '2本ずつ'),
  ('②＋結果の数字', 'Opus 5.6', '19.2%', '20.2%', '20.0%', '5・4・4本'), ('②＋結果の数字', 'Astra 6.3', '19.7%', '20.0%', '19.9%', '4・5・5本'),
  ('③＋減り方の式', 'Opus 5.6', '20.0%', '20.0%', '20.0%', '1本ずつ'), ('③＋減り方の式', 'Astra 6.3', '20.0%', '20.0%', '20.0%', '1本ずつ')),
 ul('<b>①</b>：6回とも、AIは「20%になったかは確認できていない」と報告しました。残りの数字を返していないからです。Opus 5.6 は3回とも、長い線を往復させて墨をほとんど使い切り、浅くつけ直しました。',
    '<b>②</b>：数字を見ながら、少しずつ近づけました。',
    '<b>③</b>：Astra 6.3 は、書く前に短いプログラムで墨の量を計算しました。Opus 5.6 は、プログラムを使えない設定で、式を読んで値を決めています。'),
 '<p>「ねらいどおり」は、差が2ポイント以内と、試す前に決めました。2つのAIは、使うアプリも設定も違うので、どちらが上かを比べた物ではありません。Codex の最初の9回は、書いたプログラムの記録を残していなかったので使わず、同じ条件でやり直しました。</p>',
 '<p>1回ごとの数字：' + a(GH + 'results.csv', 'results.csv') + '　AIが道具に渡した値の全部：' + a(GH + 'calls.jsonl', 'calls.jsonl') + '</p>')

T = {i: {t['name']: t['description'] for t in json.loads(read(f'tools-{i}.json'))} for i in (1, 2, 3)}
desc = lambda i: wrap(f'dip（筆を墨に浸す）\n{T[i]["dip"]}\n\nstroke（一画書く）\n{T[i]["stroke"]}')
sec('prompts', '頼んだ文と、道具の説明の全文',
 '<h3>頼んだ文（18回とも同じ）</h3>', wrap(read('ask.txt').strip()),
 '<h3>道具の説明　①使い方だけ</h3>', desc(1), '<h3>道具の説明　②＋結果の数字</h3>', desc(2), '<h3>道具の説明　③＋減り方の式</h3>', desc(3),
 '<p>値の名前と範囲を含む、道具の定義：' + '、'.join(a(GH + f'prompts/tools-{i}.json', '①②③'[i - 1]) for i in (1, 2, 3)) + '</p>')

sec('brush', '筆、墨、紙の作り方',
 ul('<b>筆</b>：1,700本の毛があり、1本ずつが墨を持ちます。書くと、紙に移した分だけ減ります。',
    '<b>かすれ</b>：紙には細かいでこぼこがあります。墨が減った毛は、出っぱった所にしか触れません。触れなかった所に、紙の白が残ります。',
    '<b>にじみ</b>：水が、紙の繊維に沿って広がる計算です。墨の粒は水に運ばれ、少しずつ紙に止まります。'),
 '<p>毛の数や、にじむ量は、見た目で決めた値です。本物の筆や紙は測っていません。</p>',
 '<p>計算のコード：' + a(SRC + '/blob/main/src/sim.mjs', 'src/sim.mjs') + '　AIに渡す説明と道具：' + a(SRC + '/blob/main/src/core.mjs', 'src/core.mjs') + '</p>',
 '<p>コードは MIT License で公開しています。字の骨組みのデータだけは、' + a('https://kanjivg.tagaini.net/', 'KanjiVG') + '（© Ulrich Apel）をもとにした物で、CC BY-SA 3.0 です。</p>')

sec('care', '道具をつなぐ時に、気をつけること',
 '<p>同じしくみで、メールを送ることも、ファイルを消すこともできます。MCP の仕様には、こう書かれています。</p>',
 '<blockquote><p>Hosts must obtain explicit user consent before invoking any tool</p></blockquote>',
 '<p>AIのアプリは、道具を使う前に、使う人のはっきりした同意を得なければならない、という意味です。確認の画面が出たら、読んでから許可してください。</p>',
 '<p>道具の側も、AIが返した値をそのまま信じない作りにしています。筆のアプリは、1本の線が2メートルを超えると、動かす前に断ります。この断りは、試しの中でも実際に出ました。</p>')

sec('unknown', 'まだ分からないこと',
 ul('<b>回数</b>：条件ごとに3回ずつです。回数を増やすと、結果が変わるかもしれません。',
    '<b>ほかの道具</b>：試したのは、筆のアプリ1つだけです。ほかの道具でも、式を渡せばうまくいくかは、確かめていません。',
    '<b>本物の筆</b>：本物の線とは比べていません。'),
 '<p>この記事の記録の置き場所：' + a(TREE, 'GitHub の ai-kakizome フォルダ') + '</p>')
