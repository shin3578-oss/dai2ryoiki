# -*- coding: utf-8 -*-
"""新しく出したページと直したページを、Bing などに知らせる（IndexNow。無料、登録不要）。

Google はこの知らせ方に対応していない。Google へは Search Console の「登録をリクエスト」で1ページずつ知らせる。
知らせても、検索に出るとは限らない。失敗しても、サイトの公開には影響しない。
"""
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://shin3578-oss.github.io/dai2ryoiki/"
JST = timezone(timedelta(hours=9))


def main():
    key = next(p.stem for p in ROOT.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", p.stem))
    since = (datetime.now(JST) - timedelta(days=2)).strftime("%Y-%m-%d")
    xml = (ROOT / "sitemap.xml").read_text("utf-8")
    urls = [u for u, d in re.findall(r"<loc>(.*?)</loc><lastmod>(.*?)</lastmod>", xml) if d >= since]
    if not urls:
        print("この2日で変わったページはありません")
        return
    body = json.dumps({"host": "shin3578-oss.github.io", "key": key,
                       "keyLocation": f"{SITE}{key}.txt", "urlList": urls}).encode()
    print("知らせるページ：", *urls, sep="\n  ")
    if "--dry" in sys.argv:
        return
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        print("受け取り：", urllib.request.urlopen(req, timeout=30).status)
    except (urllib.error.URLError, TimeoutError) as e:
        print("知らせられませんでした（サイトの公開には影響なし）：", e)


if __name__ == "__main__":
    main()
