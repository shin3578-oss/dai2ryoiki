# -*- coding: utf-8 -*-
"""記事のページに、検索向けの直しを入れる（何度動かしても結果は同じ）。

使い方（サイトの公開用フォルダで）:
    python kensaku/apply.py            … 入れる
    python kensaku/apply.py --check    … 入っているかを調べるだけ（書き換えない）

入れるもの
  1. 検索結果に出る題と説明文（<title> と description）。見出し（h1）とSNS用の題は変えない
  2. 書いた人の1行、歯科の先生向けの要点の枠、図の説明
  3. 記事の終わりに、関連記事3本と無料診断への案内
  4. 検索エンジン向けの情報（書いた人、画像、記事の場所）
  5. 21本の一覧ページ、ブログ一覧の題と入口、sitemap.xml、feed.xml
  6. さわれる見本（mihon.html）への入口。トップと、材料の請求書の記事（文は kensaku/mihon.py）

build_site.py で作り直すと 1〜4 と 6 は消えるので、作り直したあと、公開の前に毎回これを動かす。
新しい記事は kensaku/articles.py に1本ぶん足す。足し忘れた記事は、最後に名前を出して知らせる。
"""
import argparse
import html
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from articles import ARTICLES, GROUPS  # noqa: E402
import mihon  # noqa: E402

SITE = "https://shin3578-oss.github.io/dai2ryoiki/"
NAME = "第2領域"
AUTHOR = "水島鷹彦"
HUB = "ichiran.html"
JST = timezone(timedelta(hours=9))
esc = html.escape

STYLE = """<style>
  .art-by{margin-top:.35rem;font-size:.9rem;color:var(--ink-3);}
  .art-by a{color:inherit;}
  .yoten{max-width:40em;margin:2rem auto 0;padding:1.3rem 1.5rem 1.5rem;border:1px solid var(--line);border-left:4px solid var(--green-2);border-radius:0 12px 12px 0;background:var(--surface);}
  .yoten-h{font-size:.95rem;font-weight:700;color:var(--ink);}
  .yoten dl{margin:.6rem 0 0;}
  .yoten dt{margin-top:.8rem;font-size:.82rem;font-weight:700;color:var(--green-2);}
  .yoten dd{margin:.15rem 0 0;font-size:1rem;line-height:1.85;color:var(--ink-2);}
  .yoten-n{margin-top:1.1rem;padding-top:.9rem;border-top:1px solid var(--line);font-size:.88rem;line-height:1.8;color:var(--ink-3);}
  .rel{margin-top:2.8rem;padding-top:1.8rem;border-top:1px solid var(--line);}
  .rel-h{font-size:1.02rem;font-weight:700;color:var(--ink);}
  .art .rel ul{margin:.7rem 0 0;padding:0;list-style:none;}
  .art .rel li{margin:0;border-bottom:1px solid var(--line);}
  .art .rel li a{display:block;padding:.85rem 0;font-size:1rem;line-height:1.7;color:var(--ink);text-decoration:none;}
  .art .rel li a:hover{color:var(--green-2);text-decoration:underline;}
  .shindan-an{margin-top:2.4rem;padding:1.5rem;border-radius:12px;background:var(--green-soft);}
  .shindan-an b{display:block;font-size:1.05rem;color:var(--ink);}
  .art .shindan-an p{margin-top:.5rem;font-size:.98rem;line-height:1.85;}
  .shindan-an a.go{display:inline-block;margin-top:1rem;padding:.8rem 1.4rem;border-radius:999px;background:var(--green);color:var(--surface);font-weight:700;text-decoration:none;}
</style>"""


def block(name, body):
    return f"<!-- kensaku:{name} -->{body}<!-- /kensaku:{name} -->"


def strip_blocks(s):
    """前に入れた分を外して、もとの形に戻す"""
    return re.sub(r"[ \t]*<!-- kensaku:(\w+) -->.*?<!-- /kensaku:\1 -->\n?", "", s, flags=re.S)


def one(pattern, repl, s, what, flags=re.S):
    out, n = re.subn(pattern, lambda m: repl(m) if callable(repl) else repl, s, count=1, flags=flags)
    if n != 1:
        raise SystemExit(f"差し込む場所が見つかりません：{what}")
    return out


def h1_text(s):
    return re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)[1]).strip()


def ld_of(s, kind):
    for m in re.finditer(r'(<script type="application/ld\+json">)(.*?)(</script>)', s, re.S):
        try:
            d = json.loads(m[2])
        except ValueError:
            continue
        if d.get("@type") == kind:
            return m, d
    return None, None


def apply_article(slug, a, s):
    s = strip_blocks(s)
    url = f"{SITE}{slug}.html"
    s = one(r"<title>.*?</title>", f"<title>{esc(a['title'])}｜{NAME}</title>", s, "題")
    s = one(r'(<meta name="description" content=")[^"]*(">)',
            lambda m: m[1] + esc(a["desc"]) + m[2], s, "説明文")

    # 書いた人の1行。元の「2026年…　第2領域」の行のすぐ下
    by = (f'      ' + block("by", f'<p class="art-by">書いた人：<a href="untei.html">{AUTHOR}</a>'
          "（筆名。開業12年目の歯科医院長）</p>") + "\n")
    s = one(r'(<p class="art-meta">.*?</p>\n)', lambda m: m[1] + by, s, "日付の行")

    # 要点の枠。見出し画像のすぐ下
    dl = "".join(f"<dt>{esc(k)}</dt><dd>{esc(v)}</dd>" for k, v in a["yoten"])
    box = ("      " + block("yoten", STYLE + '<aside class="yoten" aria-label="記事の要点">'
           '<div class="yoten-h">歯科の先生へ、先に要点</div><dl>' + dl + "</dl><p class=\"yoten-n\">作り方の細かいところは、noteの有料記事（980円）に書いています。</p></aside>") + "\n")
    if a.get("mihon"):
        box += "      " + block("mihon", mihon.ARTICLE) + "\n"
    s = one(r'(<img class="art-hero"[^>]*>\n)', lambda m: m[1] + box, s, "見出し画像")

    # 図の説明。記事のほうで書いてあるものは、そのまま残す
    for f, alt in a["alt"].items():
        if f'src="img/{f}"' not in s:
            raise SystemExit(f"{slug}: 図がありません {f}")
        s = s.replace(f'<img src="img/{f}" alt=""', f'<img src="img/{f}" alt="{esc(alt)}"')

    # 関連記事と無料診断への案内。noteへのボタンのあと、記事の終わり
    rel = "".join(f'<li><a href="{r}.html">{esc(ARTICLES[r]["label"])}</a></li>' for r in a["rel"])
    if a.get("mihon"):
        rel = mihon.REL + rel
    end = ("          " + block("end",
           '<div class="shindan-an"><b>先生の医院なら、どの仕事から減らせるか</b>'
           "<p>5つの質問に1分ほどで答えると、選んだ仕事に合う当院の実例がその場で並びます。無料です。</p>"
           '<a class="go" href="index.html#shindan">無料の自動化診断をはじめる</a></div>'
           '<nav class="rel" aria-label="関連記事"><div class="rel-h">あわせて読む</div><ul>'
           + rel + f'<li><a href="{HUB}">院長が自院で試した事務の記録、全部の一覧</a></li></ul></nav>') + "\n")
    s = re.sub(r'[ \t]*<p[^>]*><a href="index\.html#contact"[^>]*>うちの医院でもできるか聞いてみる</a></p>\n', "", s)
    s = one(r'(<div class="art-end">.*?)([ \t]*</div>)', lambda m: m[1] + end + m[2], s, "記事の終わり")

    # 検索エンジン向けの情報
    m, d = ld_of(s, "BlogPosting")
    if not m:
        raise SystemExit(f"{slug}: BlogPosting がありません")
    d["description"] = a["desc"]
    d["author"] = {"@type": "Person", "name": AUTHOR, "url": SITE + "untei.html", "jobTitle": "歯科医院長"}
    d["image"] = re.search(r'property="og:image" content="([^"]+)"', s)[1]
    d["url"] = url
    d["mainEntityOfPage"] = url
    s = s[:m.start(2)] + "\n" + json.dumps(d, ensure_ascii=False, indent=1) + "\n" + s[m.end(2):]
    return s


def hub_page(base, pages, today):
    """一覧ページ。記事ページを型にして、頭と足をそろえる"""
    from hub import HUB_TITLE, HUB_H1, HUB_DESC, hub_body
    s = strip_blocks(base)
    url = SITE + HUB
    old_url = re.search(r'rel="canonical" href="([^"]+)"', s)[1]
    s = s.replace(old_url, url)
    for pat, val in ((r"<title>.*?</title>", f"<title>{HUB_TITLE}｜{NAME}</title>"),):
        s = one(pat, val, s, "一覧の題")
    for key in ('name="description"', 'property="og:description"'):
        s = one(rf'(<meta {key} content=")[^"]*(">)', lambda m: m[1] + esc(HUB_DESC) + m[2], s, key)
    s = one(r'(<meta property="og:title" content=")[^"]*(">)', lambda m: m[1] + HUB_TITLE + "｜" + NAME + m[2], s, "og")
    s = one(r'(<meta property="og:image" content=")[^"]*(">)', lambda m: m[1] + SITE + "img/og.png" + m[2], s, "og:image")
    s = re.sub(r'<meta property="og:image:(width|height)"[^>]*>\n', "", s)
    d = datetime.strptime(today, "%Y-%m-%d")
    body = (f'<main id="top">\n  <section>\n    <div class="wrap narrow">\n'
            f'      <div class="kicker"><span class="eyebrow">一覧</span></div>\n'
            f'      <h1 class="h2">{HUB_H1}</h1>\n'
            f'      <p class="art-meta">{d.year}年{d.month}月{d.day}日　{NAME}</p>\n'
            f'      <p class="art-by">書いた人：<a href="untei.html">{AUTHOR}</a>（筆名。開業12年目の歯科医院長）</p>\n'
            f'      {STYLE}\n      <div class="art">\n{hub_body(ARTICLES, GROUPS, pages)}\n      </div>\n    </div>\n  </section>\n</main>')
    s = one(r'<main id="top">.*?</main>', lambda m: body, s, "本文")
    m, _ = ld_of(s, "BlogPosting")
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": HUB_H1.replace('<span class="nw">', "").replace("</span>", ""),
          "url": url, "inLanguage": "ja", "description": HUB_DESC, "dateModified": today,
          "author": {"@type": "Person", "name": AUTHOR, "url": SITE + "untei.html", "jobTitle": "歯科医院長"},
          "publisher": {"@type": "Organization", "name": NAME, "url": SITE}}
    return s[:m.start(2)] + "\n" + json.dumps(ld, ensure_ascii=False, indent=1) + "\n" + s[m.end(2):]


def blog_page(s):
    s = strip_blocks(s)
    title = f"歯科医院のAI活用ブログ｜院長が自院の数字で書く事務の減らし方｜{NAME}"
    desc = ("歯科医院の院長が、レセプトの点検、給与の確認、口コミの返信、キャンセル対策などの事務を、"
            "自院でAIに任せた記録です。件数や金額は自院で数えたもの。うまくいかなかったことも、そのまま書いています。")
    s = one(r"<title>.*?</title>", f"<title>{title}</title>", s, "ブログの題")
    s = one(r'(<meta name="description" content=")[^"]*(">)', lambda m: m[1] + desc + m[2], s, "ブログの説明")
    link = ("        " + block("hub", f'<p class="yl-lead"><a href="{HUB}" style="text-decoration:underline;">'
            "仕事の種類から探す（全部の一覧と、当院の数字）</a></p>") + "\n")
    return one(r'(<p class="yl-lead">.*?</p>\n)', lambda m: m[1] + link, s, "ブログの前書き")


def top_page(s):
    """トップに、さわれる見本への入口を入れる。本文のほかの所は変えない"""
    s = strip_blocks(s)
    s = one(r'(<nav><a href="#service">[^<]*</a>)', lambda m: m[1] + block("mihonnav", mihon.NAV), s, "トップのメニュー")
    s = one(r'(\n)([ \t]*<a class="btn btn-ghost" href="#price">)',
            lambda m: m[1] + "   " + block("mihonhero", mihon.HERO) + "\n" + m[2], s, "トップの「料金を見る」")
    s = one(r'(<section class="proof">.*?</section>\n)', lambda m: m[1] + block("mihon", mihon.BAND) + "\n", s, "トップの数字3つ")
    return one(r'(\n)(</body>)', lambda m: m[1] + block("mihonjs", mihon.TOP_JS) + "\n" + m[2], s, "トップの終わり")


def read(p):
    raw = p.read_bytes().decode("utf-8")
    return raw.replace("\r\n", "\n"), "\r\n" in raw


def write(p, s, crlf, check, changed):
    data = (s.replace("\n", "\r\n") if crlf else s).encode("utf-8")
    if not p.exists() or p.read_bytes() != data:
        changed.append(p.name)
        if not check:
            p.write_bytes(data)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="書き換えずに、足りないページだけ知らせる")
    ap.add_argument("--date", default=datetime.now(JST).strftime("%Y-%m-%d"), help="直した日（公開する日）")
    args = ap.parse_args()
    changed, missing, pages = [], [], {}

    state = HERE / "lastmod.json"          # 中身が変わった日の控え。sitemap の日付に使う
    last = json.loads(state.read_text("utf-8")) if state.exists() else {}

    def put(p, s, crlf):
        n = len(changed)
        write(p, s, crlf, args.check, changed)
        if len(changed) > n or p.name not in last:
            last[p.name] = args.date

    for p in sorted(ROOT.glob("kiji-*.html")):
        s, crlf = read(p)
        a = ARTICLES.get(p.stem)
        if not a:
            missing.append(p.stem)
            put(p, strip_blocks(s), crlf)   # ほかの記事を型にして作ったとき、前の記事の枠が残らないように外す
        else:
            s = apply_article(p.stem, a, s)
            put(p, s, crlf)
        _, d = ld_of(s, "BlogPosting")
        pages[p.stem] = {"h1": h1_text(s), "date": d["datePublished"], "desc": a["desc"] if a else d["description"]}
        last.setdefault(p.name, d.get("dateModified", d["datePublished"]))

    base, crlf = read(ROOT / "kiji-recept-check.html")
    hub_file = ROOT / HUB
    hub_day = args.date
    if hub_file.exists():                  # 中身が同じなら、日付も変えない
        old_day = last.get(HUB, args.date)
        if hub_file.read_bytes() == hub_page(base, pages, old_day).replace("\n", "\r\n").encode("utf-8"):
            hub_day = old_day
    put(hub_file, hub_page(base, pages, hub_day), True)
    s, crlf = read(ROOT / "blog.html")
    put(ROOT / "blog.html", blog_page(s), crlf)

    # さわれる見本。トップの入口と、sitemap の日付（見本のページに書いてある「直した日」）
    s, crlf = read(ROOT / "index.html")
    write(ROOT / "index.html", top_page(s), crlf, args.check, changed)
    last[mihon.PAGE] = ld_of(read(ROOT / mihon.PAGE)[0], "WebPage")[1]["dateModified"]

    order = sorted(pages, key=lambda k: pages[k]["date"], reverse=True)
    names = ["", mihon.PAGE, "blog.html", HUB] + [k + ".html" for k in order] + ["untei.html", "privacy.html"]
    L = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for n in names:
        day = last.get(n)
        L.append(f"<url><loc>{SITE}{n}</loc>" + (f"<lastmod>{day}</lastmod>" if day else "") + "</url>")
    write(ROOT / "sitemap.xml", "\n".join(L + ["</urlset>", ""]), True, args.check, changed)

    newest = max(last.values())
    F = ['<?xml version="1.0" encoding="utf-8"?>', '<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="ja">',
         f"<title>{NAME}｜歯科医院のAI活用ブログ</title>", f'<link href="{SITE}blog.html"/>',
         f'<link rel="self" href="{SITE}feed.xml"/>', f"<id>{SITE}</id>",
         f"<updated>{newest}T00:00:00+09:00</updated>", f"<author><name>{AUTHOR}</name></author>"]
    for k in order:
        u = f"{SITE}{k}.html"
        F.append(f'<entry><title>{esc(pages[k]["h1"])}</title><link href="{u}"/><id>{u}</id>'
                 f'<published>{pages[k]["date"]}T00:00:00+09:00</published>'
                 f'<updated>{last[k + ".html"]}T00:00:00+09:00</updated><summary>{esc(pages[k]["desc"])}</summary></entry>')
    write(ROOT / "feed.xml", "\n".join(F + ["</feed>", ""]), False, args.check, changed)
    if not args.check:
        state.write_text(json.dumps(last, ensure_ascii=False, indent=1, sort_keys=True) + "\n", "utf-8")

    print(("直しが要るページ" if args.check else "書き換えたページ") + f"：{len(changed)}  {' '.join(changed)}")
    if missing:
        print("kensaku/articles.py にまだ無い記事：" + " ".join(missing))
    return 1 if (missing or (args.check and changed)) else 0


if __name__ == "__main__":
    sys.exit(main())
