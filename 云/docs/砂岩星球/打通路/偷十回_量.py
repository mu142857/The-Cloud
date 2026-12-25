#!/usr/bin/env python3
"""偷十回：三家头一回、第三回、第十回，改了数以后熟手中等手生手各偷几件。python3 -B 偷十回_量.py [次数 25] [罐|菜|布|旧|场|游戏|灯]（一组半分钟上下，只读）
动法是 sand-police 的 偷窃难度_量.py 抄来的（它照 scripts/steal_game.gd 抄），这儿多了几个能改的数，改法写在最底下的 改。给 ../偷十回.md 用。"""
import json,math,random,sys,time,numpy as np
from pathlib import Path
STEAM=Path(__file__).resolve().parents[4]/'cloud_steam'
A=(92,84,388,264); DV=[(312,84,317,173),(104,153,168,158)]; SP=[(196,198),(262,134),(200,102),(356,102),(330,220),(130,140)]
RR=dict(shard=7.5,jar=6.5,clay_bowl=7.25,salt=6.,cloth=7.75,greens=7.,melon_strip=8.,button=6.); WT=dict(shard=2,jar=3,clay_bowl=2,salt=1,cloth=1,greens=1,melon_strip=1,button=1)
BAG=dict(jar_seller=['shard','jar','clay_bowl','salt','shard','jar'],cloth_seller=['shard','cloth']+['shard']*4,greens_seller=['shard','greens','melon_strip','shard','greens','shard'])
EASY=[(196,198),(330,220),(262,134),(200,102),(130,140),(356,102)]      # 从好够到难够（sand-police 量的）
VAL=dict(shard=1,jar=2,clay_bowl=1,salt=2,cloth=3,greens=2,melon_strip=1,button=0)
TK=json.load(open(STEAM/'data/steal_talk_sand.json')); AMIN,AMAX=-3.0019663,-.1396263; ANG=np.arange(AMIN,AMAX,math.radians(.5)); W=(240,258)
def trace(pos,rad,ang=ANG):
    """每个角度：打中谁、飞多远、弹几次、路上的点"""
    n=len(ang); p=np.stack([W[0]+np.cos(ang)*13.5,W[1]+np.sin(ang)*13.5],1); d=np.stack([np.cos(ang),np.sin(ang)],1); hit=np.full(n,-1); ln=np.zeros(n); b=np.zeros(n,int); on=np.ones(n,bool); T=[p.copy()]
    lo=(95,87); hi=(385,261)
    for k in range(187):
        q=p+d*3; bb=np.zeros(n,bool)
        for a in(0,1):
            l=q[:,a]<lo[a]; h=q[:,a]>hi[a]; q[l,a]=2*lo[a]-q[l,a]; q[h,a]=2*hi[a]-q[h,a]; d[l,a]=abs(d[l,a]); d[h,a]=-abs(d[h,a]); bb|=l|h
        for x0,y0,x1,y1 in DV:
            i=(q[:,0]>=x0-3)&(q[:,0]<x1+3)&(q[:,1]>=y0-3)&(q[:,1]<y1+3); s=i&((p[:,0]<=x0-3)|(p[:,0]>=x1+3)); d[s,0]*=-1; d[i&~s,1]*=-1; q[i]=p[i]; bb|=i
        p=np.where(on[:,None],q,p); ln+=on*3; b+=on&bb; on&=b<=3
        for i,(P,r) in enumerate(zip(pos,rad)):
            if P is None: continue
            g=on&(np.hypot(p[:,0]-P[0],p[:,1]-P[1])<=r+3); hit[g]=i; on&=~g
        T.append(p.copy())
        if not on.any(): break
    return hit,ln,b,np.stack(T)
def near(pt,rp): return math.hypot(rp[0]-pt[0],min(pt[1],rp[1])-pt[1])<12.5
def play(who,attn,talk,look,wise=False,rng=random,err=1.,think=.5,P=None):
    CFG={**dict(time=60,drift=.05,noise={},hand=None,order='乱',pull=1.,tied=int(bool(wise)),bag=None),**(P or {})}; TIME,DR,PULL=CFG['time'],CFG['drift'],300*CFG['pull']; nexth=CFG['hand'][0] if CFG['hand'] else 1e9
    R=rng; t=TK[who]; spots=SP[:]; R.shuffle(spots); inside=list(CFG['bag'] or BAG[who])
    if CFG['order']!='乱': inside.sort(key=lambda k:k=='shard'); spots=EASY[:] if CFG['order']=='近' else EASY[::-1]
    it=[dict(id=k,pos=p,home=p,r=RR[k],w=WT[k],got=False,tied=False) for k,p in zip(inside,spots)]
    for i in [i for i in it if i['id']=='jar'][:CFG['tied']]: i['tied']=True
    dt=1/60; T=0; chat='gap'; ct=0; cn=0; ask=set(); facts={}; said={}; an=0; say=0; st=0; reach=''; rt=0; rl=0; rn=0; rw=-1; rp=[0,0]; to=(0,0); pat=0; grip=0; hook='idle'; aim=-math.pi/2; plan=None; held=-1; free=False; tug=0; Q={}; ch=None; pick=5.5; wait=think; out=dict(got=0,catch=0,lost=0,reach=0,first=None,rsec=0.,shots=0,miss=0,peek=0); path=[]; li=0
    def spot():
        L=[i for i in it if not i['got']]
        if reach=='feel': L=[i for i in L if (i['pos'][0]>312)==(rp[0]>312)]
        p=[R.uniform(130,290),R.uniform(120,190)]
        if reach=='feel' and rp[0]>312: p[0]=R.uniform(334,370)
        if L and R.random()<.75: q=R.choice(L)['pos']; p=[q[0]+R.uniform(-12,12),q[1]+R.uniform(4,18)]
        return (min(max(p[0],334),370) if p[0]>312 else min(max(p[0],108),296),min(max(p[1],108),200))
    def rin():
        nonlocal reach,rt,rl,rn,rw,rp,to,pat
        rw=-1
        if reach in('in','feel'): rl+=3; return
        rn+=1; out['reach']+=1; out['first']=out['first'] or T; rl=min(11,7+1.5*(rn-1)); to=spot(); rp=[to[0],54]; reach='in'; rt=0; pat=0
    D=lambda s:len(s)*.09
    while T<TIME:
        if T>=nexth and reach=='' and rw<0 and hook!='caught': nexth=1e9; rin(); rl=CFG['hand'][2]
        T+=dt; say=max(0,say-dt)
        if hook!='caught':
            ct+=dt; attn=max(0,attn-DR*dt)
            if attn<=0 and reach=='' and rw<0 and chat in('gap','ask','pick'): chat='peek'; ct=0; say=0; out['peek']+=1
            if chat=='gap' and ct>.5 and T>.7:
                cn+=1; pick=max(3.8,5.5-.25*(cn-1)); Q=None; ct=0
                if attn>=.25 and cn-an>=3:
                    for q in t['questions']:
                        if q['id'] in said and cn-said[q['id']][1]>=3:
                            f=said.pop(q['id'])[0]; an=cn; Q=dict(opts=[dict(d=.35 if o is f else -.35,lie=o is not f,r=['','五六七八九十'],same=o is f) for o in q['opts']]); say=D(q['again'][1])+.9; sl=D(q['again'][1]); chat='ask'; break
                if Q is None:
                    U=[q for q in t['questions'] if q['id'] not in ask]; fo=[q for q in U if 'need' in q and q['need'] in facts and cn-facts[q['need']]>=2]; fr=[q for q in U if 'need' not in q]
                    if not fo and (not fr or cn%3==0 or attn<.25): Q=dict(opts=R.sample(t['topics'],3)); chat='pick'
                    else: Q=R.choice(fo or fr); ask.add(Q['id']); say=D(Q['q'][1])+.9; sl=D(Q['q'][1]); chat='ask'
            elif chat=='ask' and ct>sl*.6: chat='pick'; ct=0
            elif chat=='pick':
                go=None
                if ct>=pick: go=R.choice(Q['opts']); bl=True
                elif talk!='不理' and ct>(1.5 if talk=='乱回' else 2.2):
                    O=Q['opts']; bl=False
                    if talk=='好好回': O=[o for o in O if o['d']>0]
                    go=R.choice(O)
                if go: ch=go; chat='said'; ct=0; (said.__setitem__(Q['id'],(go,cn)) if 'again' in Q else 0); (facts.__setitem__(go['set'],cn) if 'set' in go else 0)
            elif chat=='said' and ct>.7:
                attn=min(1,max(0,attn+ch['d']-(.12 if bl else 0))); say=D(ch['r'][1])+.9; chat='react'; ct=0
                if ch.get('lie'): rw=1.4
                elif ch['d']>=.3 and reach=='feel': rl-=1.5
            elif chat=='react' and say<=0: chat='gap'; ct=0
            elif chat=='peek' and ct>1.3: attn=.5; say=2; rin(); chat='react'; ct=0
        grip=max(0,grip-dt)
        if rw>=0:
            rw-=dt
            if rw<0: rin()
        if reach:
            rt+=dt; out['rsec']+=dt
            if hook!='caught':
                if reach=='in':
                    k=1-math.exp(-5*dt); rp=[rp[0]+(to[0]-rp[0])*k,rp[1]+(to[1]-rp[1])*k]
                    if rt>.8: reach='feel'; rt=0
                elif reach=='feel':
                    rl-=dt
                    if grip<=0:
                        vx,vy=(to[0]-rp[0])*3,(to[1]-rp[1])*3; v=math.hypot(vx,vy); s=min(1,70/v) if v else 0; rp=[rp[0]+vx*s*dt,rp[1]+vy*s*dt]
                    if math.hypot(rp[0]-to[0],rp[1]-to[1])<3:
                        pat+=dt
                        if pat>.9: pat=0; to=spot()
                    if rl<=0: reach='out'; rt=0
                else:
                    rp[1]-=(40+420*rt)*dt
                    if rp[1]<39: nexth=T+CFG['hand'][1] if CFG['hand'] else 1e9; reach=''; attn=max(attn,.45)
        if hook=='idle':
            if all(i['got'] for i in it): break
            wait-=dt
            if wait<=0 and plan is None:
                h,l,b,P=trace([None if i['got'] else i['pos'] for i in it],[i['r'] for i in it]); ok=h>=0; ok[1:]&=h[1:]==h[:-1]; ok[:-1]&=h[:-1]==h[1:]
                if look and reach in('in','feel'):
                    Y=np.minimum(P[:,:,1],rp[1]); bad=(np.hypot(P[:,:,0]-rp[0],Y-P[:,:,1])<22).any(0); ok&=~bad
                if not ok.any(): wait=.3; continue
                w=np.array([PULL/(1+.55*(it[i]['w']-1)) if i>=0 else 1 for i in h]); c=np.abs(ANG-aim)/.6108652+l/180+l/w; c[~ok]=1e9; plan=ANG[int(c.argmin())]
            if plan is not None:
                s=.6108652*dt; aim+=max(-s,min(s,plan-aim))
                if abs(plan-aim)<1e-6:
                    a=np.array([aim+math.radians(R.gauss(0,err))]); h,l,b,P=trace([None if i['got'] else i['pos'] for i in it],[i['r'] for i in it],a); path=P[:,0]; hitw=int(h[0]); li=0.; hook='out'; plan=None; out['shots']+=1; out['miss']+=hitw<0
        elif hook=='out':
            li+=180*dt/3
            if li>=len(path)-1: li=len(path)-1.; hook='grab'; gt=0; held=hitw; 
            if hook=='grab' and held>=0: attn=0 if it[held]['tied'] else max(0,attn-CFG['noise'].get(it[held]['id'],0))
        elif hook=='grab':
            gt+=dt; hook='back' if gt>=.2 else 'grab'
        elif hook=='back':
            v=460 if held<0 else 380 if free else PULL/(1+.55*(it[held]['w']-1)); li-=v*dt/3
            if li<=0:
                if held>=0: it[held]['got']=True; out['got']+=1; out.setdefault('what',[]).append(it[held]['id'])
                hook='idle'; held=-1; free=False; wait=think
        elif hook=='caught':
            tug+=dt
            if tug>1.4: hook='back'; free=True; grip=.45; to=spot()
        if reach in('in','feel') and hook in('out','grab','back') and not free and near(path[int(max(li,0))],rp): hook='caught'; tug=0; out['catch']+=1
    out['T']=T; return out

手={'熟手':('好好回',True,.6,.4),'中等':('乱回',True,2.,1.),'生手':('乱回',False,4.,2.)}
开={'blind':.95,'plain':.75,'stare':.45}
JB=BAG['jar_seller']; CB=['shard','cloth','button','shard','cloth','shard']; CB2=['shard','cloth','shard','cloth','shard','cloth']
T3=lambda t:dict(zip(('blind','plain','stare'),t))          # 怀表开场有几秒：看不见、平常、正盯着
ORD={'blind':'近','plain':'乱','stare':'远'}; FIRST={'blind':'近','plain':'近','stare':'近'}      # 好东西摆在包口还是里头
改={
 '罐':('jar_seller',[('头一回',dict(order=FIRST)),('第三回',dict(time=T3((42,35,28)),noise={'jar':.25,'clay_bowl':.15},tied=1,order=ORD)),('第十回',dict(time=T3((36,30,23)),noise={'jar':.35,'clay_bowl':.2},tied=2,order=ORD))]),
 '菜':('greens_seller',[('头一回',dict(time=T3((50,50,50)),order=FIRST)),('第三回',dict(time=T3((34,28,22)),order=ORD)),('第十回',dict(time=T3((28,23,18)),order=ORD))]),
 '布':('cloth_seller',[('头一回',dict(bag=CB,order=FIRST)),('第三回',dict(time=T3((42,34,26)),bag=CB2,hand=(7,5,3),order=ORD)),('第十回',dict(time=T3((36,29,22)),bag=CB2,hand=(4,5,4),order=ORD))])}
def 游戏():
    """cloud_steam/data/pickings.json 里现在真有的三档，连摆在哪、灯多近不开包一起读"""
    G=json.load(open(STEAM/'data/pickings.json')); out={}
    for z,(w,L) in 改.items():
        q=[]
        for b,nm in zip(G[w]['bag'],('头一回','第三回','第十回')):
            P={k:b[k] for k in ('pull','noise','tied') if k in b}
            if 'time' in b: P['time']=T3(b['time'])
            if 'hand' in b: P['hand']=(b['hand']['first'],b['hand']['gap'],b['hand']['sec'])
            if w=='cloth_seller': P['bag']=CB if nm=='头一回' else CB2
            if 'put' in G: P['order']=FIRST if nm=='头一回' else ORD
            q.append((nm,P))
        out[z]=(w,q)
    return out
# 灯：西街那只，照 drone.gd 的起停（again_watch.py 同一套）。随便什么时候开口，拉链拉开以后几秒照到
sys.path.insert(0,str(STEAM/'tools')); import again_watch as W_
NEAR=400                                                            # 灯离她多少像素以内、正飞过来，他就不开口（现在 175）
def rooms(x,near=175):
    out=[]; end=lambda w:W_.D['to'] if w>0 else W_.D['from']
    for i in range(0,int(W_.LAP*10)):
        t=i/10; a,w=W_.at(t)
        if abs(x-a)<W_.HALF or -near<(a-x)*w<0 and (end(w)-x)*w>-W_.HALF: continue      # 灯就在跟前，开不了口
        s=1.7
        while abs(x-W_.at(t+s)[0])>=W_.HALF: s+=.05
        out.append(s-1.7)
    return out
OPEN=json.load(open(STEAM/'data/pickings.json')).get('lamp',{}).get('open',175)      # 游戏里现在的
OLD={'jar_seller':rooms(6952),'cloth_seller':rooms(7290),'greens_seller':[60.]}; NEW={**OLD,'jar_seller':rooms(6952,NEAR),'cloth_seller':rooms(7290,NEAR)}; NOW={**OLD,'jar_seller':rooms(6952,OPEN),'cloth_seller':rooms(7290,OPEN)}
def row(name,n,who,edge,h,P,lamp='碰上',ROOM=NEW):
    """lamp：碰上 = 随便什么时候开口；挑好 = 灯刚过去就开口（最长的那一成）；没有 = 不算灯"""
    tk,look,e,th=手[h]; P=dict(P); clock=P['time'][edge] if 'time' in P else 60
    if 'order' in P: P['order']=P['order'][edge]
    L=sorted(ROOM[who]); L=L[-max(1,len(L)//10):] if lamp=='挑好' else [60.] if lamp=='没有' else L
    r=[play(who,开[edge],tk,look,False,random,e,th,{**P,'time':min(clock,random.choice(L))}) for _ in range(n)]; m=lambda k:sum(k(o) for o in r)/n
    w=m(lambda o:sum(WT[i] for i in o.get('what',[]))); v=m(lambda o:sum(VAL[i] for i in o.get('what',[]))); g=m(lambda o:sum(i!='shard' for i in o.get('what',[])))
    print(f"{name} {h} {edge:5s} {lamp} 偷到 {m(lambda o:o['got']):.1f} 件，货 {g:.1f} 件，{w:4.1f} 斤，值 {v:4.1f} 串，用时 {m(lambda o:o['T']):3.0f} 秒，空手 {100*m(lambda o:o['got']==0):3.0f}%，伸手 {m(lambda o:o['reach']):.1f}，被抓住 {m(lambda o:o['catch']):.1f}",flush=True)
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 25; which=sys.argv[2] if len(sys.argv)>2 else '罐'; random.seed(7); t0=time.time()
    if which=='游戏':
        for z,(w,L) in 游戏().items():
            for nm,P in L:
                for h in 手 if nm=='头一回' else ('中等',): row(f'{z} 游戏里 {nm}',n,w,'plain',h,P,ROOM=NOW)
    elif which=='灯':
        for z,(w,_) in 改.items(): 
            for q,R in (('现在',OLD),(f'改成 {NEAR}',NEW)): L=sorted(R[w]); print(f"{z} {q}：能开口的时候 {len(L)/W_.LAP*10:.0f}%；拉开包以后几秒灯照到，最短 {L[0]:.1f}，一半 {L[len(L)//2]:.1f}，最长 {L[-1]:.1f}")
    elif which=='旧':
        for z,w in(('罐','jar_seller'),('菜','greens_seller'),('布','cloth_seller')):
            for h in 手:
                for q in ('碰上','挑好'): row(z+' 现在',n,w,'plain',h,{},q,OLD)
    elif which=='场':
        for z,(w,L) in 改.items():
            for nm,P in L[1:]:
                for e in ('blind','stare'): row(f'{z} {nm}',n,w,e,'中等',P)
    else:
        w,L=改[which]
        for nm,P in L:
            for h in 手:
                for q in ('碰上','挑好')[:1+(w!='greens_seller')]: row(f'{which} {nm}',n,w,'plain',h,P,q)
    print(round(time.time()-t0),'秒')
