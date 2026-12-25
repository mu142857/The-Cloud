"""三种玩家去闯飞碟：小心的、莽撞的、乱点的，各四百次，算多久过、被抓几次。python3 -B tools/drone_players.py（几秒，不开 Godot）。数读 data/drone.json。她的走法是假设的，不是真人。"""
import json,random,statistics as st
from pathlib import Path
R=str(Path(__file__).resolve().parents[1])+'/'
D=json.load(open(R+'data/drone.json'))['drone'];L=json.load(open(R+'data/drone_look.json'))
E=L['起停'];leg=(D['to']-D['from'])/D['speed']+E;T=2*(leg+D['hold']);dt=.05
def where(t):
    t%=T;w=t<leg+D['hold'];u=min((t if w else t-leg-D['hold'])/leg,1);e=E/leg
    k=u*u/(2*e)/(1-e) if u<e else (u-e/2)/(1-e) if u<=1-e else 1-(1-u)**2/(2*e)/(1-e)
    return (D['to']+(D['from']-D['to'])*k if w else D['from']+(D['to']-D['from'])*k),-1 if w else 1
class P:
    def __init__(s,ph): s.x=4210.;s.hid=0.;s.want=False;s.low=False;s.m=0.;s.stop=-1;s.truce=0.;s.caught=[];s.t=0.;s.ph=ph;s.back=0.
    def cover(s): return any(c['x0']<=s.x<=c['x1'] and (s.low if '板桥' in c['name'] else True) for c in D['cover'])
    def tick(s,v,hide):          # v 速度，hide 想躲
        dx,w=where(s.ph+s.t);s.t+=dt;s.truce=max(s.truce-dt,0);s.back=max(s.back-dt,0)
        if hide: v=0;s.hid=min(s.hid+dt,1.1)
        elif s.hid>0: v=0;s.hid=max(s.hid-dt*1.1/.3,0)
        s.x+=v*dt
        for i,q in enumerate(D['stops']):
            if abs(s.x-q)<14 and (i!=1 or s.low): s.stop=i
        lit=abs(s.x-dx)<60 and not s.cover() and s.truce<=0 and s.back<=0
        if lit and s.hid<.6:
            s.m+=dt/(D['seen_move'] if v or s.hid>0 else D['seen_still'])
        else: s.m=max(0,s.m-dt/D['forget'])
        if s.m>=1:
            s.caught.append((round(s.t,1),int(s.x),s.stop));s.m=0;s.t+=2.1;s.ph-=2.1;s.x=4210. if s.stop<0 else float(D['stops'][s.stop]);s.low=s.stop==1;s.hid=0 if s.stop==1 else 1.1;s.truce=2.;s.back=2.
            return True
def careful(p,rng):
    dx,w=where(p.ph+p.t);d=dx-p.x;near=d*w<0
    if p.cover(): p.low=p.low; go=(not near and abs(d)>70) or abs(d)>430
    else: go=(not near and abs(d)>75) or abs(d)>(300 if p.hid==0 else 420)
    if 4600<p.x<4720: p.low=True
    elif p.x>4720: p.low=False
    return (150 if go else 0),not go and not p.cover()
def rash(p,rng): return 225,False
def rash2(p,rng):            # 莽撞，但被抓两次以后学着看见它就停
    if len(p.caught)<2: return 225,False
    return careful(p,rng)
def mash(p,rng):
    if p.t>=getattr(p,'nx',0): p.nx=p.t+rng.uniform(.15,.8);p.act=rng.choices([(150,False),(225,False),(-150,False),(0,False),(0,True)],[5,2,2,2,2])[0]
    return p.act
for n,f in (('小心的',careful),('莽撞的',rash),('莽撞两次才学乖的',rash2),('乱点的',mash)):
    ts=[];cs=[];lo=[];dead=0;rep=[]
    for i in range(400):
        rng=random.Random(i);p=P(rng.uniform(0,T))
        while p.x<5470 and p.t<300:
            v,h=f(p,rng);p.x=max(p.x,4100);p.tick(v,h)
        if p.t>=300: dead+=1
        ts.append(p.t);cs.append(len(p.caught))
        gaps=[b[0]-a[0] for a,b in zip(p.caught,p.caught[1:])];rep+=gaps
    q=lambda a,k:sorted(a)[int(len(a)*k)]
    print(n,'中位',round(q(ts,.5)),'秒 最慢九成',round(q(ts,.9)),'秒；被抓 中位',q(cs,.5),'九成',q(cs,.9),'最多',max(cs),'；五分钟没过',dead,'/400','；两次被抓最近隔',round(min(rep),1) if rep else '-','秒，5 秒内连着被抓',sum(g<5 for g in rep),'/',len(rep))
