# ページに載せるコードを、組み立てのときに色分けする（ブラウザ側の部品は使わない）。Pygments が要る：pip install pygments
import re
from html import escape
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name


def _shell(s):
    """コマンドと、その出力。「$ 」で始まる行があれば、それ以外の行は出力とみなす"""
    out, prompt = [], bool(re.search(r'^\$ ', s, re.M))
    for line in s.split('\n'):
        if prompt and not line.startswith('$ '):
            out.append(f'<span class="go">{escape(line)}</span>')
            continue
        head, line = ('<span class="gp">$ </span>', line[2:]) if prompt else ('', line)
        words = re.findall(r'\s+|"[^"]*"|\S+', line)
        out.append(head + ''.join(
            f'<span class="{c}">{escape(w)}</span>' if c else escape(w)
            for i, w in enumerate(words)
            for c in ['nf' if i == 0 else 's' if w[0] == '"' else 'k' if re.match(r'--?\w|--$', w) else '']))
    return '\n'.join(out)


def code(s, lang='auto'):
    """lang：auto（python か shell を見分ける）、python、shell、None（色分けしない）"""
    s = s.strip('\n')
    if lang == 'auto':
        lang = 'shell' if re.match(r'\$ |python3? \S+\.py', s) else 'python'
    if lang is None:
        body = escape(s)
    elif lang == 'shell':
        body = _shell(s)
    else:
        body = highlight(s, get_lexer_by_name(lang, stripnl=False), HtmlFormatter(nowrap=True)).rstrip('\n')
    return f'<pre tabindex="0"><code>{body}</code></pre>'
