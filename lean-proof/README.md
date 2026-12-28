# 「Leanって何？ 「必ず動く」を、AIに証明させてみた」：証明・コード・AIの答え

説明は https://migiwa-ya.github.io/besuko/lean-proof/ にあります。

- `Basics.lean`・`Double.lean`・`Hello.lean`：書き方、テストと証明、出力の例
- `Paging.lean`：staticql 0.14.0 のページ送りを書き直したモデルと、その証明
- `PagingMore.lean`：前へ戻る向きと、ブックマークを「タグと記事の組」にした版の証明
- `Vacuous.lean`：前提が絶対に成り立たないと、間違ったプログラムでも証明できてしまう例
- `KernelRejects.lean`：うその証明をカーネルに渡す例。エラーになるのが正しいので、`lake build` には入れていません
- `ai/`：AI（Claude Opus 5.6）に渡したファイルと頼んだ文、6回の答え（そのまま。この中の「しおり」は、動画の「ブックマーク」のことです）
- `Compare.lean`・`compare/`：staticql の本物と、モデルを比べるコード

## 動かし方

```
lake build --wfail
lake exe hello
lake env lean KernelRejects.lean
```

## staticql と比べる

Node.js が要ります。

```
git clone https://github.com/migiwa-ya/staticql ../staticql && (cd ../staticql && npm ci)
T=../staticql/node_modules/.bin/tsx
$T compare/example.mts ../staticql                 # 動画の最初の一覧をめくる
$T compare/rand.mts ../staticql 1 out.txt          # でたらめな記事 1,000通り×3条件（シード1）
lake exe compare out.txt pair | cut -d' ' -f1,2 | sort | uniq -c
```

直す前の動きを見るには、staticql を `git checkout e103de6`（0.14.0）にして、最後の `pair` を `slug` にします。
条件は、a＝タグ1つ、b＝タグ0〜3個、c＝絞り込みつき。`same` が一致、`diff` が不一致です。

コードは MIT License です。Linux、Lean 4.37.1、Node.js 24 で確認しました。
