# -*- coding: utf-8 -*-
"""さわれる見本（mihon.html）への入口。トップと記事に、apply.py がこの文を差し込む。

見本のページそのものは mihon.html を直接直す（build_site.py は作らない）。直したら、mihon.html の
"dateModified" を直した日にして、apply.py を動かす（sitemap の日付に使う）。
料金やお試しの約束を変えたときは、mihon.html のいちばん下の1行もそろえる。
"""
PAGE = "mihon.html"

NAV = '<a href="mihon.html">動く見本</a>'
HERO = '<a class="btn btn-ghost" href="mihon.html" style="margin:0 -6px">見本を動かす</a>'

# トップの数字3つのすぐ下
BAND = """<style>
.mh{max-width:1120px;margin:0 auto 64px;padding:0 20px}
.mh-in{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,400px);gap:28px 48px;align-items:center;background:#fff;border:1px solid var(--line);border-radius:16px;padding:32px}
.mh h2{font-size:25px;margin-top:4px}
.mh p.intro{margin-top:10px}
.mh .btn{margin-top:18px;background:#fff;color:var(--deep);border:1.5px solid var(--green);padding:12px 24px;font-size:15px}
.mh-p{background:#fff;border:1px solid #CFD8D3;border-radius:4px;box-shadow:0 6px 20px rgba(22,33,30,.08);padding:12px 14px;font-size:13px;line-height:1.5;color:inherit;text-decoration:none;display:block}
.mh-p b{display:block;font-family:var(--serif);font-size:15px;letter-spacing:.2em;padding-bottom:6px;border-bottom:2px solid var(--ink)}
.mh-p span{display:grid;grid-template-columns:22px minmax(0,1fr) auto;padding:6px 2px;border-top:1px solid #EDF1EF;color:#7D8985}
.mh-p b+span{border-top:0}
.mh-p span.x{background:#FFF1E6;color:var(--ink);font-weight:700}
.mh-p span.x i{color:#9A3B22}
.mh-p i{font-style:normal;font-weight:700;color:#2E8B6B}
@media (max-width:820px){.mh{padding:0 16px;margin-bottom:40px}.mh-in{grid-template-columns:minmax(0,1fr);padding:20px 16px;gap:18px}.mh h2{font-size:21px}.mh .btn{width:100%;justify-content:center;min-height:50px}}
</style>
<section class="mh" aria-label="動く見本"><div class="mh-in">
 <div>
  <p class="kicker">登録なしで、すぐ動かせます</p>
  <h2><span class="nw">請求書の間違いを</span><span class="nw">見つけるところを、</span><span class="nw">その場で試せます。</span></h2>
  <p class="intro">架空の請求書16行と納品書を、ボタンひとつで照合します。先生が自分で間違いを入れて、見つかるかを確かめることもできます。</p>
  <a class="btn" href="mihon.html">見本を動かしてみる →</a>
 </div>
 <a class="mh-p" href="mihon.html" tabindex="-1" aria-hidden="true"><b>請求書</b><span><i>✓</i>サージカルマスク 白<em style="font-style:normal">4,960</em></span><span class="x"><i>！</i>アルジネート印象材<em style="font-style:normal">11,880</em></span><span><i>✓</i>超硬石こう 3kg<em style="font-style:normal">6,400</em></span><span><i>✓</i>ボンディング材 5ml<em style="font-style:normal">9,800</em></span></a>
</div></section>"""

# 見本から ?job=nouhin で来た人は、その仕事を選んだところから診断を始める。診断の結果にも見本への入口を出す
TOP_JS = """<script>
(function(){
  var d = document, q = d.getElementById('sd-q'), list = d.getElementById('sd-list');
  if (!q || !list) return;
  function find(k){ return d.querySelector('#q1 input[data-keys~="' + k + '"]'); }
  function link(){
    var old = d.getElementById('sd-mihon'), on = find('nouhin');
    if (old) old.parentNode.removeChild(old);
    if (!on || !on.checked || job === 'nouhin') return;
    var a = d.createElement('a');
    a.id = 'sd-mihon'; a.className = 'btn'; a.href = 'mihon.html'; a.target = '_blank'; a.rel = 'noopener';
    a.style.cssText = 'margin-top:16px;padding:11px 20px;font-size:14.5px;color:var(--deep);border:1.5px solid var(--green)';
    a.textContent = '請求書の照合は、見本を動かせます →';
    list.appendChild(a);
  }
  var job = '';
  try { job = new URLSearchParams(location.search).get('job') || ''; } catch (e) {}
  q.addEventListener('change', link);
  q.addEventListener('input', link);
  var pick = /^[a-z0-9]+$/.test(job) && find(job);
  if (pick && !pick.checked) {
    pick.checked = true;
    pick.dispatchEvent(new Event('change', { bubbles: true }));
  }
})();
</script>"""

# 記事「材料の請求書」の要点の枠のすぐ下と、記事の終わり
ARTICLE = ('<div class="shindan-an" style="max-width:40em;margin:1.4rem auto 0"><b>この照合を、その場で動かせます</b>'
           '<p>架空の請求書16行に、間違いを3つ入れてあります。登録も入力もいりません。</p>'
           '<a class="go" href="mihon.html">見本を動かしてみる</a></div>')
REL = '<li><a href="mihon.html">請求書と納品書の照合を、架空の書類で動かしてみる（見本）</a></li>'
