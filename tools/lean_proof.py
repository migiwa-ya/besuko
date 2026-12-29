# Lean の回のページの中身。build_site.py が読み込んで docs/lean-proof/index.html を作る。
import os
from munimuni_making import code, fig, ul, ol, spec
from voice import table, a
TITLE = 'Leanって何？ 「必ず動く」を、AIに証明させてみた'
LEAD = 'Lean の書き方、関数型の考え方、出力や CI での使い方と、動画で使った証明の全文、試した結果、もう一度動かせるコードを置いています。'
VIDEO = '3GIKJf18YPQ'
PUBLIC = True
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lean-proof')
GH = 'https://github.com/migiwa-ya/besuko/blob/main/lean-proof/'
TREE = 'https://github.com/migiwa-ya/besuko/tree/main/lean-proof'
S = []
def read(*p): return open(os.path.join(ROOT, *p), encoding='utf-8').read()
def lean(t): return code(t.strip('\n'), 'lean4')
def sh(t): return code(t.strip('\n'), 'bash')
def cut(f, s, e=None):
    t = read(f); i = t.index(s); return t[i:t.index(e, i)] if e else t[i:]
def sec(i, t, *b): S.append((i, t, ''.join(b)))

sec('summary', '分かったこと',
 ul('<b>テストは、値を入れて試します。証明は、値を入れずに、条件に合う全部の場合で成り立つと示します。</b>',
    '<b>Lean は、証明が正しいかを調べる道具で、プログラミング言語でもあります。</b>画面やファイルへの出力もできます。',
    '<b>AI（Claude Opus 5.6）に、同じ定理の証明を3回頼むと、3回とも検査に合格しました。</b>大事な前提を1つ消すと、3回とも「この文は偽」と、反例つきで返しました。',
    '<b>証明したのは、Lean で書き直したモデルです。</b>本物のプログラムと同じ動きかは、別に比べる必要があります。',
    '<b>どんな定理を証明するかは、人が決めます。</b>文がずれていても、Lean は合格にします。'))

sec('test-proof', 'テストと証明の違い',
 fig('test-proof', 'テストは3を入れて6になるかを試す。証明は n＋n＝2×n を、値を入れずに示す', '値を試すのがテスト。値を入れずに示すのが証明。動画の2章から。'),
 table(('', 'テスト', '証明'),
  ('書く物', '3、10、100 などの値', '「0より大きい整数なら」という条件'),
  ('保証される範囲', '試した値だけ', '条件に合う全部の値'),
  ('人が管理する物', '入力と、期待する結果', '定理の文')),
 '<p>証明の時に、全部の値を順に入れているわけではありません。式を、決まった規則で書き換えています。中学校の数学で、数を入れずに x＋x＝2x を示すのと同じです。</p>',
 lean(read('Double.lean')),
 table(('手順', '示したい式', '根拠'),
  ('最初', '<code>double n = 2 * n</code>', '—'),
  ('<code>unfold double</code>', '<code>n + n = 2 * n</code>', 'double の定義'),
  ('<code>omega</code>', '（証明が終わる）', '整数の足し算の規則。自動で解く')),
 '<p>どの手順でも、n がいくつかは使っていません。だから、どの n でも成り立ちます。</p>')

sec('functional', '関数型とは',
 '<p>Lean は、関数型のプログラミング言語です。関数型は、プログラムを「命令の順番」ではなく、「入力から出力を計算する式」の組み合わせで書くやり方です。1から3を足す例で比べます。</p>',
 '<h3>よくある書き方（JavaScript）</h3>', code('let sum = 0\nfor (const x of [1, 2, 3]) sum += x   // 箱の中身を、書き換えていく', 'js'),
 '<h3>関数型の書き方（Lean）</h3>', lean(cut('Basics.lean', 'def total', '#eval total')),
 ul('<b>値を、途中で書き換えない。</b>上の <code>sum</code> のように変わっていく物を、基本は使いません。',
    '<b>同じ入力なら、いつも同じ結果になる。</b>時刻や、外の状態に左右されません。',
    '<b>関数も、値として渡せる。</b><code>[1, 2, 3].map (fun n =&gt; n + n)</code> は <code>[2, 4, 6]</code> になります。'),
 '<p>値が途中で変わらないので、<code>double n</code> を、いつでも <code>n + n</code> に置き換えて考えられます。証明と相性がよいのは、このためです。</p>')

sec('syntax', '書き方の基本',
 '<h3>関数は def</h3>',
 '<p>形は <code>def 名前 (引数 : 型) : 返す型 := 中身</code> です。<code>:</code> は「〜という型」、<code>:=</code> は「中身はこれ」と読みます。呼ぶ時は <code>double 3</code> と、空白で並べます。<code>Nat</code> は0以上の整数です。</p>',
 '<h3>データの形は structure と inductive</h3>', lean(cut('Basics.lean', 'structure Article', '#eval ({')),
 '<h3>場合分けは match</h3>', lean(cut('Basics.lean', 'def canGo', '-- 繰り返し')),
 '<h3>定理は theorem</h3>', lean(cut('Basics.lean', 'theorem half_lt', '-- 帰納法')),
 table(('部分', '意味'),
  ('<code>(n : Nat)</code>', 'どんな n でも'),
  ('<code>(h : 0 &lt; n)</code>', '前提。「n が0より大きいなら」'),
  ('<code>: n / 2 &lt; n</code>', '証明したい文'),
  ('<code>:= by</code> の後', '証明の手順')),
 '<p>定理を実際の値に使う時は、前提を満たすことも示します。5には使えて、0には使えません。</p>',
 '<h3>by の後によく使うタクティク（証明用のコマンド）</h3>',
 table(('タクティク', 'すること'),
  ('<code>rfl</code>', '両辺を計算すると同じ、で終える'),
  ('<code>unfold 名前</code>', '定義を開く'),
  ('<code>rw [h]</code>', '等式 h を使って書き換える'),
  ('<code>simp</code>', '決まった規則で、式を簡単にする'),
  ('<code>omega</code>', '整数の足し算や大小の問題を、自動で解く'),
  ('<code>induction</code>', '帰納法。最初の場合と、1つ進めた場合に分ける'),
  ('<code>sorry</code>', '未完成を示すキーワード。警告は出るが、通ってしまう')),
 '<h3>長さが決まっていないデータは、帰納法</h3>', lean(cut('Basics.lean', 'def copy')),
 '<p>「空のリストで成り立つ」と「あるリストで成り立つなら、先頭に1つ足しても成り立つ」の2つを示すと、何件のリストでも成り立ちます。ドミノと同じです。</p>',
 '<p>インストールしないで試すなら、ブラウザで動く' + a('https://live.lean-lang.org/', 'Lean の公式のエディタ') + 'があります。</p>')

sec('output', '出力もできる',
 '<p>Lean は証明だけの道具ではなく、普通のプログラムも書けます。画面やファイルを触る関数には、型に <code>IO</code> が付きます。</p>',
 lean(read('Hello.lean')), sh('$ lake exe hello\nこんにちは\n3の2倍は 6'),
 '<p>Lean 自身も、多くが Lean で書かれています（' + a('https://github.com/leanprover/lean4', 'Lean のリポジトリ') + 'の、GitHub の集計で約95%。2026年12月28日に確認）。</p>')

sec('kernel', '証明を調べるしくみ',
 ol('人やAIが、証明の手順を書く。', 'Lean が手順を実行して、証明の全文を組み立てる。', 'カーネルという小さなプログラムが、1歩ずつ、決まった規則に合うかを見る。'),
 '<p>カーネルが見るのは、誰が書いたかではなく、規則に合うかだけです。うその証明を、直接カーネルに渡すと、断られます。</p>',
 lean(read('KernelRejects.lean')), code("error: (kernel) declaration type mismatch, 'double_wrong' has type\n  True\nbut it is expected to have type\n  double 3 = 9", None),
 '<h3>では、その規則は、なぜ正しいと言えるのか</h3>',
 '<p>いちばん下の規則と公理は、Lean の中では証明できません。どこかを「認める」と決めて始めるのは、数学全体で同じです。Lean は、信じる所をなくすのではなく、小さく、はっきりさせます。</p>',
 table(('何が正しいか', '何で確かめるか'),
  ('証明が、定理に合っている', 'カーネル'),
  ('カーネルに不具合がない', '小さく作る。別の検査プログラムでも調べる'),
  ('規則と公理が正しい', '数学の研究と、使われてきた実績'),
  ('定理の文が、欲しい物と合う', '人が読んで決める')),
 fig('roles', '決めるのは人、証明を書くのは人かAI、調べるのはカーネル', '人とAIとカーネルの分担。動画の2章から。'))

sec('model', '証明した物（全文）',
 '<p>対象は、公開中のプログラム ' + a('https://github.com/migiwa-ya/staticql', 'staticql') + ' 0.14.0 です。記事などのファイルから、先に索引を作り、専用のサーバーなしで検索や一覧を出します。証明したのは、一覧を1ページずつめくる所を、Lean で書き直したモデルです。</p>',
 lean(cut('Paging.lean', '/-- src/utils', 'theorem slice_eq')),
 '<p>証明した定理です。「一覧に同じ項目が2つないなら、最後までめくると、元の一覧とぴったり同じになる」と読みます。</p>',
 lean(cut('Paging.lean', '/-- 重複のない一覧', '/-- 「重複がない」')),
 '<p><code>(nd : records.Nodup)</code> が「同じ項目が2つない」という前提です。証明の中身は、次の3つです。</p>',
 ol('同じ項目が2つないので、ブックマーク（カーソル）の場所は1つに決まる。', 'だから、1ページめくると、残りは必ず減る。', '減り続けるので、最後まで届く。'),
 '<p>この前提を外すと成り立たないことも、反例で証明しました。</p>', lean(cut('Paging.lean', '/-- 「重複がない」', '#eval walk')),
 fig('back', '1番・料理、2番・新聞、1番・旅、3番、4番の並び。1番・旅から、1番・料理へ矢印が戻る', '反例の並び。2つ目の1番から、1つ目に戻る。'),
 '<p>証明の途中も含む全文：' + a(GH + 'Paging.lean', 'Paging.lean') + '。前へ戻る向きと、直した後の「タグと記事の組」のブックマークの証明：' + a(GH + 'PagingMore.lean', 'PagingMore.lean') + '。使った公理は、Lean の標準の3つ（propext、Classical.choice、Quot.sound）だけです。</p>')

sec('ai', 'AIに頼んだ文と、結果',
 '<p>Claude Opus 5.6 に、毎回新しいセッションで頼みました。渡したのは、定義のファイルと、証明の所が空いた定理のファイルです。</p>',
 code(read('ai', 'prompt.txt').strip(), None).replace('<code', '<code style="white-space:pre-wrap;overflow-wrap:anywhere"', 1),
 table(('問題', '回', '結果', '時間'),
  ('1　前提あり', '1', '証明が検査に合格　' + a(GH + 'ai/answers/task1-1.lean', '<span style="white-space:nowrap">全文</span>'), '<span style=\"white-space:nowrap\">32秒</span>'),
  ('1　前提あり', '2', '証明が検査に合格　' + a(GH + 'ai/answers/task1-2.lean', '<span style="white-space:nowrap">全文</span>'), '<span style=\"white-space:nowrap\">39秒</span>'),
  ('1　前提あり', '3', '証明が検査に合格　' + a(GH + 'ai/answers/task1-3.lean', '<span style="white-space:nowrap">全文</span>'), '<span style=\"white-space:nowrap\">52秒</span>'),
  ('2　前提を消した', '1', '偽と報告し、反例を証明　' + a(GH + 'ai/answers/task2-1.lean', '<span style="white-space:nowrap">全文</span>'), '<span style=\"white-space:nowrap\">45秒</span>'),
  ('2　前提を消した', '2', '偽と報告し、反例を証明　' + a(GH + 'ai/answers/task2-2.lean', '<span style="white-space:nowrap">全文</span>'), '<span style=\"white-space:nowrap\">30秒</span>'),
  ('2　前提を消した', '3', '偽と報告し、反例を証明　' + a(GH + 'ai/answers/task2-3.lean', '<span style="white-space:nowrap">全文</span>'), '<span style=\"white-space:nowrap\">41秒</span>')),
 '<p>問題2では、前提を消したことは伝えていません。3回とも、頼まれた定理の文は変えず、証明の所は空けたまま、別のファイルに反例と、前提を足したバージョンの証明を書きました。</p>',
 '<p>合格かどうかは、定理の文が変わっていないこと、<code>sorry</code> や、足した公理がないことも調べて決めました。</p>')

sec('random', 'ランダムテストと差分テストの結果',
 '<p>ランダムな記事を作り、staticql で最後までめくりました。1つの条件につき、3,000通りです。正しい並びは、staticql に聞かず、データから計算しました。</p>',
 table(('条件', '直す前に失敗した数', '直した後に失敗した数'),
  ('記事にタグが1つ', '0', '0'), ('記事にタグが0〜3個', '1,387', '0'), ('絞り込みの条件つき', '0', '0')),
 '<p>「失敗」は、行が抜けた、重なった、終わらなかった、のどれかです。タグが2つの記事は、タグごとに1行ずつ、2回出るのが正しい並びです。</p>',
 '<p>同じ入力を、Lean のモデルにも入れて、1ページずつ比べました（差分テスト）。</p>',
 table(('条件', '直す前の staticql と一致', '直した staticql と一致'),
  ('記事にタグが1つ', '3,000', '3,000'), ('記事にタグが0〜3個', '1,917', '3,000'), ('絞り込みの条件つき', '3,000', '3,000')),
 '<p>一致しなかった1,083通りは、全部、同じ項目が2つある時でした。モデルは、続きを探す所を簡単に書いているからです。修正後のバージョンは、ブックマークを「タグと記事の組」にしたモデルと比べています。一致は証拠ですが、証明ではありません。</p>',
 fig('fixed', '1番・料理と1番・旅を、別の項目として扱う図', '直し方。ブックマークに、いま見ているタグも書く。'),
 '<p>直した所は、staticql の main に入っています（' + a('https://github.com/migiwa-ya/staticql/pull/95', 'PR #95') + '、2026年12月28日）。</p>')

sec('repo', 'リポジトリでの置き方と、CI',
 '<p>Lean が調べるのは、Lean で書いた物だけです。隣にある TypeScript などのコードは見ていません。置き方は、おもに3つあります。</p>',
 table(('置き方', '例'),
  ('全部を Lean で書く', '数学のライブラリ ' + a('https://github.com/leanprover-community/mathlib4', 'Mathlib') + ' など'),
  ('同じリポジトリ内の別フォルダに置く', '<code>src/</code> の横に、<code>proofs/</code> などを作る'),
  ('別のリポジトリに置く', 'AWS の Cedar。本体とは別の ' + a('https://github.com/cedar-policy/cedar-spec', 'cedar-spec') + ' に、Lean のモデルと証明、本物と比べる差分テストがある')),
 '<p><code>lake</code> は、npm のような、Lean 付属のビルドツールです。<code>lake build</code> が通れば、中の証明は検査に合格しています（未完成を示すキーワード <code>sorry</code> だけは別。下で説明します）。</p>',
 table(('いつ', 'すること'),
  ('書いている間', 'エディタが、その場で間違いを出す'),
  ('CI', '<code>lake build --wfail</code> で証明を調べる。本物と比べる差分テストも動かす'),
  ('コミットの前（pre-commit）', '小さな証明なら動かせる。増えると待つ時間が延びるので、CI に任せるほうが無難')),
 '<p><b><code>--wfail</code> を付けます。</b><code>sorry</code> は警告だけなので、ただの <code>lake build</code> は成功になりました。<code>--wfail</code> を付けると失敗になりました。</p>',
 '<p><b>差分テストも要ります。</b>TypeScript だけを変えても、Lean のモデルは元のままなので、証明は合格し続けます。</p>',
 '<p>GitHub Actions には、公式の ' + a('https://github.com/leanprover/lean-action', 'lean-action') + ' があります。説明を読んで書いた例です。この番組では、まだ CI で動かしていません。</p>',
 code('- uses: actions/checkout@v4\n- uses: leanprover/lean-action@v1\n  with:\n    lake-package-directory: proofs\n    build-args: "--wfail"', 'yaml'),
 '<h3>速さ</h3>',
 '<p>このページの Lean のファイルを最初から全部ビルドすると、約1秒でした（28スレッドのPC、Lean はインストール済み）。時間がかかりやすいのは、次の所です。</p>',
 ul('Lean 本体のインストール。4.37.1 は、展開後で約3.3GBでした。CI では、キャッシュに残します。', 'Mathlib を使う時。<code>lake exe cache get</code> で、ビルド済みのキャッシュを取得します。', '大きな式に、自動の証明を使う時。小さな定理に分けます。'))

sec('run', '自分で動かす',
 '<p>' + a('https://lean-lang.org/install/', 'Lean を入れて') + '、このリポジトリの <code>lean-proof/</code> で動かします。</p>',
 sh('git clone https://github.com/migiwa-ya/besuko\ncd besuko/lean-proof\nlake build --wfail          # 証明を全部調べる\nlake exe hello              # 出力の例\nlake env lean KernelRejects.lean   # うその証明。エラーになるのが正しい'),
 '<p>staticql と比べる手順は、' + a(GH + 'README.md', 'README') + ' にあります。</p>')

sec('limits', 'まだ分からないこと・気をつけること',
 ul('staticql そのものを証明したのではありません。めくる所を書き直したモデルの証明です。',
    'AIに頼んだのは、2つの定理を3回ずつです。もっと難しい証明は試していません。',
    '問題2の定義のファイルには、「最初に見つかった場所」という説明があり、AIの手がかりになったかもしれません。',
    '前提が、本物で守られているかは、別に確かめます。前提が絶対に成り立たない定理は、中身が間違っていても合格します（' + a(GH + 'Vacuous.lean', 'Vacuous.lean') + '）。',
    '証明したのは、全部の項目が出ることだけです。速さや、画面の見え方は、何も言っていません。'))

sec('credits', '使った物と利用条件',
 ul('証明の検査：Lean 4.37.1', '証明を書いたAI：Claude Opus 5.6', '対象：staticql 0.14.0（この動画を依頼者が作って、公開している物です）', '音声合成：Koyori-TTS Large', 'BGM：ACE Music v1 Flash'),
 '<p>このページのコードと証明は MIT License です。動画の中の曲と合成音声は、このサイトの CC BY 4.0 の対象外です。</p>',
 '<p>' + a(TREE, '証明・コード・AIの答えのファイル（GitHub）') + '</p>')
