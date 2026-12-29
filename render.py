"""Build the static feature from the approved manuscript and homepage shell."""
import json,re
from pathlib import Path
from links import Links
root=Path('dist')
home=root/'index.html'
source=home.read_text()
icons=[
 ('Facebook','https://www.facebook.com/baccat.net','<path fill="currentColor" d="M14 22v-9h3l.5-3.5H14v-2C14 6 14.5 5 16 5h2V2.2C17 2 16 2 15 2c-3 0-5 2-5 5v2.5H7V13h3v9Z"/>'),
 ('YouTube','https://www.youtube.com/@%E5%B7%B4%E5%8D%A1%E8%B2%93%E7%99%BE%E5%AE%B6%E6%A8%82%E7%AD%86%E8%A8%98','<rect x="1.5" y="5" width="21" height="14" rx="4"/><path fill="currentColor" d="m10 9 5 3-5 3z"/>'),
 ('電子郵件','mailto:baccat.net@gmail.com','<rect x="2" y="4.5" width="20" height="15" rx="2"/><path d="m3 6 9 7 9-7"/>')]
social='<div class="social">'+''.join(f'<a aria-label="{name}" href="{url}"><svg width="23" height="23" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-linejoin="round" stroke-width="1.8">{shape}</svg></a>' for name,url,shape in icons)+'</div>'
source=re.sub('<div class="social">.*?</div>','',source)
source=source.replace('常見迷思與風險。</p>','常見迷思與風險。</p>'+social)
source=source.replace('<a href="#draw">補牌規則</a>','<a href="/third-card/">補牌規則</a>',1)
if '查看莊閒補牌規則與完整牌例' not in source:
    end='</section><section class="wrap block" id="payouts"'
    source=source.replace(end,'<p><a href="/third-card/">查看莊閒補牌規則與完整牌例</a></p>'+end)
if '<noscript>' not in source:
    source=source.replace('</head>','<noscript><style>@media(max-width:1024px){header{position:static}header .wrap{display:block;padding-block:12px}header #menu{display:flex;flex-wrap:wrap;gap:0 16px}}</style></noscript></head>')
home.write_text(Links().apply(source))
def shell(tag):
    s=re.search(f'<{tag}.*?</{tag}>',source,re.S)[0]
    return s.replace('href="#top"','href="/"').replace('href="#','href="/#').replace('src="','src="/').replace('href="/third-card/"','href="/third-card/" aria-current="page"').replace('本頁導覽','首頁導覽')
md=Path('third-card.md').read_text().strip()
intro,*parts=re.split(r'(?m)^## ',md)
ids='dealing-basics why-draw draw-flow natural player-rule banker-rule draw-formula worked-examples settlement tricky-cases practice prediction-limits faq sources'.split()
toc=dict(zip(ids,[p.splitlines()[0] for p in parts],strict=True))
title='百家樂補牌規則｜發牌順序、莊閒補牌表與牌例｜巴卡貓'
desc='百家樂什麼時候要補第三張牌？依一局發牌順序說明莊閒點數、8／9 點天牌、補牌與停牌條件，提供閒家及莊家補牌規則表、四至六張牌的完整牌例與練習。'
schema={"@context":"https://schema.org","@type":"WebPage","name":title,"description":desc,"inLanguage":"zh-TW","breadcrumb":{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"首頁","item":"/"},{"@type":"ListItem","position":2,"name":"補牌規則","item":"/third-card/"}]}}
h,lead,more=intro.strip().split('\n\n')
def card(v):
    return f'<span class="card pip"><span>{v}</span></span>'
def faces(t):
    return re.sub('【([2-9A])】|【([QKJ])】',lambda m:'<span class="bracket">【</span>'+card(m[1] or m[2])+'<span class="bracket">】</span>',t)
html=f'''<!doctype html><html lang="zh-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>{title}</title><meta name="description" content="{desc}"><link rel="stylesheet" href="/style.css"><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script><script defer src="/menu.js"></script>{re.search('<noscript>.*?</noscript>',source)[0]}</head>
<body id="top" class="feature">{shell('header')}<main><article>
<div class="hero"><div class="wrap"><div>
<nav class="crumb" aria-label="麵包屑"><a href="/">首頁</a> / <span aria-current="page">補牌規則</span></nav>
<h1>{h[2:]}</h1><p>{lead}</p><p>{more}</p>
<nav class="quick" aria-label="快速查詢"><a href="#draw-flow">補牌流程</a><a href="#banker-rule">莊閒補牌表</a><a href="#worked-examples">完整牌例</a></nav>
<div class="meta">巴卡（本站虛擬編輯角色）<span>資料核對：<time>2026-12-16</time></span></div></div>
<figure class="demo"><img src="/sit.webp" width="296" height="455" fetchpriority="high" alt="坐著的橘虎斑巴卡">
<div class="pair"><div class="c1">閒家 · 5 點<div>{card(2)}{card(3)}</div>補牌</div><div class="c0">莊家 · 7 點<div>{card(3)}{card(4)}</div>停牌</div></div>
<figcaption>雙方沒有天牌，閒家先補一張。</figcaption></figure></div></div>
<details class="wrap toc"><summary>本頁目錄</summary><nav aria-label="文章目錄">'''+''.join(f'<a href="#{i}">{t}</a>' for i,t in toc.items())+'</nav></details>'
def table(b,caption):
    rows=[list(map(str.strip,l.strip('|').split('|'))) for l in b.splitlines() if not l.startswith('|---')]
    kind={'發牌次序':'order','階段':'stage','情境':'zero','本局結果':'settle','閒家第三張':'contrast','閒家前兩張':'naturals'}.get(rows[0][0],'')
    if len(rows)==7:kind='matrix'
    if '第三張：【3】' in b:kind='lookup'
    if kind=='zero':rows=list(zip(*rows))
    out=f'<table class="{kind}"><caption>{caption}</caption><thead>'
    for i,row in enumerate(rows):
        if i==1:out+='</thead><tbody>'
        out+='<tr>'
        for j,v in enumerate(row):
            tag='th' if i==0 or j==0 else 'td'
            scope=(' scope="col"' if i==0 else ' scope="row"') if tag=='th' else ''
            t=faces(v)
            if (kind=='order' and i==2 and j) or (kind=='contrast' and i and not j):t=card(v)
            if kind=='naturals' and i and j<2:
                t=re.sub(r'([A\d])、(\d)',lambda m:card(m[1])+'、'+card(m[2]),v)
            if kind=='matrix' and not i:
                t=f'<span class="long">{v}</span><span class="short">{["莊原始點數","閒第三張／莊補牌","閒第三張／莊停牌"][j]}</span>'
            if kind=='lookup' and (i,j) in [(2,0),(3,1)]:t='<strong>'+t+'</strong>'
            out+=f'<{tag}{scope}>{t}</{tag}>'
        out+='</tr>'
    return out+'</tbody></table>'
def block(b,heading):
    if b.startswith('|'):
        return ('<b class="condition">前提：雙方沒有天牌</b>' if key=='player-rule' else '')+table(b,heading)
    if b.startswith('- '):
        lines=[l.strip()[2:] for l in b.splitlines()]
        if key=='draw-flow':
            a,b,c,d,e,f=lines
            return f'<div class="flow"><div>{a} 各自計點。</div><div class="branch"><div><b>有天牌</b>{b}</div><div><b>無天牌</b>{c}<div class="fork"><div>{d}</div><div>{e}</div></div></div></div><div>{f}</div></div>'
        return '<ul>'+''.join('<li>'+l+'</li>' for l in lines)+'</ul>'
    if b.startswith('答案：'):return '<details><summary>查看答案</summary><p>'+b+'</p></details>'
    if b.startswith('圖解｜'):return '<p class="legend">'+b+'</p>'
    if b.startswith('巴卡的筆記') and key=='banker-rule':return '<div class="note"><img src="/think.webp" alt="托腮的巴卡" loading="lazy" width="280" height="239"><p>'+b+'</p></div>'
    b=b.replace('本站首頁','<a href="/#basics">本站首頁</a>').replace('本站的百家樂機率與期望值','本站的<a href="/probability/">百家樂機率與期望值</a>').replace('認識巴卡｜編輯原則與更正｜聯絡我們','<a href="/#about">認識巴卡</a>｜編輯原則與更正｜<a href="mailto:baccat.net@gmail.com">聯絡我們</a>')
    cls='src' if b.startswith(('規則依據','表格依據')) else 'memo' if b.startswith('巴卡的筆記') else ''
    return f'<p class="{cls}">{b}</p>'
def content(t,heading):
    return ''.join(block(b,heading) for b in re.split(r'\n{2,}',t.strip()) if b)
for key,part in zip(ids,parts):
    name,body=part.split('\n',1)
    if key=='sources':body,author=body.split('作者：')
    start,*sub=re.split(r'(?m)^### ',body)
    html+=f'\n<section class="wrap block" id="{key}"><h2>{name}</h2>'+content(start,name)
    if key=='settlement':
        html+='<p>各項賠付與例外條件，請參閱<a href="/payouts/">百家樂賠率與桌規差異</a>。</p>'
    if key=='why-draw':
        html+='<figure class="counts">'+''.join(f'<div><b>{n} 張</b><div aria-hidden="true">'+'<i></i>'*n+'</div>'+t+'</div>' for n,t in enumerate(['雙方停牌','一方補牌','雙方補牌'],4))+'<figcaption>一局使用的牌數</figcaption></figure>'
    for j,item in enumerate(sub):
        heading,t=item.split('\n',1)
        anchor={'worked-examples':'example-'+chr(97+j),'banker-rule':'banker-player-'+('stands' if not j else 'draws')}.get(key,key+'-'+str(j+1))
        title3=f'<h3>{heading}</h3>'
        if key=='faq':
            html+=f'<details id="{anchor}"><summary>{title3}</summary>'+content(t,heading)+'</details>'
        else:
            html+=f'<div class="unit" id="{anchor}">{title3}'+content(t,heading)+'</div>'
    html+='</section>'
html+='<div class="byline"><div class="wrap"><img src="/sleep.webp" alt="蜷睡的巴卡" width="391" height="322" loading="lazy"><div>'+content('作者：'+author,'')+'<div class="meta">資料核對日期：<time>2026-12-16</time></div></div></div></div></article></main>'+shell('footer')+'</body></html>'
(root/'third-card/index.html').write_text(Links().apply(html))
