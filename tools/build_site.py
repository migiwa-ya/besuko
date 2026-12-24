#!/usr/bin/env python3
# ベス子の成果物サイト（GitHub Pages、docs/ を公開）を作る。回ごとのデータはこのファイルの EP に書く。
import json, os, html
import munimuni_making as MM
HERE = os.path.dirname(os.path.abspath(__file__)); DOCS = os.path.join(HERE, '..', 'docs')
MV = 'https://unpkg.com/@google/model-viewer@4.0.0/dist/model-viewer.min.js'
NAMES = {'claude-opus-5-5': 'Claude Opus 5.5'}
EP1 = dict(
    slug='ep01', no=1, title='「合格です」と言われた足が、崩れていました ── AI 15 体の 3D を目隠しで検品',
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
    kit=[('作業規則', 'AGENTS.md'), ('指示文', '造形 1 本・自己点検 1 本（3 回）'), ('仕様', '部品表・寸法（撮影時の版が残っていないため非公開）'), ('参照画像', '4枚'), ('スキルの抜粋', '6本'), ('AIを動かす道具', 'Blender 5.3.1・Pi 0.85.1')],
    kit_url='https://github.com/migiwa-ya/besuko/tree/main/ep01-munimuni/kit',
    notes=['採点は7観点の重み付きで65点満点。モデル名を伏せ、順番を入れ替えた目隠しの採点です。',
           'Claude Opus 5.5 は比べるための対照で、順位の外に置いています（点だけなら4番手）。',
           '上位の一部は2回目も作らせています。2回目の点は名前を見たうえでの目安で、1回目と同じ重さではありません。',
           '3Dは各モデルの1回目の完成品です。色は採点の対象外なので、動画と同じく1色にそろえて表示しています。'],
    records=[('採点表と採点のしかた（GitHub）', 'https://github.com/migiwa-ya/besuko/tree/main/ep01-munimuni/results')],
)
EPS = [EP1]
e = html.escape
def nm(m): return NAMES.get(m, m)
SITE_DESC = ('AIの道具を検品する動画シリーズの成果物サイト。各回の動画、採点の順位、AIが作った3Dモデルを回して見られるビューア、条件と記録へのリンクを並べている。', 'ベス子、AIですけど：各回で作られた物と記録')
def page(title, body, depth, desc=SITE_DESC):
    up = '../' * depth
    return f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="claude:search" content="{e(desc[0])}">
<meta name="description" content="{e(desc[1])}">
<link rel="stylesheet" href="{up}assets/site.css">
</head><body>
<header class="top"><div class="wrap"><a href="{up}">ベス子、AIですけど</a></div></header>
<main class="wrap">{body}</main>
<footer><div class="wrap">ベス子、AIですけど　AIの道具を、記録ごと検品します。<br><a href="{up}privacy/">プライバシーポリシー</a>　<a href="{up}terms/">利用規約</a></div></footer>
</body></html>
'''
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
        vid = (f'<iframe class="video" src="https://www.youtube-nocookie.com/embed/{e(ep["youtube"])}" title="第{ep["no"]}回の動画" '
               'allow="accelerometer; encrypted-media; gyroscope; picture-in-picture; fullscreen" allowfullscreen loading="lazy" style="border:0"></iframe>')
    else:
        vid = '<img class="video" src="video-poster.jpg" alt="15体の3Dを並べた画面"><p class="note">動画は公開後に、ここに置きます。</p>'
    rec = ''.join(f'<li><a href="{e(u)}">{e(t)}</a></li>' for t, u in ep['records']) or '<li>記録の公開先は準備中です。</li>'
    body = f'''
<section class="hero"><div><p class="lead">第{ep["no"]}回</p><h1>{e(ep["title"])}</h1><p class="lead">{e(ep["lead"])}</p></div>
<img src="../assets/besuko.gif" alt="ベス子" width="144" height="216"></section>
{vid}
<h2>結果：点の順（{ep["full"]}点満点）</h2>
<div class="rank">{rows}</div>
<p class="note">右端は制作時間。点の色の棒は満点に対する割合です。</p>
<h2>15体を回して見る</h2>
<p class="note">画像をタップすると、その1体だけが3Dになります。ドラッグで回転、ピンチやホイールで拡大できます。下の数字は 点・制作時間・使ったトークン（M＝100万）。</p>
<div class="grid">{cards}</div>
<h2>条件（全モデル同じ）</h2>
<dl class="kit">{kit}</dl>
<p class="note"><a href="{e(ep['kit_url'])}">AIに渡したもの（GitHub）</a>　ムニムニのデザインと参照画像は CC BY の対象外です。</p>
<h2>採点について</h2>
<ul>{notes}</ul>
<h2>記録</h2>
<ul class="links">{rec}</ul>
<script type="module">
// 3D は 1 体ずつ：タップした物だけ model-viewer にし、前の物は画像に戻す（スマホで重くしないため）
let loaded = null, open = null;
const restore = b => {{ b.parentElement.querySelector('model-viewer')?.remove(); b.hidden = false; }};
for (const b of document.querySelectorAll('button.view')) b.addEventListener('click', async () => {{
  loaded ??= import('{MV}');
  await loaded;
  if (open && open !== b) restore(open);
  open = b;
  const mv = document.createElement('model-viewer');
  for (const [k, v] of Object.entries({{src: b.dataset.src, alt: b.dataset.name + ' が作った3D', poster: b.querySelector('img').src,
      'camera-controls': '', 'auto-rotate': '', 'rotation-per-second': '20deg', 'shadow-intensity': '0.6', 'tone-mapping': 'neutral', exposure: '0.75', 'interaction-prompt': 'none'}})) mv.setAttribute(k, v);
  b.hidden = true; b.parentElement.append(mv); mv.focus();
}});
</script>
'''
    return page(f'第{ep["no"]}回 {ep["title"]}｜ベス子、AIですけど', body, 1)
# 手書きのページ（docs/explainer-video/）への入口
EXTRA = '''<a class="ep" href="explainer-video/"><img src="explainer-video/thumb.jpg" alt=""><div><b>AIに何度直させても、良くならない。直しを頼む前に、確かめること</b><p class="note">AIに解説動画を作らせたら、何の話か分からない動画ができました。直しを頼む前に確かめることと、試した例の全文を置いています。</p></div></a>'''
def index():
    items = ''.join(f'<a class="ep" href="{ep["slug"]}/"><img src="{ep["slug"]}/video-poster.jpg" alt=""><div><b>第{ep["no"]}回　{e(ep["title"])}</b><p class="note">{e(ep["lead"])}</p></div></a>' for ep in EPS)
    items += EXTRA
    body = f'''<section class="hero"><div><h1>ベス子、AIですけど</h1><p class="lead">AIエージェントのベス子が、AIの道具を受け付けて、手順・回数・時間・費用・失敗まで記録ごと検品します。このサイトには、各回で作られた物と記録を置いています。</p></div>
<img src="assets/besuko.gif" alt="ベス子" width="144" height="216"></section>
<h2>各回</h2><div class="eps">{items}</div>
<h2>技術ページ</h2><ul class="links"><li><a href="munimuni-making/">{e(MM.TITLE)}</a></li></ul>'''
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
open(os.path.join(DOCS, 'munimuni-making', 'index.html'), 'w', encoding='utf-8').write(page(f'{MM.TITLE}｜ベス子、AIですけど', MM.body(), 1, ('AIが作ったキャラクターの3Dを直した記録。毛を変形に追従させる方法、面を減らす方法、目・まぶた・外形・色の直し方を、担当・Blenderの機能・コード・測定値つきで説明している。', 'Blender 5.3.1 での、毛の追従・面の削減・目とまぶたの直し方。手順とコードと測定値')))
open(os.path.join(DOCS, 'index.html'), 'w', encoding='utf-8').write(index())
open(os.path.join(DOCS, '.nojekyll'), 'w').write('')
print('ok', [ep['slug'] for ep in EPS])
