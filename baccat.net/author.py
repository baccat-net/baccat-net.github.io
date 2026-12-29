from pathlib import Path
import re,json
from links import Links
root=Path('dist')
page=root/'author/bacca/index.html'
url='/author/bacca/'
link=f'<a href="{url}">認識巴卡</a>'
by=f'<a href="{url}">巴卡</a>'
intro,*sections=Path('bacca.md').read_text().strip().split('\n## ')
name,role,first,privacy=intro.strip().splitlines()[0],*intro.strip().split('\n',1)[1].strip().split('\n\n')
role=role.strip('*')
bio='具數學與統計相關學系背景，曾在澳門博彩產業從事約 8 年百家樂相關工作。主要整理遊戲規則、機率統計及博彩技術文件。巴卡為筆名，橘貓為原創作者形象。'
card=f'<p><strong>{role}</strong></p><p>{bio}</p>'
person={'@type':'Person','@id':url+'#author','name':'巴卡','alternateName':'Bacca','url':url}
def sync(path):
    s=path.read_text()
    s=re.sub(r'<a href="/?#about">關於巴卡</a>(?=</nav></div></header>|</nav></div><div><b>資料來源)',link,s)
    if path==root/'index.html':
        s=s.replace('作者　巴卡<span>','作者　'+by+'<span>')
        s=s.replace('巴卡是一隻喜歡記筆記的像素橘虎斑貓，也是本站原創虛擬編輯角色。','巴卡貓是一隻喜歡記筆記的像素橘虎斑貓，也是本站原創作者形象。')
        s=s.replace('巴卡為虛構角色，','橘貓為虛構角色，')
        s=s.replace('<div class="meta">作者　巴卡（本站虛擬編輯角色）',card+'<div class="meta">'+link)
    else:
        s=s.replace('巴卡（本站虛擬編輯角色）<span>','作者　'+by+'<span>')
        s=re.sub(r'<p class="">作者：巴卡（本站虛擬編輯角色）</p><p class="">.*?本文規則',card+'<p>本文規則',s)
        s=s.replace('<a href="/#about">認識巴卡</a>',link)
        s=s.replace('"@type": "WebPage", "name"', '"@type": "WebPage", "author": '+json.dumps(person,ensure_ascii=False)+', "name"')
    path.write_text(s)
sync(root/'index.html')
sync(root/'third-card/index.html')
shared=(root/'third-card/index.html').read_text()
def part(tag):return re.search(f'<{tag}.*?</{tag}>',shared,re.S)[0]
header=part('header').replace(' aria-current="page"','').replace(link,link.replace('<a ','<a aria-current="page" '))
title='認識巴卡｜百家樂實務與數學統計研究作者'
desc='認識巴卡貓百家樂筆記的作者巴卡。具數學與統計相關學系背景，曾在澳門博彩產業從事約8年百家樂相關工作，研究遊戲規則、機率統計及博彩技術與監管資料。'
schema={'@context':'https://schema.org','@type':'ProfilePage','name':title,'inLanguage':'zh-TW','url':url,'mainEntity':person,'breadcrumb':{'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'首頁','item':'/'},{'@type':'ListItem','position':2,'name':'認識巴卡','item':url}]}}
def pic(n,w,h,alt):
    mode='fetchpriority="high"' if n=='seated' else 'loading="lazy"'
    return f'<img class="{n}" width="{w}" height="{h}" src="/author/{n}.webp" alt="{alt}" {mode}>'
def paras(s):
    return ''.join('<p>'+v+'</p>' for v in s.strip().split('\n\n'))
def section(i):
    t,b=sections[i].strip().split('\n',1)
    return '<h2>'+t+'</h2>',b.strip()
why,explain=section(0)
explain=explain.replace('規則弄清楚，數字有根據。','<strong>規則弄清楚，數字有根據。</strong>')
study,topics=section(1)
method,items=section(2)
story,body=section(3)
body,notice=body.rsplit('\n\n',1)
html=f'''<!doctype html><html lang="zh-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><meta name="robots" content="noindex,nofollow">
<link rel="stylesheet" href="/style.css"><link rel="stylesheet" href="/author/profile.css">{part("noscript")}
<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script><script defer src="/menu.js"></script></head>
<body id="top" class="profile">{header}<main>
<div class="wrap"><nav class="crumb" aria-label="麵包屑"><a href="/">首頁</a> › <span aria-current="page">認識巴卡</span></nav>
<div class="portrait"><div><h1>{name[2:]}</h1><p class="role"><strong>{role}</strong></p><p>{first}</p><p>{privacy}</p></div>
<figure>{pic("seated",660,994,"巴卡的原創像素橘貓形象")}<figcaption>巴卡的原創作者形象</figcaption></figure></div></div>
<section class="wrap principle">{why}{paras(explain)}</section>
<section class="wrap research">{study}'''
diagrams=[('rules','規則版本與牌局流程'),('math','計算條件 → 理論計算／模擬 → 驗算'),('tech','RNG、RTP 與測試規範')]
for item,(graphic,caption) in zip(topics.split('### ')[1:],diagrams,strict=True):
    heading,copy=item.strip().split('\n',1)
    html+=f'<div class="topic"><h3>{heading}</h3><div>{paras(copy)}</div><figure><img src="/author/{graphic}.svg" alt="" width="800" height="600" loading="lazy"><figcaption>{caption}</figcaption></figure></div>'
html+=f'</section><section class="wrap checklist">{method}<div><ul>'
for item in items.splitlines():
    html+=re.sub(r'^- \*\*(.*?)\*\*(.*)$',r'<li><strong>\1</strong>\2</li>',item)
html+=f'''</ul>{pic("thinking",660,440,"")}</div></section>'''
a,b,c=body.split('\n\n')
html+=f'''<section class="wrap origin"><div class="story"><div>{story}<p>{a}</p><p class="quotation">{b}</p><p>{c}</p></div>{pic("curious",438,404,"前身伏低、好奇探看的巴卡貓")}</div></section>
<div class="wrap notice"><p>{notice}</p></div></main>'''+part('footer')+'</body></html>'
page.write_text(Links().apply(html))
