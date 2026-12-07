import sys, subprocess, json
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from brand import *
from cinelib import F, spaced
FR='/tmp/claude-0/s/967157151719/scratchpad/yt/fr/'; OUT='/home/user/newgate/work/thumbs/'
SKR='noto-serif-kr-v32-korean_latin-600.ttf'; NS='noto-sans-kr-v40-korean_latin-500.ttf'
US,KRr,UN='NEW YORK','KOREA','ENSEMBLE MENUHA'
V=[('NxqfeM42ZC4',1,['2026 열린음악회'],'Open Concert 2026 · Full Concert',UN),
('XRIlKeS2PFw',2,['올바니 사랑의교회','초청 음악회'],'Albany, New York · June 21, 2026',US),
('8Iw2q0fDM4k',2,['Pa Pa Papageno'],'Mozart · Die Zauberflöte',UN),
('F2bqfKnLfqY',2,['뉴저지 찬양장로교회','음악회'],'New Jersey · May 15, 2025',US),
('wCcg3OtFOl0',2,['메누하 힐링음악회'],'A Healing Concert',UN),
('oQwT13I3VGo',3,['내 영혼이','그윽히 깊은 데서'],'Cello · Eunae Jin',US),
('5qZ70qw25LM',2,['메시아'],'Handel · Messiah',US),
('BZzPbxsKLno',3,['나의 갈 길 다 가도록','지금까지 지내온 것'],'Ensemble Menuha',US),
('tjHuZsbmcJo',2,["This is My","Father's World"],'Piano',KRr),
('1XPkP9B2Etw',2,['하나님의 그늘 아래','그 크신 하나님의 사랑'],'Cello · Eunae Jin',US),
('sLdg1lKEG1Y',1,['나의 하나님'],'Violin Joseph Jin · Piano Grace Shim',US),
('7UNyR1_N7MQ',2,['내 고향'],'Flute · Wonseok Choi',KRr),
('uT0MechiPbo',2,['너 근심 걱정 말아라'],'Violin · Jungeun Lee',KRr),
('jTmlsZ1ny3g',2,['메누하를','소개합니다'],'Ensemble Menuha in NYC',US),
('Z5F5AatCUyQ',2,['하나님의 은혜','그 크신 하나님의 사랑'],'Piano · Sungchan Lee',KRr),
('G0cikbXsH-0',2,['세상을 사는 지혜'],'Flute · Sungchan Kim',KRr),
('5jgAd6gHXlk',1,['하나님의 은혜'],'The Grace of God',US),
('sj-vCHuoyx0',2,['요게벳의 노래'],'Violin Joseph Jin · Piano Jihye Yang',US),
('J3Ne15LnN_k',2,['시편 23편'],'Cello Eunae Jin · Piano Jihye Yang',US),
('MiTH1QrsrBg',2,['천 번을 불러도'],'Tenor · Jonghyun Park',US),
('Nxh5PigSqcg',2,['Duettino','Américain'],'F. Doppler · Op. 87',US),
('d0DTols6KiU',2,['첫사랑'],'Baritone · Sunho Yoo',UN),
('b6MJzUXoVUo',2,['Amor Dei'],'Cello · Eunae Jin',US),
('zImzt7gw7xg',2,['Amor Dei'],'Tenor · Jonghyun Park',US),
('k97J2O44uMo',2,['내 기도하는 이 시간'],'Violin Joseph Jin · Piano Youngmo Na',UN),
('tiWJpY5guzQ',3,['O Holy Night'],'Tenor · Jonghyun Park',US),
('7yHaWsM8g_M',1,['Christmas Medley'],'Christmas Concert 2022',US),
('GItPSGgcIvc',2,['하나님의 은혜'],'Flute Wonseok Choi · Piano Jihye Yang',KRr),
('WHvU96SVR7Y',2,['주와 같이','길 가는 것'],'Violin Joseph Jin · Cello Eunae Jin · Piano Jihye Yang',UN)]
GR="colortemperature=temperature=5000:mix=0.6,colorbalance=bs=-0.05:gm=0.02:bm=-0.05:rh=0.03:bh=-0.04,eq=contrast=1.06:saturation=0.9"
def bg(id_,k):
    src=Image.open(f'{FR}{id_}_maxres{k}.jpg').convert('RGB')
    m=src.convert('L').point(lambda v:255 if v>22 else 0); bb=m.getbbox() or (0,0,*src.size)
    # trim pillar/letterbox only if bars are large
    x0,y0,x1,y1=bb; W0,H0=src.size
    if x0<W0*0.06: x0=0
    if W0-x1<W0*0.06: x1=W0
    if y0<H0*0.06: y0=0
    if H0-y1<H0*0.06: y1=H0
    c=src.crop((x0,y0,x1,y1)); w,h=c.size; tr=16/9
    if w/h>tr: nw=int(h*tr); c=c.crop(((w-nw)//2,0,(w-nw)//2+nw,h))
    else: nh=int(w/tr); c=c.crop((0,(h-nh)//3,w,(h-nh)//3+nh))
    c=c.resize((1280,720),Image.LANCZOS); p=OUT+'_t.png'; c.save(p)
    p2=OUT+'_g.png'; subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',GR,'-y',p2],check=True)
    return Image.open(p2).convert('RGBA')
def fitfont(d,lines,name,maxw,start):
    s=start
    while s>40 and max(d.textlength(l,font=F(name,s)) for l in lines)>maxw: s-=2
    return F(name,s)
def make(i,id_,k,title,sub,region):
    im=bg(id_,k)
    # left navy gradient
    g=Image.new('L',(1280,1)); g.putdata([int(max(0,min(235,255*max(0,1-x/980)**1.1*0.97))) for x in range(1280)]); g=g.resize((1280,720))
    nav=Image.new('RGBA',(1280,720),INK+(255,)); nav.putalpha(g); im.alpha_composite(nav)
    b=Image.new('L',(1,720)); b.putdata([int(max(0,(y-470)/250)*150) if y>470 else 0 for y in range(720)]); b=b.resize((1280,720))
    nb=Image.new('RGBA',(1280,720),INK+(255,)); nb.putalpha(b); im.alpha_composite(nb)
    d=ImageDraw.Draw(im)
    comma(im,66,52,40,DAWN2); d.text((96,92),'Menuha',font=F(IS,40),fill=PAPER,anchor='ls')
    spaced_l(d,70,252,region,F(NS,30),DAWN2,7)
    d.line((70,280,140,280),fill=DAWN2,width=2)
    kr=any('가'<=c<='힣' for c in ''.join(title))
    f=fitfont(d,title,SKR if kr else IS,700,96 if len(title)==1 else 80)
    y=300; lh=int(f.size*1.22)
    for l in title: d.text((66,y),l,font=f,fill=PAPER); y+=lh
    fs=fitfont(d,[sub],ISI,720,40)
    d.text((70,y+18),sub,font=fs,fill=DAWN2)
    im.convert('RGB').save(f'{OUT}{i+1:02d}_{id_}.jpg',quality=92)
def spaced_l(d,x,y,text,font,fill,sp):
    for ch in text: d.text((x,y),ch,font=font,fill=fill,anchor='ls'); x+=d.textlength(ch,font=font)+sp
for i,v in enumerate(V): make(i,*v)
json.dump([(v[0],v[4],' '.join(v[2])) for v in V],open(OUT+'index.json','w'),ensure_ascii=False)
