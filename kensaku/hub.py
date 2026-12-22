# -*- coding: utf-8 -*-
"""一覧ページ（ichiran.html）の文。本数と「当院の数字」は articles.py から自動で入る。"""
from html import escape as esc

from articles import ARTICLES

N = len(ARTICLES)
HUB_TITLE = f"歯科医院のAI活用事例｜院長が自院で試した事務の記録{N}本"
HUB_H1 = f'歯科医院のAI活用と業務効率化。<span class="nw">院長が自院で試した</span><span class="nw">事務の記録{N}本</span>'
HUB_DESC = (f"レセプトの点検、給与の確認、自費の未収、キャンセル対策、口コミの返信など、歯科医院の院長が、AIと一緒に自院で試した事務の記録{N}本の一覧です。"
            "当院で数えた件数と金額、人に残している判断、うまくいかなかったことまで並べました。")

STYLE = """<style>
  .ich{margin:1rem 0 0;}
  .ich>div{padding:1rem 0;border-bottom:1px solid var(--line);}
  .ich dt{font-size:1.05rem;line-height:1.7;font-weight:700;}
  .ich dt a{color:var(--ink);text-decoration-color:var(--green-2);text-underline-offset:.25em;}
  .ich dd{margin:.3rem 0 0;font-size:.98rem;line-height:1.85;color:var(--ink-2);}
</style>"""


def link(slug, text):
    return f'<a href="{slug}.html">{text}</a>'


def rows(articles, key):
    out = []
    for slug, a in articles.items():
        if a["group"] != key:
            continue
        facts = dict(a["yoten"])
        num = a.get("hub") or facts.get("当院の数字") or facts["見分け方"]
        out.append(f'<div><dt>{link(slug, esc(a["label"]))}</dt><dd>{esc(num)}</dd></div>')
    return f'<dl class="ich">{"".join(out)}</dl>'


def hub_body(articles, groups, pages):
    parts = [STYLE,
        "<p>歯科のAIというと、画像診断の話がよく出てきます。ここに並べたのは、受付と院長の手元に残る事務のほうです。</p>",
        "<p>どれも、スタッフ20人台の歯科医院で、院長の私が自分で試しました。件数と金額は当院で数えたもので、ほかの医院でも同じ数字になるとは限りません。</p>"]
    for key, name in groups:
        parts.append(f"<h2>{name}</h2>" + rows(articles, key))
    parts += [
        "<h2>はじめの1つを選ぶなら</h2>",
        "<p>いまのレセコンや予約システムに触らずに始めやすいのは、たとえば"
        + link("kiji-nouhin-matching", "材料の請求書と納品書の突き合わせ") + '（<a href="mihon.html">架空の書類で動かせる見本</a>があります）と、'
        + link("kiji-kuchikomi", "口コミの返信") + "です。口コミの自動返信は、最初のうち、本当に載ったかを毎回見てください。当院は載っていないことに、約2か月気づきませんでした。</p>",
        "<p>1件の金額が大きいのは、" + link("kiji-jihi-mishu", "自費の未収") + "です。"
        "まず1か月分だけ、請求と入金の一覧を見比べてみてください。毎月、手で続けるのは大変でした。</p>",
        "<h2>AIに任せず、人に残していること</h2>",
        "<ul><li>★3以下の口コミへの返信。下書きは届きますが、選んで直して載せるのは院長です</li>"
        "<li>入力もれの候補が出たときに、カルテを開いて確かめること</li>"
        "<li>AIが書いたカルテに、翌朝目を通すこと</li>"
        "<li>給与の振込の、最後の承認</li>"
        "<li>手当の件数のうち、決まりだけでは決められない分</li></ul>",
        "<h2>うまくいかなかったこと</h2>",
        "<ul><li>" + link("kiji-shuichi-kaigi", "候補の患者さんを毎朝出すリスト") + "は20日で止まりました。毎週の会議で話す形に変えています</li>"
        "<li>" + link("kiji-asa-junbi", "院長あてに予定を届ける朝のまとめ") + "は8月に止めました。続いたのは、スタッフ全員に今日の仕事を配るほうです</li>"
        "<li>" + link("kiji-kuchikomi", "口コミの自動返信") + "は、約2か月、1件も投稿できていませんでした</li>"
        "<li>" + link("kiji-akiwaku", "一斉配信をしていた公式LINE") + "は、友だちの約46%にブロックされていました</li>"
        "<li>" + link("kiji-yoyaku-30fun", "30分に縮めた予約") + "は、26件のうち13件が60分に戻りました</li></ul>",
        "<h2>先生の医院で始めるなら</h2>",
        "<p>ご自分で作る方には、記事の続きに作り方を書いています（noteの有料記事、1本980円）。"
        "作るところから任せたい方は、下の無料診断からどうぞ。</p>",
        '<div class="shindan-an"><b>先生の医院なら、どの仕事から減らせるか</b>'
        "<p>5つの質問に1分ほどで答えると、選んだ仕事に合う当院の実例がその場で並びます。無料です。</p>"
        '<a class="go" href="index.html#shindan">無料の自動化診断をはじめる</a></div>',
    ]
    return "\n".join(parts)
