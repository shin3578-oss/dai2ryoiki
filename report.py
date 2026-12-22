# -*- coding: utf-8 -*-
"""第2領域 ウィークリーレポート

サイトのアクセス状況をGA4から取り、LINEワークスの院長DMへ週1通送る。
公開直後で訪問者0の日が続くため、毎晩の配信は2026-08-24に週1（月曜21時）へ落とした。
記事や検索から人が来はじめたら、毎晩の配信に戻す。
通知は apotool の lw_notify.yml を呼び出して行う（この置き場に鍵を持たない）。
"""
import json
import os
import re
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

PROPERTY = "550291203"          # Dai2Ryoiki Site（GA4）
SC_SITE = "https://shin3578-oss.github.io/dai2ryoiki/"   # Search Consoleのプロパティ
SITE = "https://shin3578-oss.github.io/dai2ryoiki/"
JST = timezone(timedelta(hours=9))
WD = "月火水木金土日"
OPEN = "2026-08-18"          # 公開日（ここからの累計を出す）


def token():
    data = urllib.parse.urlencode({
        "client_id": os.environ["GOOGLE_CLIENT_ID"],
        "client_secret": os.environ["GOOGLE_CLIENT_SECRET"],
        "refresh_token": os.environ["GOOGLE_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }).encode()
    r = urllib.request.Request("https://oauth2.googleapis.com/token", data=data)
    return json.load(urllib.request.urlopen(r, timeout=30))["access_token"]


def report(tok, body):
    r = urllib.request.Request(
        f"https://analyticsdata.googleapis.com/v1beta/properties/{PROPERTY}:runReport",
        data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=60))


def search_console(tok, days_back_from, days_back_to):
    """Search Consoleの検索実績。データは2〜3日遅れるので少し前の期間を見る。
    権限が無い・データが無い場合は None を返し、レポートからその節を落とす。"""
    now = datetime.now(JST)
    s_ = (now - timedelta(days=days_back_from)).strftime("%Y-%m-%d")
    e_ = (now - timedelta(days=days_back_to)).strftime("%Y-%m-%d")
    site = urllib.parse.quote(SC_SITE, safe="")
    def q(body):
        r = urllib.request.Request(
            f"https://www.googleapis.com/webmasters/v3/sites/{site}/searchAnalytics/query",
            data=json.dumps(body).encode(),
            headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
        return json.load(urllib.request.urlopen(r, timeout=60)).get("rows", [])
    try:
        total = q({"startDate": s_, "endDate": e_})
        words = q({"startDate": s_, "endDate": e_, "dimensions": ["query"], "rowLimit": 5})
    except Exception:
        return None
    if not total:
        return {"impressions": 0, "clicks": 0, "position": 0, "words": [], "from": s_, "to": e_}
    t = total[0]
    return {"impressions": int(t["impressions"]), "clicks": int(t["clicks"]),
            "position": t["position"],
            "words": [(w["keys"][0], int(w["impressions"]), int(w["clicks"]), w["position"])
                      for w in words],
            "from": s_, "to": e_}


def indexed(tok):
    """サイトの地図（sitemap.xml）の全ページについて、Googleに登録されているかを1ページずつ聞く。
    (登録された数, 全部の数) を返す。無料（1日2,000回まで）。聞けなかったときは None。"""
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sitemap.xml"),
                  encoding="utf-8") as f:
            urls = re.findall(r"<loc>(.*?)</loc>", f.read())

        def ask(u):
            r = urllib.request.Request(
                "https://searchconsole.googleapis.com/v1/urlInspection/index:inspect",
                data=json.dumps({"inspectionUrl": u, "siteUrl": SC_SITE}).encode(),
                headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
            res = json.load(urllib.request.urlopen(r, timeout=60))
            return res["inspectionResult"]["indexStatusResult"].get("verdict") == "PASS"

        with ThreadPoolExecutor(8) as ex:      # 1ページに数秒かかるので、8ページずつ同時に聞く
            ok = sum(ex.map(ask, urls))
        return (ok, len(urls)) if urls else None
    except Exception as e:
        print(f"[Googleへの登録の数を取れませんでした：{e}]")
        return None


def one(res, i=0):
    rows = res.get("rows", [])
    return int(float(rows[0]["metricValues"][i]["value"])) if rows else 0


def listing(res, limit=5):
    out = []
    for row in res.get("rows", [])[:limit]:
        out.append((row["dimensionValues"][0]["value"],
                    int(float(row["metricValues"][0]["value"]))))
    return out


# 参照元（?utm_source=… か、来る前のサイト）を、読んで分かる名前に直す
SOURCE = {"(direct)": "直接アクセス（URLを直接開いた）", "google": "Google検索",
          "bing": "Bing検索", "yahoo": "Yahoo!検索",
          "letter": "院長あての手紙", "x_final": "Xの最終回", "x_pin": "Xの固定ポスト",
          "t.co": "X", "note.com": "note", "l.threads.com": "Threads",
          "threads.net": "Threads", "l.instagram.com": "Instagram",
          "instagram.com": "Instagram"}
# サイトが送っている目印（index.html の診断のプログラム）。上から順に進む
STEPS = [("shindan_view", "診断の欄まで来た"), ("shindan_start", "答えはじめた"),
         ("shindan_result", "結果を見た"), ("soudan_open", "相談欄に書きはじめた"),
         ("contact_submit", "送信した")]
# さわれる見本（mihon.html）が送っている目印。上から順に進む
MIHON = [("mihon_run", "見本を動かした"), ("mihon_kekka", "見つかった行を見た"),
         ("mihon_jibun", "自分で間違いを入れて試した"), ("mihon_go", "見本から診断へ進んだ")]


def funnel(tok, rng, steps=STEPS):
    """診断から相談まで（または見本）の人数を、入口ごとに返す。{参照元: [段ごとの人数]}
    自分で試した分（?utm_source=test）は数えない。取れないときは None（レポートは止めない）。"""
    names = [n for n, _ in steps]
    try:
        res = report(tok, {"dateRanges": rng,
                           "dimensions": [{"name": "sessionSource"}, {"name": "eventName"}],
                           "metrics": [{"name": "totalUsers"}],
                           "dimensionFilter": {"filter": {
                               "fieldName": "eventName", "inListFilter": {"values": names}}},
                           "limit": 500})
    except Exception:
        return None
    out = {}
    for row in res.get("rows", []):
        src, ev = (d["value"] for d in row["dimensionValues"])
        if src == "test":
            continue
        out.setdefault(src, [0] * len(names))[names.index(ev)] += int(row["metricValues"][0]["value"])
    return out


def funnel_lines(data):
    if data is None:
        return ["診断から相談まで", "　数字を取れませんでした", ""]
    total = [sum(v[i] for v in data.values()) for i in range(len(STEPS))]
    L = ["診断から相談まで"]
    L += [f"　{label}　{n}人" for (_, label), n in zip(STEPS, total)]
    if data:
        L += ["　入口ごと（来た→始めた→結果→相談欄→送信）"]
        for src, v in sorted(data.items(), key=lambda x: -x[1][0]):
            L.append(f"　　{SOURCE.get(src, src)}　" + "→".join(map(str, v)))
    if total[0] >= 30:
        # いちばん人が減った段を1つだけ知らせる
        drop = [(total[i] - total[i + 1], i) for i in range(len(STEPS) - 1)]
        n, i = max(drop)
        if n > 0:
            L.append(f"　いちばん減った所　「{STEPS[i][1]}」のあと（{n}人）")
    elif total[0]:
        L.append("　まだ人数が少ないので、良し悪しは決めません（30人から見ます）")
    return L + [""]


def mihon_lines(data):
    """さわれる見本の人数。だれも動かしていない週は1行だけにする"""
    if data is None:
        return ["さわれる見本", "　数字を取れませんでした", ""]
    total = [sum(v[i] for v in data.values()) for i in range(len(MIHON))]
    if not any(total):
        return ["さわれる見本　動かした人はいませんでした", ""]
    return ["さわれる見本"] + [f"　{label}　{n}人" for (_, label), n in zip(MIHON, total)] + [""]


def main():
    tok = token()
    now = datetime.now(JST)
    today = now.strftime("%Y-%m-%d")
    s7 = (now - timedelta(days=6)).strftime("%Y-%m-%d")       # この1週間（今日を含む7日）
    p_from = (now - timedelta(days=13)).strftime("%Y-%m-%d")  # その前の1週間
    p_to = (now - timedelta(days=7)).strftime("%Y-%m-%d")
    rng = [{"startDate": s7, "endDate": today}]

    total = report(tok, {"dateRanges": rng,
                         "metrics": [{"name": "activeUsers"},
                                     {"name": "screenPageViews"},
                                     {"name": "averageSessionDuration"}]})
    before = report(tok, {"dateRanges": [{"startDate": p_from, "endDate": p_to}],
                          "metrics": [{"name": "activeUsers"}]})
    src = report(tok, {"dateRanges": rng,
                       "dimensions": [{"name": "sessionSource"}],
                       "metrics": [{"name": "activeUsers"}],
                       "orderBys": [{"metric": {"metricName": "activeUsers"}, "desc": True}]})
    pages = report(tok, {"dateRanges": rng,
                         "dimensions": [{"name": "pagePath"}],
                         "metrics": [{"name": "screenPageViews"}],
                         "orderBys": [{"metric": {"metricName": "screenPageViews"}, "desc": True}]})
    allt = report(tok, {"dateRanges": [{"startDate": OPEN, "endDate": today}],
                        "metrics": [{"name": "activeUsers"}]})

    users, views = one(total, 0), one(total, 1)
    secs = 0
    if total.get("rows"):
        secs = int(float(total["rows"][0]["metricValues"][2]["value"]))
    ycount = one(before)
    diff = users - ycount
    arrow = "前の週と同じ" if diff == 0 else (f"前の週より{diff}人増" if diff > 0 else f"前の週より{-diff}人減")
    span = f"{s7[5:].replace('-', '/')}〜{today[5:].replace('-', '/')}"

    L = [f"【第2領域 ウィークリーレポート】{now.month}月{now.day}日"
         f"（{WD[now.weekday()]}）21時", f"この1週間（{span}）", ""]
    if users == 0:
        L += ["訪問者はいませんでした。", "",
              "まだ検索から見つけてもらえる段階ではないので、想定どおりです。",
              "記事を出す・リンクをもらうまでは、この数字は動きません。"]
    else:
        L += [f"訪問者　　　{users}人（{arrow}）",
              f"ページ表示　{views}回"]
        if secs:
            L.append(f"滞在時間　　平均 {secs // 60}分{secs % 60}秒")
        L.append("")
        if src.get("rows"):
            L.append("どこから来たか")
            for n, v in listing(src):
                L.append(f"　{SOURCE.get(n, n)}　{v}人")
            L.append("")
        L += mihon_lines(funnel(tok, rng, MIHON))
        L += funnel_lines(funnel(tok, rng))
        if pages.get("rows"):
            L.append("よく見られたページ")
            for n, v in listing(pages, 3):
                label = {"/dai2ryoiki/": "トップ",
                         "/dai2ryoiki/index.html": "トップ",
                         "/dai2ryoiki/mihon.html": "さわれる見本",
                         "/dai2ryoiki/untei.html": "運営者情報",
                         "/dai2ryoiki/privacy.html": "プライバシーポリシー"}.get(n, n)
                L.append(f"　{label}　{v}回")
            L.append("")
    sc = search_console(tok, 9, 3)   # 3日前までの7日間（Search Consoleは2〜3日遅れる）
    if sc is not None:
        if L and L[-1] != "":
            L.append("")
        L += [f"── 検索での見え方（{sc['from'][5:].replace('-','/')}〜{sc['to'][5:].replace('-','/')}）"]
        if sc["impressions"] == 0:
            L.append("　検索結果にはまだ出ていません")
        else:
            L.append(f"　検索結果に出た回数　{sc['impressions']}回")
            L.append(f"　そこから来た人　　　{sc['clicks']}人")
            L.append(f"　平均の順位　　　　　{sc['position']:.1f}位")
            if sc["words"]:
                L.append("　拾えている言葉")
                for w, imp, clk, pos in sc["words"]:
                    L.append(f"　　{w}　{imp}回・{pos:.0f}位")

    idx = indexed(tok)
    if idx:
        if sc is None:
            L.append("── 検索での見え方")
        L.append(f"　Googleに登録されたページ　{idx[0]}／{idx[1]}ページ")

    if L and L[-1] != "":
        L.append("")
    L += [f"公開してからの累計　{one(allt)}人", "",
          "問い合わせが入ったときは、別途メールが届きます。", SITE]

    msg = "\n".join(L)
    print(msg)

    if os.environ.get("NO_NOTIFY", "").lower() in ("1", "true", "yes"):
        print("\n[no_notify が指定されているため送信しません（動作確認用）]")
        return
    pat = os.environ.get("NOTIFY_PAT", "")
    if not pat:
        print("\n[NOTIFY_PAT が無いため送信しません]")
        return
    req = urllib.request.Request(
        "https://api.github.com/repos/shin3578-oss/apotool-automation/actions/workflows/lw_notify.yml/dispatches",
        data=json.dumps({"ref": "main", "inputs": {
            "message": msg, "bot_id": "12786828"}}).encode(),
        headers={"Authorization": "Bearer " + pat, "Accept": "application/vnd.github+json",
                 "User-Agent": "dai2ryoiki-report", "Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=30)
    print("\n[LINEワークスへ送信しました]")


if __name__ == "__main__":
    main()
