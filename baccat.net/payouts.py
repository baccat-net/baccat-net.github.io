"""Generate the desktop and mobile article from one approved manuscript."""
import json,re
from html import escape
from pathlib import Path
from links import Links

dst=Path('dist/payouts')
shared=Path('dist/third-card/index.html').read_text()
def shell(tag):
    s=re.search(f'<{tag}.*?</{tag}>',shared,re.S)[0].replace(' aria-current="page"','')
    return s.replace('href="/payouts/"','href="/payouts/" aria-current="page"') if tag=='header' else s
intro,*chapters=Path('payouts.md').read_text().strip().split('\n## ')
h1,opening=intro[2:].split('\n',1)
keys='payout-meaning main-payouts commission dragon-bonus pairs six ez-baccarat side-bets risk faq sources'.split()
title='百家樂賠率：有傭、免傭、龍寶與對子規則｜巴卡貓'
description='百家樂賠率怎麼看？比較莊、閒、和、有傭免傭桌規，以及龍寶、對子、幸運六、龍七的成立條件與賠付，用牌例說明結算差異及風險。'
url='/payouts/'
schema={'@context':'https://schema.org','@type':'WebPage','name':title,'url':url,'inLanguage':'zh-TW','description':description,
 'mainEntity':{'@type':'Article','headline':h1,'inLanguage':'zh-TW','url':url,
 'author':{'@type':'Person','@id':'/author/bacca/#author','name':'巴卡','url':'/author/bacca/'},
 'publisher':{'@type':'Organization','name':'巴卡貓百家樂筆記','url':'/'}},
 'breadcrumb':{'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'首頁','item':'/'},{'@type':'ListItem','position':2,'name':h1,'item':url}]}}
def inline(t):
    return re.sub(r'\[([^]]+)\]\(([^)]+)\)',r'<a href="\2">\1</a>',escape(t)).replace('EZ 莊三張 7 點牌例','<a href="#seven-example">EZ 莊三張 7 點牌例</a>')
def cat(name,w,h,alt=''):
    load='fetchpriority="high"' if name=='walk' else 'loading="lazy"'
    return f'<img class="{name}" src="/probability/{name}.webp" width="{w}" height="{h}" alt="{alt}" {load}>'
suits=dict(zip('♥♦♣♠',['紅心','方塊','梅花','黑桃']))
def cards(t):
    return re.findall(r'(?:10|[2-9AJQK])[♥♦♣♠]',t)
def face(c):
    color='ruby' if c[-1] in '♥♦' else 'ink'
    return f'<span class="face-p {color}" role="img" aria-label="{suits[c[-1]]}{c[:-1]}"><b>{c[:-1]}</b><span>{c[-1]}</span></span>'
def deck(cs):
    return '<span class="deck-p">'+''.join(map(face,cs))+'</span>'
def total(cs):
    return sum(' A23456789'.find(c[:-1]) if c[:-1] in 'A23456789' else 0 for c in cs)%10
def hand(cs):
    add=face(cs[2]) if len(cs)==3 else '停牌'
    label='補牌' if len(cs)==3 else '第三張'
    return f'<div class="hand-p"><span><small>首兩張</small>{deck(cs[:2])}</span><span><small>{label}</small>{add}</span><b>{total(cs)} 點</b></div>'
caps=['100 單位的淨損益與返還總額','標準有傭桌規的三種結算結果','三種桌規的莊勝賠付','莊家以 6 點勝出','莊家三張牌 7 點勝出','龍寶第 1 賠表','龍寶的四種結算情境','八副牌第一局龍寶數據','普通對子與完美對子','對子賠率與機率','兩張牌與三張牌的莊家 6 點勝','不同文件的幸運六及超級六賠率','龍七與熊貓八']
def cell(i,j,v):
    cs=cards(v)
    if cs:
        if i in (6,10):return hand(cs)
        return deck(cs)+('<small>補牌</small>' if j==2 else '')
    return escape(v)
def table(i,t):
    hdr,_,*rows=[[x.strip() for x in l.strip('|').split('|')] for l in t.splitlines()]
    kind='showcases' if i in (6,10) else 'deal-p' if i in (3,4) else 'byrow' if i in (1,2,7,8,9,11,12) else 'regular'
    out=f'<div class="sheet-p type{i}"><table role="table" class="{kind}"><caption>{caps[i]}</caption><thead role="rowgroup"><tr role="row">'
    out+=''.join(f'<th scope="col" role="columnheader">{h}</th>' for h in hdr)+'</tr></thead><tbody role="rowgroup">'
    for n,row in enumerate(rows):
        out+='<tr role="row"><th role="rowheader" scope="row">'+cell(i,0,row[0])+'</th>'
        for j,(h,v) in enumerate(zip(hdr[1:],row[1:],strict=True),1):
            out+=f'<td role="cell"><span class="lab-p" aria-hidden="true">{h}</span><div>{cell(i,j,v)}</div></td>'
        out+='</tr>'
    out+='</tbody></table></div>'
    if i==0:
        rate,profit,refund=rows[0]
        out='<div class="duo-p">'+out+f'''<figure class="sum-p"><figcaption>圖解：淨利與返還總額</figcaption>
        <p>原本金 100，符合 {rate} 獲利條件</p><div><span>返還原本金 <b>100</b></span><span>淨利 <b>{profit[1:]}</b></span></div><strong>返還總額 = {refund}</strong></figure></div>'''
    if i==2:
        global comparison
        comparison=''.join(f'<div><dt>{k}</dt><dd>{r[2]}</dd></div>' for k,r in zip(['有傭','6 點半賠免傭','EZ'],rows))
    if i==3:out='<div class="duo-p">'+out+'<div class="settle-p"><strong>莊勝 · 莊注淨利賠率</strong><dl>'+comparison+'</dl></div></div>'
    if i==5:out='<div class="duo-p">'+out+'''<figure class="tree-p"><figcaption>圖解：龍寶結算的判定順序</figcaption>
    <b>牌局結束</b><div><strong>自然牌局</strong><ul><li>該手自然勝 → 1：1</li><li>自然和 → 退回</li><li>該手輸 → 輸</li></ul></div>
    <div><strong>非自然牌局</strong><ul><li>該手勝且點差至少 4 → 依表結算</li><li>其他（含非自然和）→ 輸</li></ul></div></figure></div>'''
    return out
def diagram(t):
    if '熊貓八成立' in t:
        cs=cards(t)
        return '<figure class="panda-p"><div><b>閒家</b>'+hand(cs[:3])+'</div><div><b>莊家</b>'+hand(cs[3:])+'</div><figcaption>閒家以三張牌 8 點勝 → 熊貓八成立</figcaption></figure>'
    if '任意對子條件成立' in t:
        cs=cards(t)
        return '<figure class="partial-p"><div>莊家 '+deck(cs[:2])+' 莊對子成立</div><div>閒家 '+deck(cs[2:])+' 閒對子不成立</div><figcaption>任一手有普通對子 → 任意對子條件成立<br>沒有同牌面同花色的兩張牌 → 完美對子條件不成立</figcaption></figure>'
    # The first three plain-text sketches are integrated into their tables.
    assert any(m in t for m in ('返還總額','6 點半賠免傭','自然牌局'))
    return ''
def para(t):
    if t.startswith('### '):
        anchor=' id="seven-example" tabindex="-1"' if t.startswith('### 牌例二') else ''
        return f'<h3{anchor}>'+t[4:]+'</h3>'
    if t.startswith('- '):return '<ul>'+''.join('<li>'+inline(l[2:])+'</li>' for l in t.splitlines())+'</ul>'
    if t.startswith('**圖解'):return ''
    if t.startswith('**牌面'):return '<p><strong>'+t.strip('*')+'</strong></p>'
    if t.startswith('**巴卡'):
        return '<aside>'+cat('chin',437,374)+'<p><strong>巴卡的筆記：</strong>'+t.split('**')[-1]+'</p></aside>'
    if t.startswith('作者：'):
        author,date,email=t.splitlines()
        return '<div class="bio-p">'+cat('stand',308,467,'巴卡的原創像素橘貓形象')+'<div><p>'+inline(author)+'</p><p>巴卡是作者的筆名，橘貓是作者使用的虛擬形象。</p><p>'+date+'</p><p>'+email.replace('baccat.net@gmail.com','<a href="mailto:baccat.net@gmail.com">baccat.net@gmail.com</a>')+'</p></div></div>'
    cls='ref' if t.startswith(('來源：','資料來源：','數學資料交叉比對')) else ''
    extra='<p class="event-sum">3.7247% ＋ 1.6617% ＝ 5.3864%</p>' if t.startswith('以八副完整牌第一局驗算') else ''
    return f'<p class="{cls}">'+inline(t)+'</p>'+extra
toc='<details class="toc"><summary>閱讀目錄</summary><nav aria-label="閱讀目錄">'+''.join(f'<a href="#{k}">{c.splitlines()[0]}</a>' for k,c in zip(keys,chapters,strict=True))+'</nav></details>'
lead=''.join(para(t) for t in opening.strip().split('\n\n'))
html=f'''<!doctype html><html lang="zh-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><meta name="description" content="{description}"><meta name="robots" content="noindex,nofollow">
<link rel="stylesheet" href="/style.css"><link rel="stylesheet" href="/payouts/page.css"><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script><script defer src="/menu.js"></script>{shell("noscript")}</head>
<body id="top" class="payouts-page">{shell('header')}<main><article class="wrap">
<nav class="crumb" aria-label="麵包屑"><a href="/">首頁</a> › <span aria-current="page">{h1}</span></nav>
<div class="lead-p"><div><h1>{h1}</h1>{lead}</div>{cat('walk',479,378)}</div>{toc}'''
idx=0
for key,chapter in zip(keys,chapters,strict=True):
    heading,body=chapter.split('\n',1)
    html+=f'\n<section id="{key}" tabindex="-1"><h2>{heading}</h2>'
    if key=='faq':
        for part in body.strip().split('### ')[1:]:
            q,a=part.strip().split('\n\n')
            html+='<details><summary><h3>'+q+'</h3></summary>'+para(a)+'</details>'
    else:
        for chunk in re.split(r'(```text.*?```)',body,flags=re.S):
            if chunk.startswith('```'):html+=diagram(chunk);continue
            for t in re.split(r'\n\s*\n',chunk.strip()):
                if t.startswith('|'):html+=table(idx,t);idx+=1
                elif t:html+=para(t)
    html+='</section>'
assert idx==len(caps)
html+='</article></main>'+shell('footer')+'</body></html>'
(dst/'index.html').write_text(Links().apply(html))
