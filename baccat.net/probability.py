"""Render the supplied article and derive charts from its table cells."""
import json,re
from pathlib import Path
from html import escape
from links import Links
dst=Path('dist/probability')
shared=Path('dist/third-card/index.html').read_text()
def part(tag):
    markup=re.search(f'<{tag}.*?</{tag}>',shared,re.S)[0].replace(' aria-current="page"','')
    if tag=='header':
        markup=markup.replace('href="/probability/"','href="/probability/" aria-current="page"')
    return markup
intro,*chapters=Path('probability.md').read_text().strip().split('\n## ')
h1,opening=intro[2:].split('\n',1)
keys='outcomes calculation win-rate expected-value simulation streaks sample-size risk faq sources'.split()
titles=[c.splitlines()[0] for c in chapters]
title='百家樂機率、勝率與期望值怎麼算？｜巴卡貓'
description='百家樂莊、閒、和的機率是多少？以八副牌精確枚舉與106萬局電腦模擬，說明莊閒勝率、和局、期望值、賭場優勢及長期損失風險。'
url='/probability/'
schema={'@context':'https://schema.org','@type':'WebPage','name':title,'url':url,'inLanguage':'zh-TW','description':description,
 'mainEntity':{'@type':'Article','headline':h1,'inLanguage':'zh-TW','url':url,'publisher':{'@type':'Organization','name':'巴卡貓百家樂筆記','url':'/'}},
 'breadcrumb':{'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'首頁','item':'/'},{'@type':'ListItem','position':2,'name':h1,'item':url}]}}
def inline(t):
    return re.sub(r'\[([^]]+)\]\(([^)]+)\)',r'<a href="\2">\1</a>',escape(t))
def cat(name,w,h,alt=''):
    load='fetchpriority="high"' if name=='walk' else 'loading="lazy"'
    return f'<img class="{name}" src="/probability/{name}.webp" width="{w}" height="{h}" alt="{alt}" {load}>'
def cells(t):
    return [[c.strip() for c in l.strip('|').split('|')] for l in t.splitlines()]
data=[cells(t)[2:] for t in re.split(r'\n\s*\n', '\n\n'.join(chapters)) if t.startswith('|')]
assert len(data)==11
caps=['完整八副牌單局結果','八副牌的牌面與點數','六張有序排列權重','單局用牌數分布','不同分母下的勝率','期望值與理論損失率','完整牌組與連續牌靴結果對照','模擬參數與牌靴長度','模擬與理論用牌數對照','固定獨立模型的十連龍機率','固定機率下的樣本波動']
def table(i,t):
    hdr=cells(t)[0]
    style='group' if len(hdr)>2 else 'simple'
    s=f'<div class="tab"><table class="{style}" role="table"><caption>{caps[i]}</caption><thead role="rowgroup"><tr role="row">'
    s+=''.join(f'<th scope="col" role="columnheader">{h}</th>' for h in hdr)+'</tr></thead><tbody role="rowgroup">'
    for name,*row in data[i]:
        s+=f'<tr role="row"><th scope="row" role="rowheader">{name}</th>'
        for label,v in zip(hdr[1:],row,strict=True):
            s+=f'<td role="cell"><span aria-hidden="true">{label}</span><span>{v}</span></td>'
        s+='</tr>'
    return s+'</tbody></table></div>'
def figure(content,caption,cls=''):
    return f'<figure class="plot {cls}">{content}<figcaption>{caption}</figcaption></figure>'
def num(s):return float(s.strip('%'))
def stack(values,label,hero=False):
    legend=bars=''
    for i,(k,v) in enumerate(zip(['莊勝','閒勝','和局'],values)):
        bars+=f'<i class="c{i}" style="width:{v}"></i>'
        legend+=f'<div><i class="c{i}"></i>{k} <strong>{v}</strong></div>'
    icon=cat('walk',479,378) if hero else ''
    return f'<div class="stack"><div class="plothead"><b>{label}</b>{icon}</div><div aria-hidden="true" class="rail">{bars}</div><div class="key">{legend}</div></div>'
def axis(labels):return '<div class="scale">'+''.join(f'<span>{l}</span>' for l in labels)+'</div>'
def bars(index,top,title,caption):
    content=f'<b>{title}</b>'
    for row in data[index]:
        v=row[-1]
        content+=f'<div class="measure"><span>{row[0]}</span><div class="track"><i style="width:{100*num(v)/top}%"></i></div><b>{v}</b></div>'
    return figure(content+axis(['0%',str(top//2)+'%',str(top)+'%']),caption,'loss-bars')
def values():
    zero=int(data[1][2][-1][2:-1])
    n=int(data[1][0][-1])
    s='<div class="ranks">'
    for i,k in enumerate(['10／J／Q／K','A',*range(2,10)]):
        s+=f'<div><b>{k}</b><span>{i}點</span><small>{n if i else zero}張</small></div>'
    return figure(s+'</div>','八副牌共416張。10、J、Q、K 各32張，合計128張，均計為0點。','atlas-p')
def differences():
    s='<b>模擬比例減完整牌組單局理論機率（百分點）</b>'
    for k,*_,v in data[6][:3]:
        s+=f'<div class="measure"><span>{k}</span><div class="track"><i style="left:{50+num(v)/.08*100}%"></i></div><b>{v}</b></div>'
    return figure(s+axis(['−0.04','−0.02','0','+0.02','+0.04']),'13,000靴、1,056,824局電腦模擬；完整牌組首局理論與連續牌靴平均的範圍不完全相同。','delta')
def bands():
    ref=data[4][0][2]
    s=f'<b>約95%理論莊勝比例波動區間</b><div class="reference">虛線為莊勝條件機率 {ref}</div><div style="--ref:{(num(ref)-35)/30*100}%">'
    for k,v in data[10]:
        a,b=map(num,v.split('～'))
        s+=f'<div class="measure"><span>{k} 局</span><div class="track"><i style="left:{(a-35)/30*100}%;width:{(b-a)/30*100}%"></i></div><b>{v}</b></div>'
    return figure(s+'</div>'+axis(['35%','40%','45%','50%','55%','60%','65%']),'排除和局、固定機率及獨立模型的常態近似；非實際賭場資料的信賴區間','bands')
def pair(a,b):return f'<div class="pair-p">{a}{b}</div>'
def embed(i,t):
    tab=table(i,t)
    if i==1:return values()+tab
    if i==3:return pair(tab,bars(3,40,'單局用牌數','完整牌組單局理論比例；各值四捨五入，合計可能差0.0001百分點'))
    if i==4:
        return figure(stack([r[1] for r in data[4]],'包含和局')+stack([r[2] for r in data[4][:2]],'排除和局'),'上方以全部牌局為分母，下方只計莊勝或閒勝的牌局，呈現排除和局後的條件機率。','compare-p')+tab
    if i==5:return pair(bars(5,16,'理論平均損失率','固定八副牌、莊佣金5%、和局淨賠8倍，分母包含和局。'),tab)
    if i==6:
        return f'<div class="total"><strong>{data[6][-1][2]} 局</strong><span>{data[7][1][1]}完整牌靴</span></div>'+differences()+tab
    if i==7:
        return '<ol class="flow">'+''.join(f'<li>{l}</li>' for l in ['416張','洗牌與燒牌','不放回發牌','記錄並核對'])+'</ol><p class="cut">尾端14張為本次研究設定；抵達界線完成當局後再發最後一局，若在局間抵達，下一局即最後一局。</p>'+tab
    if i==10:return bands()+tab
    return tab
def para(t):
    if t.startswith('### '):return '<h3>'+t[4:]+'</h3>'
    if t.startswith('- '):return '<ul>'+''.join('<li>'+inline(l[2:])+'</li>' for l in t.splitlines())+'</ul>'
    if t.startswith('巴卡的筆記'):
        return '<aside>'+cat('chin',437,374)+'<p><strong>巴卡的筆記：</strong>'+t[6:]+'</p></aside>'
    if t.startswith('作者資訊'):
        return '<div class="bio-p">'+cat('stand',308,467,'巴卡的原創像素橘貓形象')+'<p>'+inline(t)+'</p></div>'
    cls='formula' if t.startswith(('416 ×','莊勝條件機率 =')) else 'ref' if t.startswith(('參考：','規則依據：','資料來源：')) else ''
    return f'<p class="{cls}">'+inline(t).replace('  \n','<br>')+'</p>'
def paragraphs(t):return ''.join(para(p) for p in re.split(r'\n\s*\n',t.strip()))
toc='<details class="toc"><summary>閱讀目錄</summary><nav aria-label="閱讀目錄">'+''.join(f'<a href="#{k}">{v}</a>' for k,v in zip(keys,titles,strict=True))+'</nav></details>'
hero=figure(stack([r[1] for r in data[0]],'莊、閒、和的理論機率',True),'完整八副牌開始的一局，三種結果合計100%。','overview')
html=f'''<!doctype html><html lang="zh-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><meta name="description" content="{description}"><meta name="robots" content="noindex,nofollow">
<link rel="stylesheet" href="/style.css"><link rel="stylesheet" href="/probability/page.css"><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script><script defer src="/menu.js"></script>{part("noscript")}</head>
<body id="top" class="probability-page">{part('header')}<main><article class="wrap">
<nav class="crumb" aria-label="麵包屑"><a href="/">首頁</a> › <span aria-current="page">{h1}</span></nav>
<div class="intro-p"><div><h1>{h1}</h1>{paragraphs(opening)}</div>{hero}</div>{toc}'''
idx=0
for key,chapter in zip(keys,chapters,strict=True):
    heading,body=chapter.split('\n',1)
    html+=f'\n<section id="{key}" tabindex="-1"><h2>{heading}</h2>'
    blocks=re.split(r'\n\s*\n',body.strip())
    if key=='faq':
        for q,a in zip(blocks[::2],blocks[1::2],strict=True):
            html+='<details><summary>'+para(q)+'</summary>'+para(a)+'</details>'
    else:
        for j,t in enumerate(blocks):
            if key=='streaks' and j==0:html+='<div class="pair-p"><div>'
            if t.startswith('|'):
                if key=='streaks':html+='</div>'
                html+=embed(idx,t)
                idx+=1
                if key=='streaks':html+='</div>'
            else:html+=para(t)
    html+='</section>'
assert idx==11
html+='</article></main>'+part('footer')+'</body></html>'
(dst/'index.html').write_text(Links().apply(html))
