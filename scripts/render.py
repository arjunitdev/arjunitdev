#!/usr/bin/env python3
"""Render self-contained monochrome SVG widgets from public GitHub metadata."""
import os, json, urllib.request, html, re, datetime, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets'/'v3'
USER='arjunitdev'
TOKEN=os.environ.get('GH_TOKEN','')

def esc(s): return html.escape(str(s),quote=True)
def text(x,y,s,size=14,fill='#fff',extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{esc(s)}</text>'
def rect(x,y,w,h,fill='#000',stroke='none'):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}"/>'
def line(x,y,x2,y2,color='#444'):
    return f'<path d="M{x} {y}H{x2}V{y2}" stroke="{color}" fill="none"/>'
def svg(name,w,h,parts):
    (ASSETS/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="monospace"><title>{esc(name)}</title>{rect(0,0,w,h)}{rect(1,1,w-2,h-2,"none","#555")}' + ''.join(parts)+'</svg>\n')
def title(label,w): return [text(22,28,label,12,'#fff','letter-spacing="2"'),line(22,40,w-22,40)]
def card(i,r):
    name=r['name']; desc=r.get('description') or 'Public repository'; lang=r.get('primaryLanguage') or {}; lang=lang.get('name') or 'SOURCE'
    curated={'secondbrain':('SECOND BRAIN','140+ sources into a linked, source-attributed wiki.'),'war-room-multi-agent-rca-system':('SENTINEL','Specialist agents trace cascading failures.'),'checkuvity':('CHECKUVITY','Cryptographic file trust and multi-agent risk analysis.'),'object-detection-benchmarking':('VISION BENCHMARK','Few-shot object detection: Reptile vs. fine-tuning.')}
    name,desc=curated.get(name.lower(),(name,desc))
    p=title(f'0{i} // SELECTED SYSTEM',470)
    p += [text(22,77,name[:32],23),text(22,100,desc[:53],12,'#bbb')]
    if len(desc)>53: p += [text(22,117,desc[53:103]+('...' if len(desc)>103 else ''),12,'#bbb')]
    p += [line(22,137,448,137),text(22,157,lang.upper(),11,'#ddd'),text(448,157,'OPEN REPOSITORY >',11,'#fff','text-anchor="end"')]
    if 'stargazerCount' in r: p += [text(448,28,f"* {r['stargazerCount']}",12,'#bbb','text-anchor="end"')]
    svg(f'repo-{i}.svg',470,174,p)

def telemetry(repos=None,weeks=None,summary=None):
    p=title('02 // ENGINEERING TELEMETRY',960)
    if repos is None:
        p += [text(22,83,'AWAITING FIRST DATA SYNC',22),text(22,112,'Repository metrics and language distribution populate after GitHub Actions runs.',13,'#bbb')]
        svg('telemetry.svg',960,155,p); return
    total=summary['repositoryCount']; stars=sum(r['stargazerCount'] for r in repos); contrib=summary['contributionCalendar']['totalContributions']
    for i,(label,val) in enumerate([('PUBLIC REPOS',total),('STARS / SCANNED REPOS',stars),('CONTRIBUTIONS / 1Y',contrib)]):
        x=22+i*312; p.extend([text(x,65,label,11,'#bbb'),text(x,104,val,34),line(x,116,x+288,116)])
    counts={}
    for r in repos:
        for edge in r.get('languages',{}).get('edges',[]):
            n=edge['node']['name']; counts[n]=counts.get(n,0)+edge['size']
    ranked=sorted(counts.items(),key=lambda a:-a[1])[:5]; denom=sum(counts.values()) or 1
    p += [text(22,143,'LANGUAGE DISTRIBUTION / SCANNED REPOS',11,'#bbb'),text(504,143,'CONTRIBUTION SIGNAL / 52 WEEKS',11,'#bbb')]
    for i,(n,c) in enumerate(ranked):
        y=166+i*20; p += [text(22,y,n[:15],11),rect(155,y-10,265,8,'#292929'),rect(155,y-10,max(1,265*c/denom),8,'#fff'),text(474,y,f'{100*c/denom:.0f}%',10,'#bbb','text-anchor="end"')]
    if not ranked: p += [text(22,176,'NO LANGUAGE DATA',11,'#bbb')]
    sums=[sum(d['contributionCount'] for d in w['contributionDays']) for w in weeks]; peak=max(sums+[1]); step=430/max(1,len(sums)-1)
    coords=[(504+i*step,252-90*v/peak) for i,v in enumerate(sums)]
    for y in [162,192,222,252]: p += [line(504,y,934,y,'#333')]
    if coords: p += [f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in coords)}" stroke="#fff" stroke-width="1.8" fill="none"/>']
    p += [text(22,285,'PUBLIC DATA // SCANNED: '+str(len(repos))+' REPOS // '+datetime.date.today().isoformat(),10,'#aaa')]
    svg('telemetry.svg',960,304,p)

def matrix(weeks=None):
    p=title('03 // CONTRIBUTION MATRIX',960)
    if weeks is None: p += [text(22,84,'AWAITING FIRST DATA SYNC',15,'#bbb')]; svg('matrix.svg',960,111,p); return
    weeks=weeks[-53:]; size=13; step=16; start=61
    pal=['#161616','#505050','#898989','#bbb','#fff']; levels={'NONE':0,'FIRST_QUARTILE':1,'SECOND_QUARTILE':2,'THIRD_QUARTILE':3,'FOURTH_QUARTILE':4}
    for i,w in enumerate(weeks):
        for d in w['contributionDays']:
            x=start+i*step; y=56+d['weekday']*step; col=pal[levels.get(d['contributionLevel'],0)]; p.append(rect(x,y,size,size,col))
    for day,name in [(1,'MON'),(3,'WED'),(5,'FRI')]: p += [text(22,66+day*step,name,10,'#aaa')]
    p += [text(22,187,'LOW',10,'#aaa')]
    for i,c in enumerate(pal): p += [rect(60+i*17,177,12,12,c)]
    p += [text(153,187,'HIGH',10,'#aaa'),text(937,187,'365 DAYS // UTC',10,'#aaa','text-anchor="end"')]
    svg('matrix.svg',960,203,p)

def footer():
    svg('footer.svg',960,52,[text(22,32,'[ ARJUN.SYS ]',11,'#aaa'),text(480,32,'................................................',12,'#777','text-anchor="middle"'),text(938,32,'END OF TRANSMISSION',11,'#fff','text-anchor="end"')])

def impact():
    p=title('01 // FIELD TELEMETRY',960)
    metrics=[('1,500','DAILY STATE TRANSITIONS','UNSAID AI'),('60%','FASTER ROOT-CAUSE ID','CARNIVAL / RAG'),('98%','OCR FIELD ACCURACY','CARNIVAL / OCR'),('140+','KNOWLEDGE SOURCES','SECOND BRAIN')]
    for i,(v,l,sub) in enumerate(metrics):
        x=22+i*234
        p += [text(x,88,v,33),text(x,109,l,10,'#ddd'),text(x,126,sub,10,'#aaa'),line(x,139,x+213,139)]
    p += [text(22,161,'SOURCE: PORTFOLIO / REPORTED ENGINEERING OUTCOMES',10,'#aaa')]
    svg('impact.svg',960,180,p)


def sync():
    query='''query($login:String!){user(login:$login){repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,orderBy:{field:PUSHED_AT,direction:DESC},isFork:false){totalCount nodes{name description url stargazerCount isArchived primaryLanguage{name} languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}} contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionCount contributionLevel}}}}}}'''
    req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':query,'variables':{'login':USER}}).encode(),headers={'Authorization':'Bearer '+TOKEN,'Content-Type':'application/json','User-Agent':'arjun-sys-profile'})
    with urllib.request.urlopen(req,timeout=40) as f: data=json.load(f)
    if data.get('errors'): raise RuntimeError(data['errors'])
    u=data['data']['user']; repos=u['repositories']['nodes']; weeks=u['contributionsCollection']['contributionCalendar']['weeks']; summary={'repositoryCount':u['repositories']['totalCount'],'contributionCalendar':u['contributionsCollection']['contributionCalendar']}
    telemetry(repos,weeks,summary); matrix(weeks)

if __name__=='__main__':
    impact()
    if TOKEN: sync()
    else:
        telemetry(); matrix()
