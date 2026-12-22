# 第2領域 — 公開サイト

医科・歯科クリニック向けAI自動化サービス「第2領域」の営業ページ。

## 公開中

**https://shin3578-oss.github.io/dai2ryoiki/**

2026-08-18 公開。HTTPS有効。

## 独自ドメインに移すとき

1. ドメインを取得する（予定：`dai2ryoiki.com`）
2. DNSに GitHub Pages 向けのレコードを登録する
3. Settings → Pages → Custom domain に入力して保存
   → 旧URL（github.io）から新ドメインへ **301で転送される**
4. 手元の `config.json` に `domain` を入れて `python build_site.py` を実行し、
   canonical・OGP・構造化データ・sitemap を新URLに切り替えてから push
5. Search Console は新ドメインで**別プロパティを作り直し**、アドレス変更ツールで旧→新を申告

## ファイル

| ファイル | 中身 |
|---|---|
| `index.html` | トップページ |
| `mihon.html` | さわれる見本。架空の請求書と納品書を、その場で照合できるページ（このリポジトリだけにある。`build_site.py` は作らない） |
| `untei.html` | 運営者情報 |
| `privacy.html` | プライバシーポリシー |
| `img/` | 画像（`og.png` はトップ等のSNS共有用。記事ページは各記事のサムネイルを共有画像に使う） |
| `ichiran.html` | 記事を仕事の種類ごとに並べた一覧（`kensaku/` から自動で作る） |
| `kensaku/` | 検索向けの題・説明文・要点と、それを入れるプログラム |
| `robots.txt` / `sitemap.xml` / `feed.xml` | 検索エンジン向け |

## 直し方

**このリポジトリのHTMLを直接編集しない。** 元データは手元にある。

```
Desktop\AI\_work\2026-07-19_ChairsideHP\
  chairside.html      ← 本体（ここを直す）
  untei_body.html   ← 運営者情報
  privacy_body.html ← プライバシーポリシー
  config.json       ← ドメイン・アナリティクス・Search Consoleの値
  build_site.py     ← site\ に公開用ファイルを書き出す
  apply_photos.py   ← canva\ の写真を埋め込み直す
  build_menu.py     ← 自動化台帳から販売メニューを作り直す
  shot.py           ← PC/スマホで撮って目視確認する
  form\             ← お問い合わせ受付（GAS）
```

直したら `python build_site.py` → `site\` の中身をこのリポジトリへ。

**記事を足したとき・作り直したときは、公開の前に必ず `python kensaku/apply.py` を動かす。**
検索に出る題と説明文、要点の枠、関連記事、無料診断への案内、一覧ページ（`ichiran.html`）、
`sitemap.xml`、`feed.xml` をまとめて入れる。トップと記事に出す「さわれる見本」への入口（文は `kensaku/mihon.py`）も、ここで入る。`build_site.py` は、これらを知らないので消してしまう。
新しい記事は、先に `kensaku/articles.py` へ1本ぶん足す。

公開したら、Search Console の「URL検査」で新しい記事のアドレスを入れ、「インデックス登録をリクエスト」を1回押す。
github.io のサイトはサイトマップを読んでもらえないことが多く、押さないと Google に見つけてもらえない（2026-12-22 に確認）。

## さわれる見本（mihon.html）

- 直すときは `mihon.html` を直接直し、中の `dateModified` を直した日にして `python kensaku/apply.py` を動かす。
- 会社名、品名、金額は全部架空。照合の計算は、見本のために小さく書いたもの（医院に渡す仕組みの中身は載せない）。
- 料金やお試しの約束を変えたら、いちばん下の1行もそろえる。
- 進み具合は GA4 に `mihon_run` → `mihon_kekka` → `mihon_jibun` → `mihon_go` の名前だけを送る。週報に人数が出る。

## 補足

- 事業者（医療機関）向けのため、特定商取引法の通信販売には該当しない（同法26条）。
  `untei.html` は信用のために自主的に開示しているもの。
- サイトのイラストは生成AIで作っている（運営者情報にも明記）。写真風の人物画像は使っていない。
- お問い合わせはGASのウェブアプリで受け、スプレッドシートに記録して院長へメール通知する。
