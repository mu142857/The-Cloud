"""第二天起，西街那只飞过偷过的摊子，抖一下，掉头再看一眼：灯走了到抖几秒、抖了到照回来几秒、照多久、一趟变多长。python3 -B tools/again_watch.py（不开 Godot）。算法照 drone.gd 的 _dwell、_second_look。"""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[1]; J=lambda p:json.load(open(R/p))
B=J('data/drone.json')['drone']; L=J('data/drone_look.json'); D={**B,**next(d for d in J('data/drones.json')['list'] if 'watch' in d)}
OUT,NEAR=D.get('again',[170,30]); G=L['盯']['停灯']; HALF=D['light_w']/2; E=L['起停']; T=(D['to']-D['from'])/D['speed']+E; H=D['hold']; LAP=2*(T+H); DT=1/60; HIDE=1.1
def S(a,b,x):
    u=min(max((x-a)/(b-a),0),1); return u*u*(3-2*u)
def at(t):
    t%=LAP; w=t<T+H; u=min((t if w else t-T-H)/T,1); e=E/T; k=u*u/(2*e)/(1-e) if u<e else (u-e/2)/(1-e) if u<=1-e else 1-(1-u)**2/(2*e)/(1-e)
    return (D['to']+(D['from']-D['to'])*k,-1) if w else (D['from']+(D['to']-D['from'])*k,1)
def fly(spots,her,hid,laps=3):
    """一格一格飞；spots 偷过的摊子，her 她站哪，hid 她变没变。返回 [(秒, 灯在哪, 往哪, 刚抖)]"""
    t=0;pace=1.;about=False;ph=0;spot=0;prev=at(0)[0];out=[];s=0.
    while s<laps*60:
        x,w=at(t); ring=False
        if ph==0 and not about:
            for q in spots:
                if (q-prev)*(q-x)<=0 and prev!=x: ph,spot=1,q
        elif ph==1 and (x-spot)*w>OUT: about=ring=True; ph=2; sign=w
        elif ph==2 and not about and (spot-x)*w<NEAR: about=True; ph=3
        elif ph==3 and not about: ph=0
        prev=x; want=0 if about else G[0]+(1-G[0])*S(G[1],G[2],abs(x-her)) if hid else 1
        pace+=(want-pace)*min(DT*12,1)
        if about and pace<.06: about=False; t=(2*T+H-t)%LAP
        else: t+=DT*pace
        s+=DT; out.append((s,x,w,ring))
    return out
def lap(o):
    z=[a[0] for a,b in zip(o,o[1:]) if a[1]>D['from']+5>=b[1]]; return z[1]-z[0]
if __name__=='__main__':
    jar,cloth=6952,7290
    print(f'平时一趟 {lap(fly([],0,False)):.1f} 秒；偷过一家（卖罐子的）{lap(fly([jar],0,False)):.1f}，两家都偷过 {lap(fly([jar,cloth],0,False)):.1f}')
    for n,h in(('卖罐子的',jar),('卖布的',cloth)):
        for hid in(False,True):
            o=fly([jar,cloth],h,hid); on=[abs(x-h)<HALF for _,x,_,_ in o]
            for i,(s,x,w,r) in enumerate(o):
                if not r or abs(x-h)>OUT+20 or s<5: continue
                a=next(j for j in range(i,0,-1) if on[j]); b=next((j for j in range(i,len(o)) if on[j]),None); c=next((j for j in range(b,len(o)) if not on[j]),None)
                print(f"{n} 灯往{'西' if w<0 else '东'}过去{'（她变着）' if hid else ''}：灯走了 {(i-a)*DT:.1f} 秒后抖一下，再过 {(b-i)*DT:.1f} 秒照回来（躲要 {HIDE}），照着 {(c-b)*DT:.1f} 秒")
                if s>90: break
