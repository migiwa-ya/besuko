"""各回の「使った物とバージョン」の表。全記事の最後に付く（build_site.py の article から呼ぶ）。
列は毎回同じ5つ：使った物｜細かいバージョン｜設定｜実行環境｜使った日。
記録で確かめた物だけを書く。バージョンが公開されていない物は「バージョンの表示なし」、記録が残っていない物は「記録なし」。推測で埋めない。
依頼者の環境の名前、内部の道具の名前、アカウント、端末の名前は書かない。"""
import html
PC, NET, L4 = 'PC（Linux）', 'クラウド', 'Google Colab（L4）'
NOVER, NOREC = 'バージョンの表示なし', '記録なし'
B531 = 'Blender 5.3.1（2026年12月8日のビルド、6dba84d904e6）'
CODEX = 'Codex CLI 0.179.0'

def cl(what, date, model='Opus 5.6', cc='2.1.354', eff='medium'):
    return (f'Claude {model}（{what}）', f'claude-{model.lower().replace(" ", "-").replace(".", "-")}、Claude Code {cc}', f'effort {eff}', NET, date)
def ax(what, date, eff='medium'):
    return (f'OpenAI Astra 6.3（{what}）', f'gpt-6.3-astra、{CODEX}', f'effort {eff}', NET, date)
def img(what, date, eff='medium'):
    return (f'GPT-Image（{what}）', f'画像のモデルは{NOVER}。{CODEX}', f'呼び出し元のモデルは gpt-6.3-astra、effort {eff}', NET, date)
def pip(date, gap):
    return ('自作のスクリプト（ナレーションの声）', 'バージョンの番号なし', f'かなごとに短い音を並べる。高さの基準540Hz、音0.062秒、間隔{gap}秒', PC, date)
def koyori(date, what='ナレーションの声'):
    return (f'Koyori-TTS Large v2.0（{what}）', 'koyori-tts 2.0.1、モデル 9f80654', '抑揚なし、高さ238Hz。CPU', PC, date)
def whisper(date, what='声の文字起こしによる確認'):
    return (f'Whisper large-v3（{what}）', 'faster-whisper 1.2.1', '精度 int8、CPU', PC, date)
def jtalk(date):
    return ('Open JTalk（声の読みの確認）', 'pyopenjtalk 0.4.1', '読みだけを使う', PC, date)
BGM = ('ACE Music v1 Flash（動画のBGM）', 'acemusic 0.4.1', '精度 bf16、vLLM。45秒を指定、シード 3772388355', L4, '2026年12月26日')
STAND = img('ベス子のドット絵の下絵', '2026年12月21日', 'low')
REF = ('Muse（ムニムニの元の絵）', NOREC, NOREC, NOREC, NOREC)
def web(date, cc='2.1.354'): return cl('Webページの読み取り', date, 'Haiku 5.5', cc)

HIGH = 'deepseek-v4.1-flash、glm-5.4、kimi-k3.1-pro、glm-5.3-flash、hy4-flash、hy4、deepseek-v4.1-flash-fast、deepseek-v4-pro、qwen4-max、glm-5.3'
# slug: [(表の見出し, 行)]。見出しが空なら表だけ
TABLES = {
 'ep01': [('', [
  ('3Dを作ったAI（15のモデル）', HIGH + '、claude-opus-5-5、qwen3.8-max、qwen3.8-flash、kimi-k3、qwen3.7-plus',
   'effort：claude-opus-5-5・qwen3.8-max・qwen3.8-flash は medium、kimi-k3 は max、qwen3.7-plus はオフ、残りの10は high', NET, '2026年12月20日（上位3つの2回目は21日）'),
  ('Pi（AIを動かす道具）', '0.85.1', '全モデル同じ', PC, '2026年12月20日〜21日'),
  ('Blender（3Dの制作と、比較画像）', B531, '全モデル同じ', PC, '2026年12月20日〜21日'),
  cl('採点', '2026年12月21日', 'Opus 5.5', '2.1.353'),
  cl('訂正前の動画の台本・映像・プログラム', '2026年12月21日', 'Opus 5.5', '2.1.353'),
  ('Claude Sonnet（訂正前の動画の視聴者役）', NOREC, NOREC, NET, '2026年12月21日'),
  cl('訂正版の直し', '2026年12月23日', cc='2.1.353'),
  pip('2026年12月21日、23日', '0.078'), REF, STAND])],
 'explainer-video': [('', [
  cl('動画と会議の資料の例、台本・映像・プログラム', '2026年12月22日〜24日', cc='2.1.353'),
  cl('視聴者役', '2026年12月22日〜23日', 'Sonnet 5.5', '2.1.353'),
  ax('視聴者役と台本の点検', '2026年12月22日〜23日'),
  web('2026年12月22日〜24日', '2.1.353'),
  pip('2026年12月24日', '0.098'), STAND])],
 'munimuni-compare': [('', [
  ax('3Dの制作', '2026年12月21日〜22日'),
  cl('3Dの制作', '2026年12月21日〜22日', cc='2.1.353'),
  ('Blender（3Dの制作と、比較画像）', B531, '比較画像のレンダリングは Cycles', PC, '2026年12月21日〜22日'),
  cl('採点', '2026年12月22日', cc='2.1.353'),
  ax('採点', '2026年12月22日'),
  cl('台本・映像・プログラム', '2026年12月22日〜24日', cc='2.1.353'),
  ax('台本の点検', '2026年12月23日', 'high'),
  pip('2026年12月24日', '0.098'), REF, STAND])],
 'munimuni-making': [('', [
  ax('3Dの制作、20本', '2026年12月21日〜22日'),
  ('Blender（3Dの制作と、比較画像）', B531, '比較画像のレンダリングは Cycles', PC, '2026年12月21日〜22日'),
  cl('3Dの指示書と採点', '2026年12月21日〜22日', 'Opus 5.5', '2.1.353'),
  cl('台本・映像・プログラム', '2026年12月22日〜24日', cc='2.1.353'),
  ax('台本の点検と視聴者役', '2026年12月23日', 'high（点検）、medium（視聴者役）'),
  pip('2026年12月24日', '0.098'), REF, STAND])],
 'voice': [('', [
  koyori('2026年12月24日〜25日', '決めた声とナレーション'),
  ('Koyori-TTS Nano（候補）', 'モデル v2.0.1（d27d2b6）、koyori-tts 2.0.1', 'CPU', PC, '2026年12月24日'),
  ('VOICEVOX Nemo（候補）', 'エンジン 0.26.0', '女声1、CPU', PC, '2026年12月24日'),
  ('Irodori-TTS v5-Small（候補）', 'コード 7f0f5ff、モデル 041d283', '40ステップ', L4, '2026年12月24日'),
  ('VocalTractLab（候補）', '2.4（2025年12月5日のバージョン）', '長さと高さは Open JTalk から取る', PC, '2026年12月24日'),
  ('Open JTalk と HTS Voice “Mei”（候補）', 'pyopenjtalk 0.4.1、Mei 1.5', 'かなごとに切って並べる', PC, '2026年12月24日'),
  ('自作のスクリプト（候補。前の回までの声）', 'バージョンの番号なし', 'かなごとに短い音を並べる。高さの基準540Hz、音0.062秒、間隔0.098秒', PC, '2026年12月24日'),
  ('WORLD（切って並べた声の高さの変更）', 'pyworld 0.3.5', '高さをそろえる', PC, '2026年12月24日〜25日'),
  whisper('2026年12月24日〜25日'),
  ('Whisper large-v3（1回目の文字起こし）', 'faster-whisper 1.2.1', '精度 float16', L4, '2026年12月24日'),
  cl('台本・映像・プログラム', '2026年12月24日〜25日', cc='2.1.353'),
  web('2026年12月25日', '2.1.353'), STAND])],
 'bgm': [('', [
  ('ACE Music v1 Flash（曲。動画のBGMも）', 'acemusic 0.4.1', '精度 bf16、vLLM。45秒を指定。1回目のシードは 3772388355（検品室）、808407527（夜の事務所）、2029505110（真顔の行進）', L4, '2026年12月26日'),
  ('YuE2（曲）', 'yue2-infer 0.1.5（1116bea7）、モデル YuE2-3B・YuE2-Vae', 'cot=full。シード 831001、831002', L4, '2026年12月26日'),
  ('Codex の音の生成（曲）', f'音のモデルは{NOVER}。{CODEX}', '呼び出し元のモデルは gpt-6.3-astra、effort medium', NET, '2026年12月25日〜26日'),
  ('自作のプログラム（曲）', 'バージョンの番号なし', 'Python と NumPy で音を計算', PC, '2026年12月25日'),
  ('librosa・pyloudnorm（テンポと音量の測定）', 'librosa 1.0.1、pyloudnorm 0.2.0', '測り方はこのページの「測り方とコード」', PC, '2026年12月25日〜26日'),
  ('Demucs（歌の有無の確認）', '4.0.1、モデル htdemucs', 'ボーカルだけを抽出', L4, '2026年12月26日'),
  ('Whisper large-v3（歌の有無の確認）', 'faster-whisper 1.1.1', '精度 float16', L4, '2026年12月26日'),
  ('ACE Music v1 Flash（追記：シードの確認）', 'acemusic 0.4.1', 'bf16・vLLM ほか。組み合わせはこのページの追記', 'Google Colab（L4）、Mac mini（M6）', '2026年12月28日'),
  cl('自作のプログラムの曲と、曲作りの前半', '2026年12月25日〜26日', 'Opus 5.5', '2.1.353'),
  cl('曲作りの続き、台本・映像・プログラム', '2026年12月26日'),
  web('2026年12月26日'),
  koyori('2026年12月26日'), whisper('2026年12月26日'), jtalk('2026年12月26日'), STAND])],
 'blender-vs-code': [('', [
  ax('3Dの制作、27本と直し9本', '2026年12月26日'),
  ('Blender（3Dの制作と、比較画像）', B531, '比較画像のレンダリングは Cycles、CPU', PC, '2026年12月26日'),
  ('Python（「Pythonだけ」の作り方）', 'Python 3.13.18、NumPy 2.5.3', 'このページの条件どおり', PC, '2026年12月26日'),
  ('C++（「C++だけ」の作り方）', 'g++ 16.2.1', '-std=c++20', PC, '2026年12月26日'),
  img('リファレンス画像', '2026年12月26日'),
  cl('採点', '2026年12月26日'),
  ax('冒頭の自転車のアニメ', '2026年12月26日〜27日'),
  ('Blender（冒頭の自転車のアニメ）', B531, 'Cycles、CPU', PC, '2026年12月26日〜27日'),
  cl('台本・映像・プログラム', '2026年12月26日〜27日'),
  koyori('2026年12月26日〜27日'), whisper('2026年12月26日〜27日'), jtalk('2026年12月26日〜27日'), BGM, STAND])],
 '2d-character-motion': [('', [
  img('キャラクターの絵と部品', '2026年12月26日〜28日', 'low と medium'),
  ('Python（動かすプログラム）', 'Python 3.13、OpenCV 5.1.0、NumPy 2.5.5、Pillow 13.0.0', 'コードはこのページ', PC, '2026年12月26日〜28日'),
  ('MediaPipe（動きの読み取り）', '1.5.0（Python 3.12）', 'face_landmarker、pose_landmarker_heavy、hand_landmarker。どれも精度 float16', PC, '2026年12月27日〜28日'),
  ax('手の前後の判定', '2026年12月27日〜28日', 'low'),
  ('Muse（人物の動画4本）', NOREC, NOREC, NOREC, '2026年12月27日（読み取りに使った日）'),
  cl('台本・映像・プログラム', '2026年12月26日〜28日'),
  web('2026年12月26日〜28日'),
  koyori('2026年12月28日'), whisper('2026年12月28日'), jtalk('2026年12月28日'), BGM, STAND])],
 'lean-proof': [('', [
  ('Lean（証明の検査）', '4.37.1（6be762c4）、elan 4.5.0', 'mathlib は使っていない', PC, '2026年12月28日'),
  cl('証明', '2026年12月28日', eff='high。毎回新しい会話で6回'),
  ('staticql（確かめた対象）', '0.14.0（e103de6）', '直す前のバージョン', PC, '2026年12月28日'),
  cl('台本・映像・プログラム', '2026年12月28日〜29日'),
  web('2026年12月28日'),
  koyori('2026年12月28日〜29日'), whisper('2026年12月28日〜29日'), jtalk('2026年12月28日〜29日'), BGM, STAND])],
 'brainrot': [('', [
  ('FLUX.2 klein 4B（絵）', 'black-forest-labs/FLUX.2-klein-4B。diffusers のバージョンは記録なし', '4ステップ、720×1280、精度 bf16', L4, '2026年12月29日'),
  ('LTX-2.5（歌う動画）', 'ltx-2.5-22b-distilled（蒸留モデル）。ノートブックの LTX-2 のコードは c3a7efb', '計算は8回と3回、24fps、精度 bf16。完成動画は1088×1920、193フレーム、シード2', L4, '2026年12月29日'),
  ('Wan2.2 TI2V-5B（比べた動画）', 'Wan-AI/Wan2.2-TI2V-5B-Diffusers。diffusers のバージョンは記録なし', '30ステップ、ガイダンス5.0、704×1280、121フレーム、シード1〜3、精度 bf16', L4, '2026年12月29日'),
  ('Kokoro-82M（イタリア語の声）', 'kokoro 0.9.4 以上（細かい番号は記録なし）', '声 im_nicola、速さ1.1。CPU', L4, '2026年12月29日'),
  ('Whisper small（字幕の時刻）', 'faster-whisper。バージョンは記録なし', '精度 int8、CPU', L4, '2026年12月29日'),
  cl('台本・映像・プログラム', '2026年12月29日〜30日'),
  koyori('2026年12月30日'), whisper('2026年12月30日'), jtalk('2026年12月30日'), BGM, STAND])],
 'sakana-ai': [('', [
  ('Fugu Max v2（比べたAI）', 'fugu-max-v2.0', 'effort high。サカナAIの API', NET, '2026年12月28日'),
  ('Kimi K3.1 Pro（比べたAI）', 'kimi-k3.1-pro', 'effort high。OpenCode Go 経由', NET, '2026年12月28日'),
  ('GLM-5.4（比べたAI）', 'glm-5.4', 'effort high。OpenCode Go 経由', NET, '2026年12月28日'),
  ('DeepSeek V4 Pro（比べたAI）', 'deepseek-v4-pro', 'effort high。OpenCode Go 経由', NET, '2026年12月28日'),
  ('Pi（AIを動かすツール）', '0.85.1', '4つとも同じ。スキルと拡張はなし', 'PC（Mac）', '2026年12月28日'),
  ('Playwright、Chromium（画面での確認）', 'Playwright 1.57.0、Chromium 143.0.7499.4', '520×520で録画（アニメーション）', 'PC（Mac）', '2026年12月28日'),
  ('Claude Opus 5.5（試しの実行と採点、調査、台本の案1、概要欄）', 'claude-opus-5-5。Claude Code のバージョンは記録なし', NOREC, NET, '2026年12月25日〜30日'),
  cl('台本の仕上げ・映像・プログラム・記事', '2026年12月29日〜30日'),
  koyori('2026年12月29日〜30日'), whisper('2026年12月29日〜30日'), jtalk('2026年12月29日〜30日'), BGM, STAND])],
 'ai-kakizome': [('', [
  ('AI書き初め（筆のアプリ）', '動画を作った時は 0.9.0、記事の公開時は 0.13.1。「未」と「光」を書いた時は 0.7', '試しでは、道具を2つに絞り、説明を3段階に変えた', 'Cloudflare Workers。試しは PC（Linux）', '2026年12月30日'),
  ('Claude Opus 5.6（「未」）', 'claude-opus-5-6。Claude Code のバージョンは記録なし', 'effort は指定なし', NET, '2026年12月30日'),
  ('OpenAI Astra 6.3（「光」）', 'gpt-6.3-astra。Codex CLI のバージョンは記録なし', 'effort medium', NET, '2026年12月30日'),
  ('Meta Muse Wonder（「受」と「松」）', 'Muse Wonder。これより細かいバージョンは記録なし', 'ベス子の性格と絵を、先にチャットで渡した', NET, '2027年1月1日'),
  cl('墨の量の試し', '2026年12月30日'), ax('墨の量の試し', '2026年12月30日'),
  cl('アプリ・台本・映像・記事', '2026年12月30日'),
  koyori('2026年12月30日'), whisper('2026年12月30日'), jtalk('2026年12月30日'), BGM, STAND])],
}
HEAD = ('使った物', '細かいバージョン', '設定', '実行環境', '使った日')

def section(slug):
    """記事の最後の節 (id, 見出し, 中身)。表のない記事は作れない（KeyError で止まる）"""
    out = []
    for cap, rows in TABLES[slug]:
        body = ''.join('<tr>' + ''.join(f'<td>{html.escape(c)}</td>' for c in r) + '</tr>' for r in rows)
        out.append((f'<h3>{html.escape(cap)}</h3>\n' if cap else '') + '<div class="tbl ver" role="region" aria-label="使った物とバージョンの表" tabindex="0"><table><thead><tr>'
                   + ''.join(f'<th>{h}</th>' for h in HEAD) + f'</tr></thead><tbody>{body}</tbody></table></div>')
    return ('versions', '使った物とバージョン', '<p>制作の記録で確かめたバージョンです。「バージョンの表示なし」は、道具がバージョンを公開していない物。「記録なし」は、記録が残っていない物です。</p>\n' + '\n'.join(out))
