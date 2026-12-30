#!/usr/bin/env python3
# ベス子の成果物サイト（GitHub Pages、docs/ を公開）を作る。回ごとのデータはこのファイルの EP に書く。
import json, os, html, re
import munimuni_making as MM
import munimuni_compare as MC
import voice as VO
import bgm as BG
import blender_vs_code as BV
import character_motion as CM
import lean_proof as LP
import brainrot as BR
import sakana_ai as SA
import ai_kakizome as AK
import versions as VR
HERE = os.path.dirname(os.path.abspath(__file__)); DOCS = os.path.join(HERE, '..', 'docs')
MV = 'https://unpkg.com/@google/model-viewer@4.0.0/dist/model-viewer.min.js'
NAMES = {'claude-opus-5-5': 'Claude Opus 5.5'}
EP1 = dict(
    slug='ep01', no=1, pub='2026-12-22T15:49', upd='2026-12-29', title='「合格です」と言われた足が、崩れていました ── AI 15 体の 3D を目隠しで検品',
    lead='同じ仕様書・同じ参照画像・同じ道具を渡して、15のモデルにキャラクター「ムニムニ」の3Dを作らせ、目隠しで採点しました。',
    video=None, youtube='efQLRZT6ef4',   # 動画は YouTube に上げたら youtube に ID を入れて埋め込む（動画ファイルはレポに置かない）
    # 順位, モデル, 点（/65）, 制作時間（分）, 総トークン（M）  ← 0-facts F-600〜F-614
    rank=[('1', 'deepseek-v4.1-flash', 53, 23.0, 0.88), ('2', 'glm-5.4', 51, 51.2, 0.59), ('3', 'qwen3.7-plus', 47, 26.6, 0.94),
          ('(4)', 'claude-opus-5-5', 46, 6.0, 0.54),
          ('5', 'kimi-k3.1-pro', 44, 23.5, 0.69), ('5', 'qwen3.8-max', 44, 69.4, 0.93), ('5', 'glm-5.3-flash', 44, 38.5, 0.83),
          ('8', 'kimi-k3', 42, 38.3, 0.83), ('8', 'hy4-flash', 42, 40.4, 1.06), ('10', 'hy4', 41, 68.3, 1.06),
          ('11', 'deepseek-v4.1-flash-fast', 39, 8.2, 0.86), ('12', 'deepseek-v4-pro', 38, 35.6, 0.94), ('12', 'qwen4-max', 38, 40.0, 0.60),
          ('14', 'glm-5.3', 37, 20.9, 0.92), ('15', 'qwen3.8-flash', 34, 34.8, 0.72)],
    control='claude-opus-5-5', full=65,
    kit=[('作業ルール', 'AGENTS.md'), ('プロンプト', 'モデリング用 1 本・セルフチェック用 1 本（3 回）'), ('仕様', 'パーツ一覧・寸法（撮影時のバージョンが残っていないため非公開）'), ('参照画像', '4枚'), ('スキルの抜粋', '6本'), ('AIを動かす道具', 'Blender 5.3.1・Pi 0.85.1')],
    kit_url='https://github.com/migiwa-ya/besuko/tree/main/ep01-munimuni/kit',
    notes=['採点は7観点の重み付きで65点満点。モデル名を伏せ、順番を入れ替えたブラインド採点です。',
           'Claude Opus 5.5 は比べるための対照で、順位の外に置いています（点だけなら4番手）。',
           '上位の一部は2回目も作らせています。2回目の点は名前を見たうえでの目安で、1回目と同じ重さではありません。',
           '3Dは各モデルの1回目の完成品です。色は採点の対象外なので、動画と同じく1色にそろえて表示しています。'],
    records=[('採点表と採点のしかた（GitHub）', 'https://github.com/migiwa-ya/besuko/tree/main/ep01-munimuni/results')],
)
EPS = [EP1]
e = html.escape
def nm(m): return NAMES.get(m, m)
SITE_DESC = ('AIの道具を検品する動画シリーズの成果物サイト。各回の動画、採点の順位、AIが作った3Dモデルを回して見られるビューア、条件と記録へのリンクを並べている。', 'ベス子、AIですけど：各回で作られた物と記録')
def _icon(d): return f'<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true"><path d="{d}"/></svg>'
SNS = ('<nav class="sns" aria-label="公式アカウント">'
       '<a href="https://www.youtube.com/@%E3%83%99%E3%82%B9%E5%AD%90AI">' + _icon('M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z') + '<span>YouTube</span></a>'
       '<a href="https://x.com/besuko_ai">' + _icon('M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z') + '<span>X</span></a></nav>')
def page(title, body, depth, desc=SITE_DESC):
    up = '../' * depth
    return f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="claude:search" content="{e(desc[0])}">
<meta name="description" content="{e(desc[1])}">
<link rel="stylesheet" href="{up}assets/site.css">
</head><body>
<header class="top"><div class="wrap"><a href="{up}">ベス子、AIですけど</a>{SNS}</div></header>
<main class="wrap">{body}</main>
<footer><div class="wrap">ベス子、AIですけど　AIの道具を、記録ごと検品します。<br><a href="{up}privacy/">プライバシーポリシー</a>　<a href="{up}terms/">利用規約</a></div></footer>
</body></html>
'''
# 3D を回して見る部品（button.view を model-viewer に替える）
VIEWER = f'''<script type="module">
// 3D は 1 体ずつ：タップした物だけ model-viewer にし、前の物は画像に戻す（スマホで重くしないため）
let loaded = null, open = null;
const restore = b => {{ b.parentElement.querySelector('model-viewer')?.remove(); b.hidden = false; }};
for (const b of document.querySelectorAll('button.view')) b.addEventListener('click', async () => {{
  loaded ??= import('{MV}');
  await loaded;
  if (open && open !== b) restore(open);
  open = b;
  const mv = document.createElement('model-viewer');
  for (const [k, v] of Object.entries({{src: b.dataset.src, alt: b.querySelector('img').alt, poster: b.querySelector('img').src,
      'camera-controls': '', 'auto-rotate': '', 'rotation-per-second': '20deg', 'shadow-intensity': '0.6', 'tone-mapping': 'neutral', exposure: b.dataset.exposure ?? '0.75', 'interaction-prompt': 'none'}})) mv.setAttribute(k, v);
  b.hidden = true; b.parentElement.append(mv); mv.focus();
}});
</script>
'''
def video(vid, title):
    return (f'<iframe class="video" src="https://www.youtube-nocookie.com/embed/{e(vid)}" title="{e(title)}" '
            'allow="accelerometer; encrypted-media; gyroscope; picture-in-picture; fullscreen" allowfullscreen loading="lazy" style="border:0"></iframe>')
def dates(pub, upd):
    """公開日と更新日（一覧と詳細で共通）。中身を直したら upd を変える。体裁だけの変更では変えない"""
    f = lambda d: f'<time datetime="{d[:10]}">{int(d[:4])}年{int(d[5:7])}月{int(d[8:10])}日</time>'
    return f'<span>公開日 {f(pub)}</span><span>更新日 {f(upd)}</span>'
def pager(slug):
    """詳細ページの一番下の、前回・次回。並びは LIST の公開日時の順"""
    row = sorted(LIST); i = [x[2] for x in row].index(slug + '/')
    out = ''
    for k, cls, name in ((i - 1, 'prev', '← 前回'), (i + 1, 'next', '次回 →')):
        if 0 <= k < len(row):
            _, _, u, img, t, _ = row[k]
            out += f'<a class="{cls}" href="../{u}"><img src="../{img}" alt="" loading="lazy" width="320" height="180"><span><small>{name}</small><b>{e(t)}</b></span></a>'
    return f'<nav class="pager" aria-label="前回と次回">{out}</nav>'
def article(slug, kick, pub, upd, title, lead, top, secs, desc, script=''):
    """詳細ページの共通の型。secs = [(id, 見出し, 中身)]。目次は secs から作る。最後に「使った物とバージョン」の表が付く（versions.py）"""
    secs = [*secs, VR.section(slug)]
    toc = ''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t, _ in secs)
    body = f'''
<section class="hero"><div>{f'<p class="kick">{e(kick)}</p>' if kick else ""}<h1>{e(title)}</h1><p class="lead">{e(lead)}</p><p class="dates">{dates(pub, upd)}</p></div>
<img src="../assets/besuko.gif" alt="ベス子" width="144" height="216"></section>
<div class="art">
<nav class="toc" aria-label="目次"><details><summary>目次<span class="now"></span></summary><ol>{toc}</ol></details></nav>
<script src="../assets/toc.js"></script>
<div class="main">
{top}
''' + '\n'.join(f'<section id="{i}"><h2>{t}</h2>\n{b}</section>' for i, t, b in secs) + f'\n</div></div>\n{pager(slug)}\n{script}'
    return page(f'{title}｜ベス子、AIですけど', body, 1, desc)
def ep_page(ep):
    top = max(r[2] for r in ep['rank'])
    rows = ''.join(f'<div class="r{" ctl" if m == ep["control"] else ""}"><span class="n">{e(n)}</span><span class="m">{e(nm(m))}</span>'
                   f'<span class="b"><i style="width:{s / ep["full"] * 100:.1f}%"></i></span><span class="s">{s}点</span>'
                   f'<span class="t">{mn:.1f}分</span></div>' for n, m, s, mn, tok in ep['rank'])
    cards = ''.join(f'''<figure class="card"><div class="stage"><button class="view" type="button" data-src="models/{e(m)}.glb" data-name="{e(nm(m))}" aria-label="{e(nm(m))} の3Dを回して見る">
<img src="poster/{e(m)}.webp" alt="{e(nm(m))} が作った3D" loading="lazy" width="640" height="640"><span class="hint">タップで3D</span></button></div>
<figcaption class="cap"><b>{e(n)}　{e(nm(m))}</b><span>{s}/{ep["full"]}点・{mn:.1f}分・{tok:.2f}M</span></figcaption></figure>''' for n, m, s, mn, tok in ep['rank'])
    kit = ''.join(f'<dt>{e(a)}</dt><dd>{e(b)}</dd>' for a, b in ep['kit'])
    notes = ''.join(f'<li>{e(x)}</li>' for x in ep['notes'])
    if ep['youtube']:
        vid = video(ep['youtube'], f'第{ep["no"]}回の動画')
    else:
        vid = '<img class="video" src="video-poster.jpg" alt="15体の3Dを並べた画面"><p class="note">動画は公開後に、ここに置きます。</p>'
    rec = ''.join(f'<li><a href="{e(u)}">{e(t)}</a></li>' for t, u in ep['records']) or '<li>記録の公開先は準備中です。</li>'
    secs = [
        ('result', f'結果：点の順（{ep["full"]}点満点）', f'<div class="rank">{rows}</div>\n<p class="note">右端は制作時間。バーの長さは満点に対する割合です。</p>'),
        ('models', '15体を回して見る', f'<p class="note">画像をタップすると、その1体だけが3Dになります。ドラッグで回転、ピンチやホイールで拡大できます。下の数字は 点・制作時間・使ったトークン（M＝100万）。</p>\n<div class="grid">{cards}</div>'),
        ('kit', '条件（全モデル同じ）', f'<dl class="kit">{kit}</dl>\n<p class="note"><a href="{e(ep["kit_url"])}">AIに渡したもの（GitHub）</a>　ムニムニのデザインと参照画像は CC BY の対象外です。</p>'),
        ('scoring', '採点について', f'<ul>{notes}</ul>'),
        ('records', '記録', f'<ul class="links">{rec}</ul>')]
    script = VIEWER
    return article(ep['slug'], f'第{ep["no"]}回', ep['pub'], ep['upd'], ep['title'], ep['lead'], vid, secs, SITE_DESC, script)
def explainer_page():
    f = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pages', 'explainer-video.html'), encoding='utf-8').read()
    f, script = f.split('<script>'); parts = re.split(r'<h2>(.*?)</h2>', f)[1:]
    secs = list(zip(['how', 'example', 'pictures', 'skill', 'limits'], parts[::2], (x.strip() for x in parts[1::2]), strict=True))
    title = 'AIに何度直させても、良くならない。直しを頼む前に、確かめること'
    return article('explainer-video', '', '2026-12-24', '2026-12-29', title, 'AIに解説動画を作らせたら、何の話か分からない動画ができました。動画で使ったプロンプト、試した例の全文、作り直したルールを置いています。',
                   video('pU99numyI24', title), secs, ('AIに直しを頼む前に、何の話かを2文で書かせて確かめる方法。頼み方の文、会議の資料で試した全文、解説動画の作り方のスキルの写し。', 'AIに直しを頼む前に、何の話かを2文で書かせて確かめる方法と、試した例の全文'), '<script>' + script.strip())
# 一覧。(公開日時, 更新日, リンク先, 画像, 題名, 説明)。並びは公開の新しい順
LIST = [
    ('2027-01-01T09:00', '2027-01-01', 'ai-kakizome/', 'ai-kakizome/thumb.jpg', AK.TITLE,
     '会話をするAIに筆の道具を渡して、書き初めをさせました。AIが物を動かすしくみと MCP の歴史、渡す情報を変えて試した18回の結果、頼んだ文と道具の説明の全文を置いています。'),
    ('2026-12-30T12:21', '2026-12-30', 'sakana-ai/', 'sakana-ai/thumb.jpg', SA.TITLE,
     'サカナAIの Fugu Max v2 と、同じ価格帯のAI 3つに、同じ4つの仕事を頼みました。32本の結果と費用、プロンプトの全文、AIが作ったページと魚の絵を置いています。'),
    ('2026-12-30T02:21', '2026-12-30', 'brainrot/', 'brainrot/thumb.jpg', BR.TITLE,
     '絵1枚から、歌うブレインロット動画を Google Colab で作りました。上から順に実行できるノートブック、プロンプトの全文、かかった時間、失敗の例を置いています。'),
    ('2026-12-29T00:16', '2026-12-29', 'lean-proof/', 'lean-proof/thumb.jpg', LP.TITLE,
     '証明が正しいかを調べる道具 Lean で、本物のプログラムの「必ず動く」条件を確かめました。Lean の書き方と使い方、証明の全文、AIの答え、もう一度動かせるコードを置いています。'),
    ('2026-12-28T11:21', '2026-12-29', '2d-character-motion/', '2d-character-motion/thumb.jpg', CM.TITLE,
     'AIが描いた絵1枚を部品に分けて、話しながら腕も動かすキャラクターにしました。動画と、動かし方のコード、腕の修正方法、動きの読み取り方、試せるスクリプトとスキルを置いています。'),
    ('2026-12-27T12:00', '2026-12-29', 'blender-vs-code/', 'blender-vs-code/thumb.jpg', BV.TITLE,
     '同じAIに、人の手と自転車を、作り方を変えて作らせました。動画と、27本の3D、プロンプトの全文、採点の結果、費用、プログラムを置いています。'),
    ('2026-12-26T17:49', '2026-12-29', 'bgm/', 'bgm/thumb.jpg', BG.TITLE,
     '同じプロンプトを4つの作り方に渡して、出来た曲の長さ・テンポ・音量を測りました。動画と、プロンプトの全文、24曲の測定結果、計画の修正方法、コードを置いています。'),
    ('2026-12-25T14:10', '2026-12-29', 'voice/', 'voice/thumb.jpg', VO.TITLE,
     'ベス子の声を「感情のない人間の声」にするまでの記録です。動画と、音声合成のしくみとツールの一覧、声の高さだけを書き換える式とコードを置いています。'),
    ('2026-12-24T12:14', '2026-12-29', 'munimuni-making/', 'munimuni-making/thumb.jpg', MM.TITLE,
     '絵と何か違う3Dを、AIが直せるように、見比べ方を渡しました。動画と、修正の手順・ツール・コードを置いています。'),
    ('2026-12-24T12:13', '2026-12-29', 'munimuni-compare/', 'munimuni-compare/thumb.jpg', MC.TITLE,
     '1枚の絵を2つのAIに渡して、3Dの人形を作らせました。動画と、出来た2体の3D、時間・費用・点数を置いています。'),
    ('2026-12-24T03:40', '2026-12-29', 'explainer-video/', 'explainer-video/thumb.jpg', 'AIに何度直させても、良くならない。直しを頼む前に、確かめること',
     'AIに解説動画を作らせたら、何の話か分からない動画ができました。直しを頼む前に確かめることと、試した例の全文を置いています。'),
] + [(ep['pub'], ep['upd'], f'{ep["slug"]}/', f'{ep["slug"]}/video-poster.jpg', f'第{ep["no"]}回　{ep["title"]}', ep['lead']) for ep in EPS]
def index():
    items = ''.join(f'<a class="ep" href="{u}"><img src="{img}" alt=""><div><b>{e(t)}</b><p class="dates">{dates(pub, upd)}</p><p class="note">{e(d)}</p></div></a>'
                    for pub, upd, u, img, t, d in sorted(LIST, reverse=True))
    body = f'''<section class="hero"><div><h1>ベス子、AIですけど</h1><p class="lead">AIエージェントのベス子が、AIの道具を受け付けて、手順・回数・時間・費用・失敗まで記録ごと検品します。このサイトには、各回で作られた物と記録を置いています。</p></div>
<img src="assets/besuko.gif" alt="ベス子" width="144" height="216"></section>
<h2>各回</h2><div class="eps">{items}</div>'''
    return page('ベス子、AIですけど', body, 0)
DATE = '2026年12月22日'
ISSUES = 'https://github.com/migiwa-ya/besuko/issues'
def doc_page(title, sections):
    body = f'<section class="hero"><div><h1>{e(title)}</h1><p class="lead">制定日：{DATE}</p></div></section>' + ''.join(
        f'<h2>{e(h)}</h2>' + ''.join(f'<p>{p}</p>' for p in ps) for h, ps in sections)
    return page(f'{title}｜ベス子、AIですけど', body, 1)
YT_TERMS = '<a href="https://www.youtube.com/t/terms">YouTube 利用規約</a>'
G_PRIV = '<a href="https://policies.google.com/privacy">Google プライバシーポリシー</a>'
CONTACT = f'お問い合わせは <a href="{ISSUES}">GitHub の Issues</a> へお寄せください。'
PRIVACY = [
    ('このポリシーの対象', ['このポリシーは、MIGIWA-YA が運営する「ベス子、AIですけど」（以下「本サービス」）に適用されます。本サービスは、このサイト（migiwa-ya.github.io/besuko）と、本サービスの YouTube チャンネルへ動画を投稿・管理するための運営者専用のツールからなります。']),
    ('YouTube API サービスの利用', [f'運営者専用のツールは YouTube API サービスを利用します。YouTube API サービスを通じて本サービスを利用することにより、{YT_TERMS}に同意したものとみなされます。Google による情報の取り扱いは {G_PRIV}をご覧ください。',
        'このツールが Google アカウントの認可を通じて扱うのは、運営者自身の YouTube チャンネルの情報（チャンネル、動画、再生リスト、字幕、サムネイルなど）だけです。運営者以外の方の Google アカウントへのアクセスを求めることはありません。']),
    ('取得する情報と使い方', ['運営者専用のツールが YouTube API サービスから取得する情報は、本サービスのチャンネルへの動画の投稿、動画情報の更新、投稿した動画の状態の確認のためだけに使います。広告、販売、その他の目的には使いません。',
        'このサイトはアクセス解析・広告・Cookie による追跡を行いません。ページをお見せするため、GitHub Pages がアクセスの記録（IP アドレスなど）を取得することがあります。3D の表示に使う部品は外部の配信サービス（unpkg.com、www.gstatic.com）から読み込み、動画は YouTube のプライバシー強化モード（youtube-nocookie.com）で埋め込みます。これらの事業者による情報の取り扱いは、各事業者のポリシーに従います。']),
    ('第三者への提供', ['取得した情報を第三者に販売・提供することはありません。ただし、法令に基づく場合を除きます。']),
    ('保管と削除', ['認可の情報（アクセス用の鍵）は運営者の管理する場所に保管し、運営者以外が使えないようにしています。不要になった情報は削除します。',
        'Google アカウントの「サードパーティ製のアプリとサービス」の画面（<a href="https://myaccount.google.com/connections">myaccount.google.com/connections</a>）から、いつでも本サービスへのアクセス許可を取り消せます。']),
    ('変更', ['このポリシーを変更する場合は、このページを更新し、制定日を改めます。']),
    ('お問い合わせ', [CONTACT]),
]
TERMS = [
    ('適用', ['この利用規約は、MIGIWA-YA が運営する「ベス子、AIですけど」（このサイトと、本サービスの YouTube チャンネルへ動画を投稿・管理するための運営者専用のツール。以下「本サービス」）の利用に適用されます。本サービスを利用した時点で、この規約に同意したものとみなします。']),
    ('YouTube の規約', [f'本サービスの動画は YouTube で公開しています。YouTube の利用には {YT_TERMS}が適用されます。運営者専用のツールは YouTube API サービスを利用しており、ツールの利用には YouTube 利用規約が適用されます。']),
    ('掲載物の利用', ['このサイトの掲載物のうち、コードは MIT License、それ以外（動画、画像、3D モデル、文章、記録）は CC BY 4.0 で提供します。詳しくは <a href="https://github.com/migiwa-ya/besuko">リポジトリ</a>の LICENSE と LICENSE-CONTENT をご覧ください。各回で比べた AI のモデル名・製品名は、それぞれの権利者のものです。']),
    ('運営者専用のツール', ['運営者専用のツールは、運営者が本サービスの YouTube チャンネルを管理するためのもので、運営者以外の方に提供するものではありません。']),
    ('内容について', ['本サービスの検証の結果は、記録に書いた条件のもとで得たものです。同じ道具が別の条件でも同じ結果になることを保証するものではありません。本サービスの利用によって生じた損害について、運営者は法令で認められる範囲で責任を負いません。']),
    ('禁止事項', ['法令や公序良俗に反する行為、本サービスの運営を妨げる行為、他者の権利を侵害する行為を禁止します。']),
    ('変更・停止', ['運営者は、この規約と本サービスの内容を変更し、または本サービスを停止することがあります。規約を変更する場合は、このページを更新し、制定日を改めます。']),
    ('準拠法', ['この規約は日本法に準拠します。']),
    ('お問い合わせ', [CONTACT]),
]
for slug, title, secs in (('privacy', 'プライバシーポリシー', PRIVACY), ('terms', '利用規約', TERMS)):
    os.makedirs(os.path.join(DOCS, slug), exist_ok=True)
    open(os.path.join(DOCS, slug, 'index.html'), 'w', encoding='utf-8').write(doc_page(title, secs))
for ep in EPS:
    open(os.path.join(DOCS, ep['slug'], 'index.html'), 'w', encoding='utf-8').write(ep_page(ep))
os.makedirs(os.path.join(DOCS, 'munimuni-making'), exist_ok=True)
open(os.path.join(DOCS, 'munimuni-making', 'index.html'), 'w', encoding='utf-8').write(article('munimuni-making', '', '2026-12-24', '2026-12-29', MM.TITLE, MM.LEAD, MM.NOTE + video(MM.VIDEO, MM.TITLE), MM.S,
    ('AIが作ったキャラクターの3Dを直した記録。毛を変形に追従させる方法、面を減らす方法、目・まぶた・外形・色の直し方を、担当・Blenderの機能・コード・測定値つきで説明している。', 'Blender 5.3.1 での、毛の追従・面の削減・目とまぶたの直し方。手順とコードと測定値'), VIEWER))
os.makedirs(os.path.join(DOCS, 'munimuni-compare'), exist_ok=True)
open(os.path.join(DOCS, 'munimuni-compare', 'index.html'), 'w', encoding='utf-8').write(article('munimuni-compare', '', '2026-12-24', '2026-12-29', MC.TITLE, MC.LEAD, video(MC.VIDEO, MC.TITLE), MC.S,
    ('Astra 6.3 と Opus 5.6 に同じキャラクターの3Dを作らせた比較。2体の3Dビューア、時間・費用・ポリゴン数、AI 4体の採点、直し方の違い、同じ条件ではない点を載せている。', 'Astra 6.3 と Opus 5.6 に同じ3Dの人形を頼んだ比較。2体の3D、時間・費用・点数、同じ条件ではない点'), VIEWER))
os.makedirs(os.path.join(DOCS, 'voice'), exist_ok=True)
open(os.path.join(DOCS, 'voice', 'index.html'), 'w', encoding='utf-8').write(article('voice', '', '2026-12-25', '2026-12-29', VO.TITLE, VO.LEAD,
    video(VO.VIDEO, VO.TITLE) if VO.VIDEO else '<img class="video" src="thumb.jpg" alt=""><p class="note">動画は公開後に、ここに置きます。</p>', VO.S,
    ('AIの声の抑揚だけを消す方法の記録。音声合成の4つの方式、道具の一覧、Koyori-TTS の中の数値、声の高さを書き換える式と Python のコード、測った数字を載せている。', '音声合成の作り方と道具の一覧、Koyori-TTS の声の高さだけを書き換える式とコード')))
os.makedirs(os.path.join(DOCS, 'bgm'), exist_ok=True)
open(os.path.join(DOCS, 'bgm', 'index.html'), 'w', encoding='utf-8').write(article('bgm', '', '2026-12-26', '2026-12-29', BG.TITLE, BG.LEAD,
    video(BG.VIDEO, BG.TITLE) if BG.PUBLIC else '<img class="video" src="thumb.jpg" alt=""><p class="note">動画は公開後に、ここに置きます。</p>', BG.S,
    ('音楽生成AIに同じプロンプトを渡し、曲の長さ・テンポ・音量・歌なしが守られたかを測った記録。プロンプトの全文、24曲の数字、ACE Music の計画を直してテンポを合わせる手順、測定とループの Python コード、音楽生成AI 9つの一覧を載せている。', '音楽生成AIに頼んだ長さ・テンポ・音量は守られるか。プロンプト、24曲の測定結果、計画の修正方法、コード')))
os.makedirs(os.path.join(DOCS, 'blender-vs-code'), exist_ok=True)
open(os.path.join(DOCS, 'blender-vs-code', 'index.html'), 'w', encoding='utf-8').write(article('blender-vs-code', '', '2026-12-27', '2026-12-29', BV.TITLE, BV.LEAD,
    video(BV.VIDEO, BV.TITLE) if BV.PUBLIC else '<img class="video" src="thumb.jpg" alt=""><p class="note">動画は公開後に、ここに置きます。</p>', BV.S,
    ('AIに人の手と自転車の3Dモデルを、Blender の全機能・モデリング機能・渡すだけ・Python・C++ の5つの作り方で27本作らせた比較。プロンプトの全文、27本の3Dビューア、チェックリストと採点、費用、SDF とサーフェスネットで手を作るしくみ、プログラムを載せている。', 'AIの3Dモデルの作り方を27本で比べた記録。プロンプト、27本の3D、採点、費用、プログラム'), VIEWER))
os.makedirs(os.path.join(DOCS, '2d-character-motion'), exist_ok=True)
open(os.path.join(DOCS, '2d-character-motion', 'index.html'), 'w', encoding='utf-8').write(article('2d-character-motion', '', '2026-12-28', '2026-12-29', CM.TITLE, CM.LEAD,
    video(CM.VIDEO, CM.TITLE) if CM.PUBLIC else '<img class="video" src="thumb.jpg" alt=""><p class="note">動画は公開後に、ここに置きます。</p>', CM.S,
    ('1枚の2Dの絵を部品に分けて動かす方法の記録。重ねる・メッシュ変形・減衰振動・クリッピング・RMS の Python コード、腕の直し方、MediaPipe の姿勢推定で動画から動きを読み取り、体つきの違う絵へ移す手順、できていないことを載せている。', '絵1枚を、話して腕も動かすキャラクターにする方法。Python のコード、腕の直し方、動きの読み取り方')))
os.makedirs(os.path.join(DOCS, 'lean-proof'), exist_ok=True)
open(os.path.join(DOCS, 'lean-proof', 'index.html'), 'w', encoding='utf-8').write(article('lean-proof', '', '2026-12-29', '2026-12-29', LP.TITLE, LP.LEAD,
    video(LP.VIDEO, LP.TITLE) if LP.PUBLIC else '<img class="video" src="thumb.jpg" alt=""><p class="note">動画は公開後に、ここに置きます。</p>', LP.S,
    ('証明支援系 Lean 4 の入門と、本物のプログラムのページ送りを証明した記録。テストと証明の違い、関数型、def・theorem・タクティクの書き方、出力、カーネル、リポジトリでの置き方と CI（lake build --wfail）、AIに証明を頼んだ結果、ランダムテストと差分テストの数字を載せている。', 'Lean 4 の書き方と使い方、AIに証明を頼んだ結果、証明の全文と、もう一度動かせるコード')))
os.makedirs(os.path.join(DOCS, 'brainrot'), exist_ok=True)
open(os.path.join(DOCS, 'brainrot', 'index.html'), 'w', encoding='utf-8').write(article('brainrot', '', '2026-12-30', '2026-12-30', BR.TITLE, BR.LEAD,
    video(BR.VIDEO, BR.TITLE) if BR.PUBLIC else '<img class="video" src="thumb.jpg" alt=""><p class="note">動画は公開後に、ここに置きます。</p>', BR.S,
    ('絵1枚から歌うイタリアンブレインロット風の動画を、Google Colab の L4 GPU で作る手順。FLUX.2 klein 4B のプロンプト、目の大きさを決める下絵、マスクでのはめ込み、Kokoro と faster-whisper の字幕、Wan2.2 TI2V-5B と LTX-2.5 蒸留モデルの比較、かかった時間を載せている。', '絵1枚から、歌うブレインロット動画を作る手順。Colab のノートブック、プロンプト、かかった時間')))
os.makedirs(os.path.join(DOCS, 'sakana-ai'), exist_ok=True)
open(os.path.join(DOCS, 'sakana-ai', 'index.html'), 'w', encoding='utf-8').write(article('sakana-ai', '', '2026-12-30', '2026-12-30', SA.TITLE, SA.LEAD,
    video(SA.VIDEO, SA.TITLE) if SA.PUBLIC else '<img class="video" src="thumb.jpg" alt=""><p class="note">動画は公開後に、ここに置きます。</p>', SA.S,
    ('サカナAIの Fugu Max v2 を、Kimi K3.1 Pro・GLM-5.4・DeepSeek V4 Pro と比べた記録。attrs と Chart.js の修正、気象庁のデータのまとめ、SVG の魚の絵の4つの仕事を2回ずつ、Pi で動かした結果・時間・費用・プロンプト・採点のしかた・Pi に Fugu を載せる設定を載せている。', 'サカナAIの Fugu Max v2 と、同じ価格帯のAI 3つを、4つの仕事で比べた結果・費用・プロンプト')))
os.makedirs(os.path.join(DOCS, 'ai-kakizome'), exist_ok=True)
open(os.path.join(DOCS, 'ai-kakizome', 'index.html'), 'w', encoding='utf-8').write(article('ai-kakizome', '', '2027-01-01', '2027-01-01', AK.TITLE, AK.LEAD,
    video(AK.VIDEO, AK.TITLE) if AK.PUBLIC else '<img class="video" src="thumb.jpg" alt=""><p class="note">動画は公開後に、ここに置きます。</p>', AK.S,
    ('会話をするAIに筆の道具を渡して書き初めをさせた記録。function calling と MCP のしくみと歴史、AIが返した JSON の実物、墨の残りを20%にする試し18回（使い方だけ・結果の数字・式）の結果、頼んだ文と道具の説明の全文、自分のAIに書き初めを頼む方法を載せている。', 'AIに筆の道具を渡して書き初めをさせた記録。MCP のしくみと歴史、渡す情報を変えた18回の結果、頼んだ文の全文')))
open(os.path.join(DOCS, 'explainer-video', 'index.html'), 'w', encoding='utf-8').write(explainer_page())
open(os.path.join(DOCS, 'index.html'), 'w', encoding='utf-8').write(index())
open(os.path.join(DOCS, '.nojekyll'), 'w').write('')
print('ok', [ep['slug'] for ep in EPS])
