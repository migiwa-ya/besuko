# BGMの回のページの中身。build_site.py が読み込んで docs/bgm/index.html を作る。
import csv, os
from munimuni_making import code, fig, ul, ol, spec
from voice import table, a
TITLE = 'AIに「45秒のBGM」を頼んだら、何秒の曲が来たか'
LEAD = '使ったプロンプトの全文、24曲を測った数字、AIが書いた計画の直し方、測るコードとつなぐコード、音楽生成AI 9つの一覧を置いています。'
VIDEO = '0SM4gCJNjxo'
PUBLIC = False   # 動画を公開したら True
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bgm')
GH = 'https://github.com/migiwa-ya/besuko/tree/main/bgm'
S = []
def read(*p): return open(os.path.join(ROOT, *p), encoding='utf-8').read()
def prompt(n): return code(read('prompts', n + '.txt').strip(), None).replace('<code', '<code style="white-space:pre-wrap;overflow-wrap:anywhere"', 1)
def sec(i, t, *b): S.append((i, t, ''.join(b)))

sec('summary', '分かったこと',
 ul('<b>文章に書いただけの長さは、当てになりません。</b>YuE2 以外の作り方では、18曲のうち17曲が45秒の±10%に入りました。ACE Music と Codex には、長さを設定でも渡しています。文章だけで頼んだ YuE2 の6曲は、約71秒から約301秒でした。',
    '<b>テンポは、AIが書いた計画を見ると、外れた所が分かることがあります。</b>92 BPM と頼んだのに約118で来た曲は、計画に120と書かれていました。92に直すと、約92の曲になりました。',
    '<b>「静かに一定」は、守られないことがあります。</b>3秒ごとの音量の差が6 LU 以内だったのは、24曲中17曲でした。同じプロンプトでも、回によって変わりました。',
    '<b>同じシードでも、同じ曲になるとは限りません。</b>ACE Music は、借りたサーバーを借り直すと、別の曲になりました。気に入った曲は、ファイルを残します。'))

sec('methods', '音楽生成AIのしくみ',
 '<p>文章を曲に変えるAIは、途中で何を作るかで、おもに3つに分けられます。</p>',
 table(('方式', 'しくみ'),
  ('自己回帰', '短い音のかけらに番号（トークン）を付け、前から順に書く。文章を書くAI（LLM）と同じやり方'),
  ('拡散モデル', 'ランダムなノイズを、少しずつ曲の形に近づける'),
  ('先に計画を書く', 'テンポやメロディを文字や楽譜で決め、それを見ながら音にする')),
 fig('plan', '文章から、テンポ・長さ・楽譜の計画を作り、計画から波形を作る図', '「先に計画を書く」方式。動画の1章から。'),
 '<p class="note">分け方は' + a('https://arxiv.org/html/2610.38252v1', '解説論文（arXiv 2610.38252）') + 'を参考にしました。論文には、隠した所を並べて埋める方式もあります。1つの道具が、いくつかの方式を組み合わせることもあります。</p>')

sec('tools', '音楽生成AI 9つの一覧',
 '<p>2026年12月26日に、公式の資料で確認した内容です。方式の欄は、公式の説明を読んでこの番組が当てはめました。条件は変わることがあるので、使う前に配布元で確かめてください。</p>',
 table(('名前', '方式', '歌なし', '長さの指定'),
  (a('https://huggingface.co/ACE-Music/ACE-Music-V1-Flash', 'ACE Music v1 Flash') + '（試した）', '先に計画を書く。トークンを書いた後、拡散モデルが音にする', 'できる', '設定で渡せる'),
  (a('https://huggingface.co/m-a-p/YuE2-3B', 'YuE2') + '（試した）', '先に計画（楽譜）を書く', '公式の手順でできる', '渡す設定が見つからない'),
  (a('https://deploymentsafety.openai.com/sound', 'ChatGPT・Codex の音の生成') + '（Codex で試した）', '非公開', 'できる', '設定で渡せる'),
  (a('https://huggingface.co/MiniMaxAI/MiniMax-Music3', 'MiniMax Music 3'), '自己回帰と、ノイズから作る方式の組み合わせ', '指定あり（1曲全部は未確認）', '例はある（正確さは未確認）'),
  (a('https://huggingface.co/stabilityai/stable-audio-3-medium', 'Stable Audio 3'), '拡散モデル', '聞き取れる歌は作らない', 'できる'),
  (a('https://magenta.withgoogle.com/magenta-realtime-3', 'Magenta RealTime 3'), '自己回帰。演奏を聞きながら続ける', 'おもに歌なしで学習', '流し続ける型'),
  (a('https://aistudio.google.com/docs/music-generation', 'Lyria 4'), '非公開', 'プロンプトで頼む', 'プロンプトで頼む（約45秒〜5分）'),
  (a('https://suno.com/pricing', 'Suno v6.1'), '非公開', '未確認', '未確認'),
  (a('https://elevenlabs.io/docs/api-reference/music/compose-detailed.md', 'ElevenLabs Music'), '非公開', 'できる', 'できる（3秒〜10分）')),
 '<p>試したのは、新しい支払いがなく、動画で使える物から選んだ3つと、自作のプログラムです。</p>')

sec('prompts', '使ったプロンプト（全文）',
 '<p>3つとも前半は同じで、後半で曲の感じを変えています。どの作り方にも同じ文を渡しました。自作のプログラムだけは、この文を設計の指示として、AI（Claude）がコードを書きました。</p>',
 '<h3>検品室（100 BPM）</h3>', prompt('inspection-room'),
 '<h3>夜の事務所</h3>', prompt('night-office'),
 '<h3>真顔の行進（92 BPM）</h3>', prompt('deadpan-march'),
 '<p>ACE Music と Codex には、文章に加えて、45秒を設定でも渡しました。YuE2 には長さを渡す設定が見つからず、文章だけです。1つのプロンプトで2回ずつ作り、選び直していません。</p>')

rows = list(csv.reader(open(os.path.join(ROOT, 'results.csv'), encoding='utf-8')))[1:]
f1 = lambda v: f'{float(v):.1f}'
def row(r):
    t, q, n, s, so, _, b, bo, g, go = r
    return (t.replace(' v1 Flash', '').replace('の音の生成', ''), q, n, f'{f1(s)}　{so}', '—' if b == '—' else f'{f1(b)}　{bo}', (g if '測' in g else f1(g)) + f'　{go}')
sec('results', '24曲の数字',
 table(('作り方', 'プロンプト', '回', '長さ（秒）', 'テンポ（BPM）', '音量の差（LU）'), *map(row, rows)),
 '<p class="note">「夜の事務所」は拍のない曲を頼んだので、テンポは測っていません。Codex の「夜の事務所」の2回目は、ほぼ無音の区間があり、差を数字にできなかったので×にしました。</p>',
 fig('length', 'YuE2 の6曲の長さ。約71秒から約301秒まで、45秒の線を越えて伸びている', '文章だけで長さを頼んだ YuE2 の6曲。赤い線が45秒。'),
 '<p>' + a('https://github.com/migiwa-ya/besuko/blob/main/bgm/results.csv', '数字の表（CSV）') + '</p>')

sec('measure', '測り方とコード',
 table(('測る物', '測り方', '守ったと数える線'),
  ('長さ', 'ファイルの長さ', '45秒の±10%'),
  ('テンポ', '音の立ち上がりから拍を拾い、間隔の中央値で決める。半分と2倍は同じ速さと数える', '頼んだ BPM の±5%'),
  ('音量の差', '始めの45秒を3秒ごとに測り、最大と最小の差を取る。始めと最後の3秒は除く', '6 LU 以内')),
 '<p>テンポと音量の線は測る前に、長さの線は1回目の結果を見た後に決めました。LU は、人の耳に合わせた音量の単位です。</p>',
 code(read('measure_bgm.py')), '<p>使うときは、頼んだ長さとテンポを渡します。</p>', code('$ python measure_bgm.py march.flac --sec 45 --bpm 92\n長さ   44.2 秒 ○\nテンポ 117.5 BPM ×\n音量差 3.1 LU ○'),
 '<p>これは、テンポが外れた ACE Music の「真顔の行進」（1回目）の結果です。</p>')

sec('plan', '計画を直して、テンポを合わせる',
 '<p>ACE Music は、音を作る前に、計画を文字で書きます。上の外れた曲の計画です（曲の説明の欄は省いています）。</p>',
 code('bpm: 120\nduration: 45\nkeyscale: E minor\nlanguage: unknown\ntimesignature: 2', None),
 '<p>92 BPM と頼んだのに、120と書かれていました。音にする所ではなく、計画を書く所でずれていたので、この数字を直します。</p>',
 ol('計画だけを書かせる。', '計画の <code>bpm</code> を直す。', '直した計画と、同じシードで曲を作る。'),
 code('acemusic plan "$(cat prompts/deadpan-march.txt)" --duration 45 --seed 2029505110 -o plan.yaml\nsed -i "s/^bpm: .*/bpm: 92/" plan.yaml\nacemusic run "$(cat prompts/deadpan-march.txt)" --duration 45 --seed 2029505110 --plan plan.yaml -o march.flac'),
 '<p>逆に、120へ変える試験もしました。3つのシードの6曲とも、計画の数字の±5%に入りました。</p>',
 table(('シード', 'もとの計画', '92にした曲', '120にした曲'),
  ('2029505110', '120', '約92', '約118（もとの計画のまま）'), ('2789984017', '91', '約92', '約123'), ('2944272309', '91', '約92', '約118')),
 '<p>ただし、1つ目のシードで92に直した曲は、長さが45.0秒から39.9秒に縮みました。1つ直したら、全部を測り直してください。</p>',
 '<p class="note">確かめたのは acemusic 0.4.1、Google Colab の L4 です。入れ方は' + a('https://huggingface.co/ACE-Music/ACE-Music-V1-Flash', '配布ページ') + 'にあります。</p>')

sec('seed', 'シードと、同じ曲がもう一度出るか',
 '<p>シードは、乱数の始まりを決める番号です。</p>',
 table(('作り方', '試したこと', '結果'),
  ('自作のプログラム', 'もう1回動かす', '3曲とも、ファイルが完全に同じ'),
  ('ACE Music', '同じサーバーで、同じシード', 'シード2つとも、完全に同じ音'),
  ('ACE Music', '借り直したサーバーで、同じシード', '3曲とも、別の曲。理由は確かめていない'),
  ('YuE2', '借り直したサーバーで、同じシード', '長さとトークンの数は3曲とも同じ。音は比べていない'),
  ('Codex', '同じプロンプトでもう1回（シードは渡せない）', '3曲とも、別の曲')))

sec('vocals', '歌が入っていないかの確かめ方',
 ol('音源分離（Demucs htdemucs）で声だけを取り出し、曲全体より20 LU 以上小さいかを見る。', '文字起こしのAI（Whisper large-v3）に聞かせ、言葉が出るかを見る。', '声のない曲にも同じ検査をして、比べる。', '決まらない曲は、人が聞いて決める。'),
 '<p>3つ目が大事です。計算で作った、声のない曲からも、「Thank you for watching.」という言葉が出ました。文字起こしに言葉が出ただけでは、歌が入っているとは言えません。声の疑いなしと言えたのは、1回目の12曲のうち8曲でした。</p>')

sec('loop', '曲をつないで、動画に入れる',
 '<p>選んだ曲は39.6秒でした。動画には足りないので、音がよく似た2か所を探し、10.8秒から20.4秒までの9.6秒を繰り返しました。100 BPM の16拍ぶんです。</p>',
 fig('loop', '波形の10.8秒から20.4秒までを切り出し、横に並べて繰り返す図', '9.6秒の部分を、繰り返してつなぐ。'),
 code(read('loop_bgm.py')),
 spec(('曲', 'ACE Music v1 Flash「検品室」（1回目）'), ('声との差', '曲を約10 LU 小さく'), ('曲を止める所', '音の見本を聞かせる所'), ('新しい支払い', '0円')),
 '<p>声と曲の大きさは、同じ測り方で比べます。モノラルの声とステレオの曲を、そのまま比べると、差がずれます。</p>')

sec('limits', 'まだ分からないこと',
 ul('それぞれ2回ずつ作った結果です。どのAIが上手かの順位ではありません。', 'YuE2 とほかの道具では、長さの渡し方が違います。YuE2 が長さを守れない道具だという意味ではありません。', '曲を選んだのは1人です。', 'とても静かな曲は、少しの変化でも音量の差が大きく出ます。Codex の「夜の事務所」がそうでした。', '最新の道具を全部試したわけではありません。調べたのは9つ、試したのは自作を入れて4つです。'))

sec('credits', '使った物と条件',
 ul('音楽生成：ACE Music v1 Flash（動画のBGMも）、YuE2、Codex の音の生成、自作のプログラム', '測定：librosa、pyloudnorm、Demucs、Whisper large-v3', '音声合成：Koyori-TTS'),
 '<p>作った曲のファイルは、このサイトには置いていません。動画の中の曲と声には、それぞれの道具の条件が適用されるので、このサイトの CC BY 4.0 の対象外です。このページのコードは MIT License です。</p>',
 '<p>' + a(GH, 'プロンプト・数字・コードのファイル（GitHub）') + '</p>')
