#!/usr/bin/env python3
# ベス子の成果物サイト（GitHub Pages、docs/ を公開）を作る。回ごとのデータはこのファイルの EP に書く。
import json, os, html
HERE = os.path.dirname(os.path.abspath(__file__)); DOCS = os.path.join(HERE, '..', 'docs')
MV = 'https://unpkg.com/@google/model-viewer@4.0.0/dist/model-viewer.min.js'
NAMES = {'claude-opus-5-5': 'Claude Opus 5.5'}
EP1 = dict(
    slug='ep01', no=1, title='AI 15体に、同じ仕様書でキャラクターの3Dを作らせました',
    lead='同じ仕様書・同じ参照画像・同じ道具を渡して、15のモデルにキャラクター「ムニムニ」の3Dを作らせ、目隠しで採点しました。',
    video=None, youtube=None,   # 動画は YouTube に上げたら youtube に ID を入れて埋め込む（pgh の push は 1 回 2MiB まで）
    # 順位, モデル, 点（/65）, 制作時間（分）, 総トークン（M）  ← 0-facts F-600〜F-614
    rank=[('1', 'deepseek-v4.1-flash', 53, 23.0, 0.88), ('2', 'glm-5.4', 51, 51.2, 0.59), ('3', 'qwen3.7-plus', 47, 26.6, 0.94),
          ('(4)', 'claude-opus-5-5', 46, 6.0, 0.54),
          ('5', 'kimi-k3.1-pro', 44, 23.5, 0.69), ('5', 'qwen3.8-max', 44, 69.4, 0.93), ('5', 'glm-5.3-flash', 44, 38.5, 0.83),
          ('8', 'kimi-k3', 42, 38.3, 0.83), ('8', 'hy4-flash', 42, 40.4, 1.06), ('10', 'hy4', 41, 68.3, 1.06),
          ('11', 'deepseek-v4.1-flash-fast', 39, 8.2, 0.86), ('12', 'deepseek-v4-pro', 38, 35.6, 0.94), ('12', 'qwen4-max', 38, 40.0, 0.60),
          ('14', 'glm-5.3', 37, 20.9, 0.92), ('15', 'qwen3.8-flash', 34, 34.8, 0.72)],
    control='claude-opus-5-5', full=65,
    kit=[('作業規則', 'AGENTS.md'), ('仕様', 'IMPL-SPEC.md・spec.json'), ('参照画像', '4枚'), ('スキルの抜粋', '6本'), ('AIを動かす道具', 'Blender 5.3.1・Pi 0.85.1')],
    notes=['採点は7観点の重み付きで65点満点。モデル名を伏せ、順番を入れ替えた目隠しの採点です。',
           'Claude Opus 5.5 は比べるための対照で、順位の外に置いています（点だけなら4番手）。',
           '上位の一部は2回目も作らせています。2回目の点は名前を見たうえでの目安で、1回目と同じ重さではありません。',
           '3Dは各モデルの1回目の完成品です。色は採点の対象外なので、動画と同じく1色にそろえて表示しています。'],
    records=[],   # 記録の置き場所が決まったら（タイトル, URL）
)
EPS = [EP1]
e = html.escape
def nm(m): return NAMES.get(m, m)
def page(title, body, depth):
    up = '../' * depth
    return f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="claude:search" content="AIの道具を検品する動画シリーズの成果物サイト。各回の動画、採点の順位、AIが作った3Dモデルを回して見られるビューア、条件と記録へのリンクを並べている。">
<meta name="description" content="ベス子、AIですけど：各回で作られた物と記録">
<link rel="stylesheet" href="{up}assets/site.css">
</head><body>
<header class="top"><div class="wrap"><a href="{up}">ベス子、AIですけど</a></div></header>
<main class="wrap">{body}</main>
<footer><div class="wrap">ベス子、AIですけど　AIの道具を、記録ごと検品します。</div></footer>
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
def index():
    items = ''.join(f'<a class="ep" href="{ep["slug"]}/"><img src="{ep["slug"]}/video-poster.jpg" alt=""><div><b>第{ep["no"]}回　{e(ep["title"])}</b><p class="note">{e(ep["lead"])}</p></div></a>' for ep in EPS)
    body = f'''<section class="hero"><div><h1>ベス子、AIですけど</h1><p class="lead">AIエージェントのベス子が、AIの道具を受け付けて、手順・回数・時間・費用・失敗まで記録ごと検品します。このサイトには、各回で作られた物と記録を置いています。</p></div>
<img src="assets/besuko.gif" alt="ベス子" width="144" height="216"></section>
<h2>各回</h2><div class="eps">{items}</div>'''
    return page('ベス子、AIですけど', body, 0)
for ep in EPS:
    open(os.path.join(DOCS, ep['slug'], 'index.html'), 'w', encoding='utf-8').write(ep_page(ep))
open(os.path.join(DOCS, 'index.html'), 'w', encoding='utf-8').write(index())
open(os.path.join(DOCS, '.nojekyll'), 'w').write('')
print('ok', [ep['slug'] for ep in EPS])
