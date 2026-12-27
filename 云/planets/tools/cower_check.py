"""飞碟来的时候摊主缩着（law.gd 推给 air.hush，到 0.6 就算停住）：缩了以后灯几秒才照到她、灯走了以后还缩几秒，够不够偷一件。
python3 -B tools/cower_check.py（两三秒，不开 Godot）。算法照 drone.gd 的 where、_wink、_process（press、quiet、ebb）；偷一件要几秒照 stall_talk.gd、steal_game.gd。没算章：她站着不动、没变。"""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[1]; J=lambda p:json.load(open(R/p))
B=J('data/drone.json')['drone']; L=J('data/drone_look.json'); O=L['先后']; HEAVY=L['最重']; DT=1/60; SHUT=.6
AT={b['id']:b['at'][0] for v in J('data/maps/sand.json').values() if isinstance(v,list) for b in v if isinstance(b,dict) and 'at' in b and 'id' in b}
def S(a,b,x):
    u=min(max((x-a)/(b-a),0),1); return u*u*(3-2*u)
def toward(a,b,d): return min(a+d,b) if a<b else max(a-d,b)
def path(d):
    e0=d.get('ease',L['起停']); T=abs(d['to']-d['from'])/d['speed']+e0; H=d['hold']; e=e0/T
    def at(t):
        t%=2*(T+H); w=t<T+H; s=t if w else t-T-H; u=min(s/T,1)
        k=u if e==0 else u*u/(2*e)/(1-e) if u<e else (u-e/2)/(1-e) if u<=1-e else 1-(1-u)**2/(2*e)/(1-e)
        a,b=(d['to'],d['from']) if w else (d['from'],d['to']); return a+(b-a)*k,(-1 if w else 1),s-T
    return at,2*(T+H)
def steal(path_len,w):
    """从选「偷」到东西进包：话框淡完、拉链拉开、伸出去、抓、拖回来。没算瞄准"""
    return .28+1.7+path_len/180+.2+path_len/(300/(1+.55*(w-1)))
def run(name,x,d,near=None):
    """near = (灯心离他几像素以内开始缩, 过了他几像素松开)；不给就用 hush 到 0.6"""
    at,lap=path(d); press=ebb=0.; rows=[]; half=d['light_w']/2
    for i in range(int(3.5*lap/DT)):
        t=i*DT; px,way,park=at(t); q=(px-x)*way
        press=toward(press,1-S(HEAVY,d['warn'],abs(px-x)),DT*(3 if abs(1-S(HEAVY,d['warn'],abs(px-x))-press)<.1 else 1.4))
        ebb=toward(ebb,S(0,130,q),DT*.8)
        quiet=S(0,O['布'],press)*(1-ebb)+S(*O['布回'],press)*ebb
        awake='shut' not in d or 0<=park-d['shut']['warn']
        shut=quiet>=SHUT if near is None else -near[0]<q<near[1]
        if t>lap*.5: rows.append((t,shut,awake and abs(px-x)<half))
    out=[]; start=None; lit=None
    for t,c,l in rows+[(rows[-1][0],False,False)]:
        if c and start is None: start=t; first=last=None
        if c and l: first=first or t; last=t
        if not c and start is not None:
            if lap<=start<2*lap: out.append((first and first-start,last and t-last,t-start))
            start=None
    print(name,f'一趟 {lap:.1f} 秒，缩着的占 {100*sum(c for *_,c in out)/lap:.0f}%')
    for a,b,c in out: print('   缩 %.1f 秒；'%c+('灯照到以前 %.1f 秒，灯走了以后 %.1f 秒'%(a,b) if a is not None else '灯没照到她'))
if __name__=='__main__':
    print('偷一件最少几秒（不算瞄准）：近的轻的 %.1f，中间的 %.1f，最深的重的 %.1f'%(steal(60,1),steal(110,2),steal(170,3)))
    near=[]
    for s in J('data/world.json')['planets']['sand']['police']['stalls']:
        x=AT[s['area']]+s['stand']
        for q in J('data/drones.json')['list']:
            d={**B,**q}
            if d.get('from') is None or 'gone' in q: continue
            if d['from']-d['warn']<x<d['to']+d['warn']: near.append((f"{s['id']}（{x}）· {d['id']}",x,d))
    print('\n照现在的 hush 到 0.6'); [run(*n) for n in near]
    for a,b in ((330,130),(300,60)): print(f'\n改成灯心离他 {a} 像素开始缩、过了他 {b} 像素松开'); [run(*n,near=(a,b)) for n in near if n[2]['from']-60<n[1]<n[2]['to']+60]
