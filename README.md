# SteerRow

![SteerRow の見出し: 赤と白の縁石の付いたカーブの道を、水色のフォーミュラの車が走る立体の絵](docs/hero.png)

上から見たタイムアタックのレースです。キーボードの中の段の 10 キー(**A S D F G H J K L ;**)が**ハンドルの角度の目盛り**で、A で左いっぱい、; で右いっぱい、何も押さなければ真っすぐ。隣り合う 2 つを押すと、その間の角度になります。アクセルは自動で、**Space がブレーキ**。3 周のタイムを、前の自分の幽霊と競います。ブラウザで開くだけで遊べます。

**▶ 遊ぶ: https://takosasi-dev.github.io/steer-row/** (デスクトップの Chrome・Edge・Firefox。キーボードで遊びます。インストール不要)

![タイトル。斜めの題字と縁石の帯、左に入口、右に今日のコースの札](docs/title.png)

![カーブを走るところ。上の帯にタイム・周・幽霊との差、右上の地図に幽霊の点、下に 10 キーの帯と速さの棒とハンドルの針](docs/play.png)

![自己ベストを縮めた結果の画面。市松の帯と「新しい記録」の札、周ごとの札](docs/result.png)

見た目は「夜のサーキットの計器」です。暗い舗装の地に、選んでいる物は計器の琥珀、自分の車とキーは青、題字とタイムは斜めの Saira、ボタンは傾いた板、画面の切り替わりは市松の帯が横に流れます。

> v0.4.0。人に遊んでもらう確かめはまだです。ハンドルの回る速さ・車の速さ・滑り方は仕様の初期値のままで、人が走って決めた値ではありません。コース 1〜15 は試作で、遊んでから選び直します。

## 遊び方

- 車は勝手に前へ進みます。押しているキーの目盛りの平均へ、ハンドルが決まった速さで回ります。押すキーを横へずらすと、角度を細かく選べます。
- 速いほど小さく回れません。速いまま強く切ると後ろが滑って外へふくらむので、きついカーブの前は Space で減速します。
- 壁に当たると遅くなります(コースの外へは出ません)。
- コースの途中の関門を順に通ってからスタートの線を越えると 1 周。3 周でゴールです。
- 自分の一番速い走りが、線だけの三角(幽霊)になって一緒に走ります。
- 始まりの 3・2・1 の間に押したキーで、ハンドルを先に切っておけます。
- Esc で一時停止。設定で、操作を **W A S D**(A で左いっぱい、D で右いっぱい、S でブレーキ)に替えられます。画面の回転(車が常に上を向く)も切れます。設定の「キーの確かめ」で、同時に押さえたキーが届いているかを見られます。

## 今日のコース

「今日のコース」は日付で決まり、同じ日なら誰でも同じコースです(15 日で一巡)。結果画面の文字をコピーして貼れば比べられます。

```
SteerRow 2026-11-19(今日のコース 8・1回目)
3 周 1:02.35 / 最速の周 0:20.11 / 壁 4 回
https://takosasi-dev.github.io/steer-row/
```

「入門コース」はゆるいカーブだけのコースで、一度走り切るまでタイトルの一番上にあります。「コースを選ぶ」で 16 本から選べます。

## しくみ

- **ゲームの決まりは `core/` にだけ**あります(ハンドル・車の動き・壁・周回・タイム・幽霊)。画面は `sim.snapshot()` と `sim.events()` を読んで描くだけです。Godot の物理エンジンは使っていません。
- 1/120 秒刻みで進め、入力は毎 tick の「10 キーの組(10 ビット)とブレーキ」だけです。向きは長さ 1 のベクトルで持ち、`sin`・`cos` を使わず小さい角度の回転の式で回すので、同じ入力なら同じ走りになります。幽霊は位置ではなく**入力の記録**を同じ計算で再生しています。
- キーは位置(`physical_keycode`)で取るので、JIS 配列でも US 配列でも同じ位置が同じ目盛りです。
- コースは亀の命令(直進・左右の円弧)で書いた `courses/src/*.txt` から `tools/build_courses.py` が作ります。閉じているか・半径・幅・長さ・道が重ならないかを道具が調べます。
- 保存はブラウザの中(localStorage の `steer-row/save`)だけです。サーバーとの通信やアクセス解析はありません。

## 動作環境

- Godot 4.7.2-stable(GDScript、レンダラー Compatibility)
- Web 書き出しはスレッド無し・拡張無し

## 開発

```
# テスト(全件成功で終了コード 0)
godot --headless --import
godot --headless --script res://tests/run_tests.gd

# コースを作る・調べる(Python。--check は調べるだけ)
python tools/build_courses.py
python tools/build_courses.py --check

# Web 書き出し(書き出しテンプレート 4.7.2 が要る)
godot --headless --export-release "Web" build/web/index.html

# 同じことを Python から(GODOT に Godot の場所を入れる)。smoke は本体を窓なしで S0 → 結果まで 2 回通す
python tools/gd.py test
python tools/gd.py export
python tools/gd.py smoke 3000000 --auto
python tools/gd.py smoke-pck      # 書き出した index.pck を本体にして同じことをする

# ブラウザでの確かめ(Node.js と Chrome。窓なし・消音・使い捨てのプロフィールで開き、画面を build/web_shots/ に撮る)
node tests/web/check.mjs
SR_URL=https://takosasi-dev.github.io/steer-row/ node tests/web/check.mjs   # 公開した物を確かめる
node tests/web/shots.mjs     # 全部の画面を 5 つの大きさで撮る(build/web_shots/after/)

# 画面の見た目の決まり(ui/theme.tres)を作り直す
python tools/gd.py run res://tools/make_theme.gd

# 字体を画面の文字に絞る・効果音を作る(Python)
pip install fonttools
python tools/subset_font.py
python tools/gen_sfx.py

# 立体の絵を作り直す(Blender 4.2。窓を出さない)。見出しとアイコンは共通の合成の道具 hero.py を渡した時だけ
blender --background --factory-startup --python tools/art/render.py -- <出力フォルダ>
python tools/art/pack.py <出力フォルダ> [--hero <hero.py のパス>]
python tools/gd.py import
```

`main` に push すると、GitHub Actions がコースの調べ → テスト → Web 書き出し → GitHub Pages への配置を行います(`.github/workflows/pages.yml`)。

## 開発状況

- v0.4.0(立体の絵)。自分の車を Blender で描いた立体の絵にして、画面の右下へ影を落とし、道の下に遠い夜の街の絵を薄く敷いて道より遅く流しました(画面の回転にも付いていく)。幽霊・道・縁石・関門・火花は前と同じくコードで描きます。絵のファイルが無い時は前の図形で描きます。
- v0.3.0(画面の作り直し)。全部の画面を窓なしの Chrome で 1280×720・1920×1080・1024×768・2560×1080 に撮って崩れが無いことを見ています(`tests/web/shots.mjs`)。GPU のある本物の画面での動きの滑らかさは未確認です。
- テストはヘッドレスの Godot で通っています。テスト用の bot(中心線の少し先へ向かう)が 16 本とも 3 周を壁 0 回で走り切ります。
- 窓なしの Chrome(デスクトップ版の Chrome をヘッドレスで)で、起動から S0 → タイトル → 設定 → キーの確かめ → 入門コース 2 回(本物のキーの押す・離すで走る)→ 一時停止・タブが裏に回った時の一時停止 → 結果 → コピー → コースを選ぶ → W A S D・回転なしで壁に当てる、までを通しています(`tests/web/check.mjs`。キーボードだけで S1 → S6 → S2 も通ります)。保存が `steer-row/save` に入り、開き直しても残り、同じサイトのほかのゲームの保存を消さないこと、読み込みの後 3 分の通信が 0 件なことも見ています。
- R-4(幽霊の再生が Web と headless でずれないか)は判定済みで、当たりませんでした: ブラウザで本物のキーで走った記録(壁 16 回・滑りあり)を、ヘッドレスの Godot で再生した最後の位置と、ブラウザの 2 回目に出た幽霊の最後の位置が、どちらも小数 6 桁まで一致しました(差 0 px)。
- まだ確かめていないこと: Edge・Firefox、本物のキーボードでの同時押さえ(隣り合う 2 キーと Space)、音を耳で聞くこと、画面の回転で酔わないか、人に遊んでもらうこと。
- 撤退基準のうち、R-1(10 キーの方が矢印より気持ちよいか)・R-2(3 周を 5 回続けた後の指の疲れ)・R-3(隣り合う 2 キーと Space が届くか)は、人と本物のキーボードが要るので未判定です。

## ライセンス

MIT(`LICENSE`)。同梱の字体 2 つ(本文の Noto Sans JP、題字と数字の Saira Italic)は SIL Open Font License 1.1 です(`THIRD-PARTY-NOTICES.md`、原文は `assets/fonts/OFL_*.txt`)。立体の絵(`assets/art/`・`docs/hero.png`)は `tools/art/` で描いた自作の物で、MIT です。
