"""飞碟抓到人放回哪：每个放人的点，放下以后灯还照她多久、下一回照到还有多久、旁边有没有东西能变。python3 -B tools/drone_drops.py（几秒，不开 Godot）。算法照 drone.gd 的 _carry、_home、where。"""
import json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(R/'tools'))
import fresh, numpy as np
from PIL import Image
J=lambda p:json.load(open(R/p)); base=J('data/drone.json')['drone']; E0=J('data/drone_look.json')['起停']; T0=J('data/tether.json')
P=[];W=[]
for b in fresh.blocks(True):
    w=fresh.walk(b['id'],True); x0,y0=b['at']
    W+=[(p['kind'],[(x+x0,y+y0) for x,y in p['points']],p.get('house')) for p in w['paths']]
    for p in w['props']:
        if p.get('zone')!='street' or not p.get('mimic',True) or 'house' in p: continue
        n=p.get('file',p['id'])
        for f in (R/f"art/newlook/areas/{b['id']}/props/{n}.png",R/f"art/areas/{b['id']}/props/{n}.png"):
            if f.exists(): s=Image.open(f).size; P.append((p['at'][0]+x0+s[0]/2,p['at'][1]+y0+s[1],s[0],p['id'])); break
def floors(x): return [float(np.interp(x,*zip(*q))) for k,q,h in W if not h and k in('walk','platform') and q[0][0]<=x<=q[-1][0]]
soft=lambda k:(lambda k:k*k*(3-2*k))(min(max(k,0),1))
for own in J('data/drones.json')['list']:
    d=dict(base,**own)
    if own['id']==T0['drone'] and '--活板' in sys.argv: d['to']=T0['to']
    e=d.get('ease',E0); leg=(d['to']-d['from'])/d['speed']+e; T=2*(leg+d['hold']); q=e/leg; lv=d.get('level',400)
    def where(t):
        t%=T; w=t<leg+d['hold']; u=min((t if w else t-leg-d['hold'])/leg,1)
        k=u*u/(2*q)/(1-q) if u<q else (u-q/2)/(1-q) if u<=1-q else 1-(1-u)**2/(2*q)/(1-q)
        return d['to']+(d['from']-d['to'])*k if w else d['from']+(d['to']-d['from'])*k
    sh=d.get('shut'); awake=lambda t:not sh or t%(leg+d['hold'])>=leg+sh['warn']          # 闭着眼飞的：停稳、抖完眼皮才照
    shift=lambda t:max(t%(leg+d['hold'])-leg,0)                 # 飞回来正赶上停着：从头抖一遍
    print('\n##',d['id'],f"{d['from']}～{d['to']}，一趟 {T:.1f} 秒")
    for n,s in [(-1,d['first'] if 'first' in d else d['retry']['first'])]+list(enumerate(d['stops'])):
        x,y=s if isinstance(s,list) else (s,None); fs=floors(x)
        if y is None: g=[h for h in fs if d['lens_y']+90<h<d['lens_y']+d.get('deep',200)]; y=max(g) if g else None
        if y is None: print(n,x,'这儿没有路'); continue
        high=min((abs(h-y) for h in fs),default=99)
        hid=any(c['x0']<=x<=c['x1'] and y>c['feet_below'] for c in d['cover']) or y<d['lens_y']+20 or y>d['lens_y']+d.get('deep',200)+30
        stay=[];again=[]
        for i in range(60):
            t0=T*i/60; off=x-where(t0); sec=max(abs(off)/d['retry']['home_speed'],d['retry']['home_min']); on=[]
            for j in range(int((T+8)/.05)):
                a=j*.05; lx=where(t0+a)+off*(1-soft(a/sec)) if a<sec else where(t0+a-(shift(t0+sec) if sh else 0))
                on.append(a>=d['retry']['dark'] and abs(lx-x)<d['light_w']/2 and (not sh or a>=sec and awake(t0+a-shift(t0+sec))))
            first=next((j for j in range(len(on)) if j*.05>=.3 and not on[j]),0)
            nxt=next((j for j in range(first,len(on)) if on[j]),None)
            stay.append(first*.05); again.append((nxt-first)*.05 if nxt else 99)
        near=min(((max(0,abs(px-x)-pw/2),pid) for px,py,pw,pid in P if abs(py-y)<=8),default=(999,'没有'))
        print(n,(x,round(y)),'脚下差',round(high,1),'照不到' if hid else f"放开后灯还在身上 {min(stay):.1f}～{max(stay):.1f} 秒；走开后再照到 最快 {min(again):.1f} 中间数 {sorted(again)[30]:.1f} 秒，短过 1.5 秒的占 {100*sum(a<1.5 for a in again)//60}%",'| 最近能变的',round(near[0]),near[1])
