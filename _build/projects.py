"""Генератор страниц проектов сайта фриланса: freelance/projects/<slug>/index.html.
Запуск: python3 _build/projects.py  (из корня репозитория)."""
import html, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import charts as C
E = lambda s: html.escape(str(s), quote=False)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CSS = r'''
:root{--bg:#0d1215;--bg2:#10171b;--card:#141c21;--line:#24313a;--text:#e8edf0;--muted:#94a1ab;
 --acc:#1fc490;--acc2:#16a37a;--accsoft:rgba(31,196,144,.12);--accline:rgba(31,196,144,.38);--grid:rgba(255,255,255,.035);
 --s1:#1fc490;--s2:#ff8a4c;--s3:#4f8cff}
:root[data-theme="light"]{--bg:#f6f8f7;--bg2:#eef3f1;--card:#fff;--line:#dbe3df;--text:#17201c;--muted:#5b6862;
 --acc:#0f9b70;--acc2:#0c8661;--accsoft:rgba(15,155,112,.10);--accline:rgba(15,155,112,.35);--grid:rgba(0,0,0,.035);
 --s1:#0f9b70;--s2:#e0611f;--s3:#2f6fe0}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 -apple-system,"Segoe UI",Roboto,Inter,Arial,sans-serif}
a{color:inherit;text-decoration:none}
.wrap{max-width:1180px;margin:0 auto;padding:0 24px}
.bar{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.bar .wrap{display:flex;align-items:center;gap:20px;height:72px;max-width:1680px}
.logo{display:flex;align-items:center;gap:12px;font-weight:800;letter-spacing:.04em;text-transform:uppercase;font-size:15px;white-space:nowrap}
.logo i{width:38px;height:38px;border-radius:10px;display:grid;place-items:center;background:linear-gradient(140deg,#2bd39f,#128a68)}
.back{margin-left:auto;color:var(--muted);font-size:15px;white-space:nowrap}.back:hover{color:var(--text)}
.round{width:38px;height:38px;border-radius:50%;border:1px solid var(--line);background:transparent;color:var(--text);display:grid;place-items:center;cursor:pointer}
.hero{padding:56px 0 30px;background-image:linear-gradient(var(--grid) 1px,transparent 1px),linear-gradient(90deg,var(--grid) 1px,transparent 1px);background-size:44px 44px;border-bottom:1px solid var(--line)}
.badge{display:inline-flex;align-items:center;gap:8px;font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--acc);border:1px solid var(--accline);background:var(--accsoft);border-radius:999px;padding:5px 12px}
.badge::before{content:"";width:7px;height:7px;border-radius:50%;background:var(--acc)}
h1{font-size:clamp(30px,4vw,46px);line-height:1.15;margin:18px 0 8px}
.ctx{color:var(--muted);margin:0 0 18px}
.pills{display:flex;flex-wrap:wrap;gap:8px}
.pill{font-size:14px;border:1px solid var(--line);background:var(--card);border-radius:6px;padding:4px 10px}.pill.hl{color:var(--acc);border-color:var(--accline);background:var(--accsoft);font-weight:600}
.media{margin:28px 0 0;border:1px solid var(--line);border-radius:16px;overflow:hidden;background:#000}
.media video,.media img{display:block;width:100%;height:auto}
section{padding:44px 0 8px}
h2{font-size:15px;letter-spacing:.08em;text-transform:uppercase;color:var(--acc);margin:0 0 14px;display:flex;align-items:center;gap:10px}
h2::before{content:"";width:20px;height:3px;border-radius:2px;background:var(--acc)}
p{margin:0 0 12px}.lead{font-size:18px}
ul.dots{margin:0;padding:0;list-style:none}ul.dots li{position:relative;padding-left:18px;margin:6px 0}ul.dots li::before{content:"";position:absolute;left:2px;top:.7em;width:6px;height:6px;border-radius:50%;background:var(--acc)}
.flow{display:flex;align-items:stretch;gap:10px;flex-wrap:wrap;margin:8px 0 6px}
.step{flex:1 1 200px;border:1px solid var(--line);border-radius:14px;background:var(--card);padding:16px 18px;position:relative}
.step b{display:block;font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:var(--acc);margin-bottom:8px}
.step ul{margin:0;padding-left:18px;font-size:15px}.step li{margin:3px 0}
.arrow{align-self:center;color:var(--acc);font-size:22px;font-weight:700}
.charts{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.chart{border:1px solid var(--line);border-radius:14px;background:var(--card);padding:18px 18px 10px}
.chart.wide{grid-column:1/-1}
.chart h3{margin:0 0 2px;font-size:17px}.chart .sub{color:var(--muted);font-size:13px;margin:0 0 10px}
.viz{width:100%;height:auto;display:block;font-family:inherit}
.viz .gr{stroke:var(--line);stroke-dasharray:3 4}.viz .ax{stroke:var(--muted)}
.viz .tk{fill:var(--muted);font-size:12px}.viz .vl{fill:var(--text);font-size:13px;font-weight:600}.viz .hl{fill:var(--text);font-size:14px}
.viz .m.s1{fill:var(--s1)}.viz .m.s2{fill:var(--s2)}.viz .m.s3{fill:var(--s3)}.viz .m:hover{opacity:.8}
.viz .ln{fill:none;stroke-width:2.5;stroke-linejoin:round}.viz .ln.s1{stroke:var(--s1)}.viz .ln.s2{stroke:var(--s2)}.viz .ln.s3{stroke:var(--s3)}
.viz .ar{opacity:.14}.viz .ar.s1{fill:var(--s1)}.viz .ar.s2{fill:var(--s2)}.viz .ar.s3{fill:var(--s3)}
.viz .pt{fill:transparent;stroke:none}.viz .pt:hover{fill:var(--card);stroke:var(--s1);stroke-width:2.5}
.legend{display:flex;gap:16px;font-size:13px;color:var(--muted);margin:0 0 6px}.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:-1px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}
.kpi{border:1px solid var(--accline);border-radius:14px;background:linear-gradient(160deg,var(--accsoft),var(--card) 70%);padding:18px}
.kpi b{display:block;font-size:28px;line-height:1.15;color:var(--acc);margin-bottom:4px}.kpi span{font-size:14px;color:var(--muted)}
.shots{display:grid;grid-template-columns:1fr;gap:14px}.shot{border:1px solid var(--line);border-radius:12px;overflow:hidden}.shot img{display:block;width:100%}
.cap{font-size:13px;color:var(--muted);margin:6px 2px 0}
.tags{display:flex;flex-wrap:wrap;gap:8px}.tg{font-size:14px;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:4px 12px}
.cta{margin:46px 0 0;border:1px solid var(--accline);border-radius:18px;background:linear-gradient(135deg,var(--accsoft),transparent 70%),var(--card);padding:28px;display:flex;justify-content:space-between;align-items:center;gap:20px;flex-wrap:wrap}
.btn{display:inline-flex;align-items:center;gap:10px;font-weight:700;border-radius:10px;padding:12px 22px;background:linear-gradient(180deg,#22cc96,#14a77b);color:#fff;white-space:nowrap}
.note{color:var(--muted);font-size:13px;margin:26px 0 0}
.nav2{display:flex;justify-content:space-between;gap:12px;margin:30px 0 0;font-size:15px}.nav2 a{color:var(--acc)}
footer{padding:36px 0 46px;color:var(--muted);font-size:14px}
@media(max-width:800px){.step{flex:none}.charts{grid-template-columns:1fr}.arrow{transform:rotate(90deg);width:100%;text-align:center}.flow{flex-direction:column}.logo b{display:none}}
'''

THEME_JS = '<script>try{if(localStorage.getItem("theme")==="light")document.documentElement.dataset.theme="light"}catch(e){}</script>'
TOGGLE_JS = '''<script>(function(){var r=document.documentElement,b=document.getElementById("theme");b.onclick=function(){if(r.dataset.theme==="light"){delete r.dataset.theme}else{r.dataset.theme="light"}try{localStorage.setItem("theme",r.dataset.theme||"dark")}catch(e){}}})();</script>'''

def page(p, prev=None, nxt=None):
    flow = '<span class="arrow">→</span>'.join(
        f'<div class="step"><b>{E(t)}</b><ul>{"".join(f"<li>{E(i)}</li>" for i in items)}</ul></div>' for t, items in p['flow'])
    charts_html = ''.join(
        f'<div class="chart{" wide" if c.get("wide") else ""}"><h3>{E(c["title"])}</h3><p class="sub">{E(c["sub"])}</p>'
        + (f'<div class="legend">{"".join(f"<span><i style=background:var(--{k})></i>{E(n)}</span>" for n,k in c["legend"])}</div>' if c.get('legend') else '')
        + c['svg'] + '</div>' for c in p['charts'])
    media = ''
    if p.get('video'):
        media = f'<div class="media"><video src="{p["video"]}" poster="{p["poster"]}" autoplay muted loop playsinline controls></video></div><p class="cap">{E(p["video_cap"])}</p>'
    shots = ''
    if p.get('shots'):
        shots = '<section><h2>Как выглядит</h2><div class="shots">' + ''.join(
            f'<div><div class="shot"><img src="{s}" alt="{E(cap)}" loading="lazy"></div><p class="cap">{E(cap)}</p></div>' for s, cap in p['shots']) + '</div></section>'
    nav = '<div class="nav2">' + (f'<a href="../{prev[0]}/">← {E(prev[1])}</a>' if prev else '<span></span>') + (f'<a href="../{nxt[0]}/">{E(nxt[1])} →</a>' if nxt else '<span></span>') + '</div>'
    out = f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(p["title"])} - Андрей Щекин, аналитика</title>
<meta name="description" content="{E(p["desc"])}">
{THEME_JS}
<style>{CSS}</style>
</head>
<body>
<div class="bar"><div class="wrap">
  <a class="logo" href="../../"><i><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round"><path d="M5 20v-6M10 20v-10M15 20v-7M20 20V6"/><path d="M4 11l5-5 4 4 7-6"/></svg></i><b>Андрей Щекин · Аналитика</b></a>
  <a class="back" href="../../#projects">← Все проекты</a>
  <button class="round" id="theme" type="button" aria-label="Сменить тему"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>
</div></div>
<div class="hero"><div class="wrap">
  <span class="badge">{E(p["cat"])}</span>
  <h1>{E(p["title"])}</h1>
  <p class="ctx">{E(p["ctx"])}</p>
  <div class="pills">{"".join(f'<span class="pill{" hl" if h else ""}">{E(t)}</span>' for h,t in p["pills"])}</div>
  {media}
</div></div>
<div class="wrap">
  <section><h2>Задача</h2><p class="lead">{E(p["task"])}</p></section>
  <section><h2>Что сделано</h2><div class="flow">{flow}</div>
    <ul class="dots" style="margin-top:18px">{"".join(f"<li>{E(b)}</li>" for b in p["done"])}</ul></section>
  {shots}
  <section><h2>{E(p.get("charts_title","Графики"))}</h2><div class="charts">{charts_html}</div></section>
  <section><h2>Результат</h2><div class="kpis">{"".join(f'<div class="kpi"><b>{E(a)}</b><span>{E(b)}</span></div>' for a,b in p["result"])}</div></section>
  <section><h2>Стек</h2><div class="tags">{"".join(f'<span class="tg">{E(t)}</span>' for t in p["stack"])}</div></section>
  <div class="cta"><div><b style="font-size:20px">Нужна похожая задача?</b><p style="margin:6px 0 0;color:var(--muted)">Напишите в Telegram в двух-трёх предложениях, что нужно сделать.</p></div><a class="btn" href="https://t.me/Smart_analytics_AV" target="_blank" rel="noopener">Обсудить в Telegram ↗</a></div>
  <p class="note">{E(p.get("note","Графики на этой странице построены на демо-данных для иллюстрации. Цифры в блоке «Результат» - из реального проекта; названия компаний не раскрываю."))}</p>
  {nav}
</div>
<footer><div class="wrap">Андрей Щекин · аналитика и автоматизация для бизнеса и продавцов маркетплейсов</div></footer>
{TOGGLE_JS}
</body>
</html>
'''
    assert '\u2014' not in out and '\u2013' not in out, p['slug']
    return out

def build(projects):
    for i, p in enumerate(projects):
        prev = (projects[i-1]['slug'], projects[i-1]['title']) if i > 0 else None
        nxt = (projects[i+1]['slug'], projects[i+1]['title']) if i + 1 < len(projects) else None
        d = os.path.join(ROOT, 'freelance', 'projects', p['slug']); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w').write(page(p, prev, nxt))
        print('ok', p['slug'])

if __name__ == '__main__':
    from data import PROJECTS
    build(PROJECTS)
