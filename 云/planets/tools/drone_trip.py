"""飞碟的铃和灯：照抄 scripts/drone.gd，一帧一帧走。那边改了这里跟着改。
  python3 -B tools/drone_trip.py [趟数] [粮] [头一趟 [看过]] [赃物] [不拨] [回来] [棚8340-8380] [细]
      一整趟：她从镇西 -1500 走到东街（粮 = 走过粮行街），躲几回、每回等多久、中间放心走多久。头一趟 = 赶集路的板子没落。不拨 = 不算 drones.json 的 easy
      看过 = 罐蟹那段演过了。回来 = 从东边往西走。棚 = 街上多一块照不到的，试用
  python3 -B tools/drone_trip.py 铃 [高0.8]
      她站在路上不动，隔 20 像素一处，铃响到照上最短几秒。高 = 她站的地方在灯口和街面中间的几成，1 是街面"""
import json,sys,math
from pathlib import Path
R=str(Path(__file__).resolve().parent.parent/'data')+'/'
B=json.load(open(R+'drone.json'))['drone'];LS=json.load(open(R+'drones.json'))['list'];K=json.load(open(R+'drone_look.json'));G=K['盯'];RING=K['机身']['铃']
NEW=True; FALL=float(next((a[1:] for a in sys.argv if a[0]=='高' and len(a)>1),1)); HALF=14+46*FALL; STEP=int(next((a[1:] for a in sys.argv if a[0]=='隔'),20)); SOON=2.0; DT=1/60
sm=lambda a,b,v:(lambda t:t*t*(3-2*t))(min(max((v-a)/(b-a),0),1))
def drag(s):
    a,b,c,m=G['领'],G['停'],G['赖'],G['拖']
    return a*sm(-G['从'],-b,s) if s<-b else a-(s+b)*a/b if s<b else -a-(m-a)*(s-b)/(c-b) if s<c else -m*(1-sm(c,G['还'],s))
class Dr:
    def __init__(s,own,x,hid,laden=False,marks=(),wire=None):
        s.own=own;s.r=dict(own);s.x=x;s.hid=hid;s.laden=laden;s.marks=marks;s.wire=wire;s.t=0.;s.pace=1.;s.about=False;s.stay=0.;s.end=0;s.lap=0;s.again=0;s.spot=0;s.last=None;s.rush=False
        s.aside=0.;s.rang=False;s.told=0;s.told_at=-99;s.rings=[];s.clock=0.;s.desk=6371;s.count=-1;s.counted=False;s.halt=0.;s.halted=0;s.near=False;s.open=False;s.place()
    def ease(s): return s.r.get('ease',K['起停'])
    def leg(s): return (s.r['to']-s.r['from'])/s.r['speed']+s.ease()
    def place(s):
        L,h=s.leg(),s.r['hold'];t=s.t%(2*(L+h));w=t<L+h;u=min((t if w else t-L-h)/L,1);e=s.ease()/L
        k=0 if e==0 and u==0 else u*u/(2*e)/(1-e) if u<e else (u-e/2)/(1-e) if u<=1-e else 1-(1-u)**2/(2*e)/(1-e)
        a,b=s.r['from'],s.r['to'];s.at=b+(a-b)*k if w else a+(b-a)*k;s.way=-1 if w else 1
    def rate(s):
        if 'sync' not in s.r or s.wire is None: return 1.
        lap=2*(s.leg()+s.r['hold']);off=(s.wire+s.r['lead']+lap/2-s.t+lap/2)%lap-lap/2
        return 1+min(max(off*.6,-.35),.35)
    def left(s):
        """还有几秒掉头（_t 的秒）"""
        if 'shut' in s.r: return 1e9
        h=s.r['hold'];half=s.leg()+h;cut=max(h-s.own['watch']['hold'],0) if s.laden and 'watch' in s.own else 0
        return half-s.t%half-cut
    def missed(s):
        if s.r.get('steady') or s.lap: return
        if (s.desk-s.at)*s.way<0: s.about=True
        s.rush=abs(s.desk-s.at)>150 or s.about
    def late(s,on):
        """_late()：她刚露出来、灯两秒内到：补铃，灯原地顿一下。on = 她露着"""
        was=s.open;s.open=on
        if s.way!=s.halted: s.halted=0
        if was or not on or 'shut' in s.r or s.rings and s.clock-s.rings[-1]<1 or abs(s.at-s.x)<60: return
        q=max(s.rate(),1)*(3. if s.rush else 1.);t0,a0,w0=s.t,s.at,s.way
        for i in range(20):
            s.t=t0+(i+1)*.1*q;s.place();hit=abs(s.at-s.x)<=60
            if hit: break
        s.t,s.at,s.way=t0,a0,w0
        if not hit: return
        s.rings.append(s.clock)
        if s.halted==0 and not s.about: s.halted=s.way;s.halt=1.8-i*.1/(1.35 if 'sync' in s.r else 1);s.near=i<2
    def step(s):
        r=s.r;s.clock+=DT
        if s.wire is not None: s.wire+=DT
        gap=(s.desk-s.at)*s.way                                       # _look_over：桌边多停 0.7 秒
        if s.laden and abs(gap)<=40 and 'sync' not in r and not r.get('steady'):
            if s.count<0 and not s.counted and gap<8: s.count=0;s.counted=True
            if s.count>=0:
                s.count+=DT
                if s.count>=.7: s.count=-1
        elif abs(gap)>40: s.counted=False;s.count=-1
        was=s.last;s.last=s.at                                        # _second_look
        if 'again' not in r or r.get('steady') or s.lap or s.rush or was is None or abs(s.at-was)>40: s.again=0
        elif s.again==0 and not s.about:
            for m in s.marks:
                if (m-was)*(m-s.at)<=0 and s.at!=was: s.again=1;s.spot=m
        elif s.again==1:
            if (s.at-s.spot)*s.way>r['again'][0]:
                s.again=2;s.about=True
                if not NEW and abs(s.at-s.x)<420: s.rings.append(s.clock)
        elif s.again==2:
            if not s.about and (s.spot-s.at)*s.way<r['again'][1]: s.again=3;s.about=True
        elif s.again==3 and not s.about: s.again=0
        if s.laden and 'watch' in s.own:                              # _rounds
            w=s.own['watch'];L,h=s.leg(),r['hold'];t=s.t%(2*(L+h))
            if L<=t<L+h:
                if s.end!=-1:
                    s.end=-1;s.lap=(s.lap+1)%(w['laps']+1);r['to']=w['to'] if s.lap else s.own['to'];r['hold']=w['hold'] if s.lap else s.own['hold'];s.t=s.leg()+t-L
            elif t>=2*L+h:
                if s.end!=1: s.end=1;r['from']=w['from'];s.t=2*s.leg()+r['hold']+t-2*L-h
            else: s.end=0
        if s.rush and not s.about and abs(s.desk-s.at)<150: s.rush=False
        fast=3. if s.rush else 1.;st=G['停灯'];on=s.hid and 'shut' not in r
        want=0. if s.about or s.count>=0 else st[0]+(fast-st[0])*sm(st[1],st[2],abs(s.at-s.x)) if on else fast
        if s.halt>0: s.halt-=DT;want=0.
        s.pace+=(want-s.pace)*min(DT*(45 if s.halt>0 and s.near else 12),1);d=(s.at-s.x)*s.way;near=-60<d<=RING
        s.stay=s.stay+DT if s.about else 0.
        block=NEW and s.told and 'sync' not in r and s.clock-s.told_at<1.8 and (s.about and s.pace<.06 or s.left()<.05)
        if s.about and s.pace<.06 and not block:
            s.about=False;lap=2*(s.leg()+r['hold']);s.t=(2*s.leg()+r['hold']-s.t)%lap
        s.t+=0 if block else DT*s.pace*s.rate();s.place()
        d=(s.at-s.x)*s.way;s.aside+=((0 if NEW and s.about and s.told else s.way*drag(d))-s.aside)*min(DT*G['跟'],1);e=(s.at+s.aside-s.x)*s.way
        end=s.at if s.about else (r['to'] if s.way>0 else r['from'])
        if NEW and s.told==0 and -60<d<=RING and (end-s.x)*s.way>=HALF-4-50*(1-FALL) and 'shut' not in r and (s.about or s.left()<=SOON*max(s.rate(),1)*fast): s.told=s.way;s.told_at=s.clock;s.rang=True;s.rings.append(s.clock)
        if s.told:
            if s.way!=s.told: s.told=0
        elif e>0 or e<-r['warn']: s.rang=False
        elif not s.rang and e>-(RING+(140 if NEW and s.rush else 0)): s.rang=True;s.rings.append(s.clock)
        w=(s.t%(s.leg()+r['hold']))-s.leg();lamp='shut' not in r or w>=r['shut']['warn']-.02
        return lamp and abs(s.x-s.at-s.aside*(1-FALL))<HALF
ALL={}
def run(name,i,o):
    own={**B,**LS[i]}
    if 'to' in o: own['to']=o['to']
    if o.get('while'): own.update(own['while'])
    res=[]
    for hid in(False,True):
        x=math.ceil((own['from']-HALF+2)/STEP)*STEP;row=[]
        while x<=own['to']+HALF-2:
            d=Dr(own,x,hid,o.get('laden',False),o.get('marks',()),o.get('off',0.) if 'sync' in own else None);lap=2*(d.leg()+own['hold']);was=True;L=[];no_=0
            n=int(lap*(6 if o.get('laden') else 4)/DT);each=int(lap*o['miss']/DT) if 'miss' in o else 0
            since=0;off=-9.
            for j in range(n):
                if each and j%each==each-1: d.missed()
                on=d.step()
                if '看' in sys.argv and x==int(sys.argv[-1]) and hid==False and j%30==0: print(f"{d.clock:.1f} at{d.at:.0f} way{d.way} on{on} told{d.told} rang{d.rang} about{d.about} rush{d.rush} rings{[round(q,1) for q in d.rings[-2:]]}")
                if was and not on: off=d.clock
                if on and not was and (FALL==1 or d.clock-off>.5):
                    q=[v for v in d.rings if v>=since]
                    if d.clock>min(lap,25): L.append(d.clock-q[0] if q else 0.); no_+=not q
                    since=d.clock-.4
                was=on
            row.append((x,min(L) if L else None,no_));x+=STEP
        res.append(row)
    ALL[name]={x:min(v for row in res for q,v,_ in row if q==x and v is not None) for x in [q for q,_,_ in res[0]] if any(v is not None for row in res for q,v,_ in row if q==x)}
    f=[(v,x,'变好' if h else '没变') for h,row in enumerate(res) for x,v,_ in row if v is not None];m=min(f)
    bad=sorted({x for v,x,_ in f if v<1.8});no=sorted({x for row in res for x,_,q in row if q})
    print(f'{name}｜最短 {m[0]:.2f} 秒，站在 {m[1]}（{m[2]}）｜不够 1.8 的 {len(bad)}/{len(res[0])} 处 {bad}｜有一回没响就照上 {no}')
    if '细' in sys.argv: print('   ',' '.join(f'{x}:'+('常亮' if v is None else f'{v:.1f}') for x,v,_ in res[0]))
import copy,random,statistics as st
N=int(next((a for a in sys.argv if a.isdigit()),30)); FIRST='头一趟' in sys.argv; LOOT='赃物' in sys.argv; END=9450 if '粮' in sys.argv else 8760
RUN=150/60; NAMES=['赶集路','陶瓦镇','西街','东街','粮行街']; LV=[None]*5
BACK='回来' in sys.argv; EAST0=8760 if END<9000 else 9750
for a in sys.argv:
    if a[0]=='棚': u,v=map(float,a[1:].split('-')); [q for q in LS if q.get('from',9e9)<u<q.get('to',0)][0]['cover'].append(dict(name='试的',x0=u,x1=v))
IDX=[0,2,3] if FIRST else [1,2,3]
if END>9000: IDX.append(4)
def cover(o,x): return any(c['x0']<=x<=c['x1'] for c in o.get('cover',[]) if c['name']!='板桥底下')
def walk_ok(d,o,x,v,sec,go=99):
    """照现在这样走（v=1）或站着（0），sec 秒里灯照不照到；照到返回第几秒"""
    e=copy.copy(d); e.r=dict(d.r); e.rings=[]; e.hid=False
    for i in range(int(sec*60)):
        x+=v*RUN if i<go*60 else 0; e.x=x
        if e.step() and not cover(o,x): return i/60
    return None
SEEN='看过' in sys.argv; SPOT={}
SET={}      # {哪只: 她走到 from-390 那一刻 _t 拨到几}
def flip(o):
    """左右翻过来：从东边走回来，等于在镜子里往东走"""
    return dict(o,**{'from':-o['to'],'to':-o['from'],'cover':[dict(c,x0=-c['x1'],x1=-c['x0']) for c in o.get('cover',[])]})
def trip(seed,see=1.35,x0=None,end=None):
    end=end or (1500. if BACK else END); x0=x0 if x0 is not None else -float(EAST0) if BACK else -1500.; dice=random.Random(seed); D=[]; done=set()
    for i in IDX:
        o={**B,**LS[i]}
        if FIRST and i==0: o['to']=5000
        if BACK: o=flip(o)
        d=Dr(o,0,False,LOOT and i==2,(),0. if 'sync' in o else None); lap=2*(d.leg()+o['hold'])
        if d.wire is not None: d.wire=dice.random()*lap; d.t=(d.wire+o['lead']+lap)%lap if False else (d.wire+o['lead'])%lap
        else: d.t=dice.random()*lap
        d.place(); D.append((NAMES[i],o,d))
    x=x0; t=0.; mode='走'; since=0.; ev=[]; caught=0; seen=0.; k=0; hid=False; cued=False; show=0; over=0.
    while x<end and t<400:
        for n,o,d in D:
            if n in SET and n not in done and x>=o['from']-390:
                done.add(n); lp=2*(d.leg()+o['hold']); w=SET[n]
                if not isinstance(w,list): d.t=w%lp
                elif (d.t-w[0])%lp>w[1]-w[0]: d.t=(dice.choice(SPOT[n]) if n in SPOT else (w[0]+w[1])/2)%lp
                d.told=0; d.rang=False; d.place()
        if FIRST and not SEEN and not BACK and not cued and x>=4101:      # jar_show.gd 的 _cue()
            cued=True; o,d=D[0][1:]
            if d.at>=4491:
                u=0
                while u<d.leg():
                    d.t=u; d.place()
                    if d.at<=4469: break
                    u+=1/60
                d.t=(u-1)%(2*(d.leg()+o['hold'])); d.told=0; d.place()
        if cued and show<3:                                               # 灯照过罐子、钩过牛、罐子冒腿，然后 _hasten()
            o,d=D[0][1:]
            if show==0 and d.way>0 and d.at>4600: show=1; over=t+.5
            elif show==1 and t>over: show=2
            elif show==2 and x>=o['from']-60 and d.way>0 and 90<d.at-x<330 and d.left()>2.5: d.about=True; show=3
        near=[(n,o,d) for n,o,d in D if o['from']-700<x<o['to']+700]
        if mode=='走':
            hit=None
            if k%6==0:
                for n,o,d in near:
                    if abs(d.at-x)<430:
                        h=walk_ok(d,o,x,1,see,.12)
                        if h is not None: hit=(n,o,d,h)
            if hit:
                n,o,d,h=hit
                if cover(o,x): mode='等'; ev.append([n,'棚底下等',x,t,0.])
                elif walk_ok(d,o,x,0,2.6) is None: mode='站'; ev.append([n,'站着等',x,t,0.])
                else: mode='躲'; ev.append([n,'变',x,t,0.])
                since=t
            else: x+=RUN
        else:
            n,o,d=next(q for q in D if q[0]==ev[-1][0])
            if k%6==0:
                if mode=='站' and walk_ok(d,o,x,0,1.3) is not None: mode='躲'; ev[-1][1]='变'
                elif (mode!='躲' or t-since>1.1) and all(walk_ok(dd,oo,x,1,1.95,.6) is None for nn,oo,dd in near): ev[-1][4]=t-since; mode='走'
        hid=mode=='躲' and t-since>.6
        for n,o,d in D:
            d.x=x; d.hid=hid; d.late(o['from']-60<x<o['to']+60 and not cover(o,x)); on=d.step()
            if on and not hid and not cover(o,x) and abs(d.at-x)<70: seen+=1/60/(.35 if mode in('走','躲') else 1.5)
        if seen>0 and not any(abs(d.at-x)<70 for _,_,d in D): seen=max(seen-1/60,0)
        if seen>=1: caught+=1; seen=0
        t+=1/60; k+=1
    return ev,t,caught
if __name__=='__main__':
    if '铃' in sys.argv:
        for a in [('陶瓦镇',1,{}),('赶集路',0,{}),('赶集路 板子没落',0,{'to':5000}),('西街',2,{}),('西街 桌上有赃物',2,{'laden':True}),('西街 托缸时守桌子',2,{'while':1}),('西街 回头再看 6900',2,{'marks':(6900,)}),('西街 赶回桌子',2,{'miss':.37}),('东街',3,{}),('东街 差四秒赶拍子',3,{'off':4.}),('粮行街',4,{})]: run(*a)
        sys.exit()
    if '不拨' not in sys.argv: 
        SET.update({n:LS[i]['easy'] for i,n in enumerate(NAMES) if 'easy' in LS[i] and (SEEN or BACK or 'easy_if' not in LS[i])}); SPOT.update({n:LS[i]['easy_to'] for i,n in enumerate(NAMES) if 'easy_to' in LS[i]})
    al=[trip(s) for s in range(N)]; per={}
    print(f"{N} 趟｜{'头一趟（赶集路板子没落）' if FIRST else '平常（赶集路那只没了）'}{'，桌上有赃物' if LOOT else ''}｜全程 {st.median(t for _,t,_ in al):.0f} 秒｜没躲开 {sum(c for *_,c in al)} 回")
    H=[]; free=[]
    for ev,t,_ in al:
        z=[]
        for e in ev:
            if z and e[0]==z[-1][0] and e[3]-(z[-1][3]+z[-1][4])<.8: z[-1][4]=e[3]+e[4]-z[-1][3]; continue      # 走不到 0.8 秒又停，算同一回
            z.append(list(e))
        H.append(z)
        for a,b in zip(z,z[1:]): free.append((b[3]-a[3]-a[4],a[0],b[0]))
    q=lambda v:f"{min(v):.1f}～{max(v):.1f}，中间数 {st.median(v):.1f}" if v else '-'
    for n in [NAMES[i] for i in IDX]:
        c=[sum(e[0]==n for e in z) for z in H]; w=[e[4] for z in H for e in z if e[0]==n]; kinds={}
        for z in H:
            for e in z:
                if e[0]==n: kinds[e[1]]=kinds.get(e[1],0)+1
        s=[f for f,a,b in free if a==b==n]
        print(f"  {n}｜停几回 {q(c)}｜每回等 {q(w)} 秒｜两回之间走 {q(s)} 秒，不到 3 秒的 {sum(v<3 for v in s)}/{len(s)}｜{kinds}")
        spots=sorted(((c_,x_*50) for x_,c_ in __import__('collections').Counter(round(abs(e[2])*(-1 if n=='陶瓦镇' else 1)/50) for z in H for e in z if e[0]==n).items()),reverse=True)
        print('     一共等最久',round(max(sum(e[4] for e in z if e[0]==n) for z in H),1),'秒｜停在',' '.join(f'{x_}×{c_}' for c_,x_ in spots[:7]))
    print('  一趟共停',q([len(z) for z in H]),'｜一趟共等',q([sum(e[4] for e in z) for z in H]),'秒｜跨两只之间放心走',q([f for f,a,b in free if a!=b]),'秒')
    if '细' in sys.argv:
        for z in H[:6]: print('  ',' '.join(f"{e[0]}{e[1]}@{e[2]:.0f} {e[3]:.0f}s+{e[4]:.1f}" for e in z))
