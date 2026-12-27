"""西街那只桌上有赃物时怎么飞：巡一趟街、守 laps 趟桌子。桌边每回空当几秒、够拿几件；两个摊子一趟里几成时间头上没灯。python3 -B tools/desk_watch.py（一两秒，不开 Godot）。算法照 drone.gd 的 where、_rounds、_look_over，law.gd 的 _desk。"""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[1]; J=lambda p:json.load(open(R/p))
B=J('data/drone.json')['drone']; E0=J('data/drone_look.json')['起停']; D={**B,**next(d for d in J('data/drones.json')['list'] if 'watch' in d)}; W=D['watch']
DT=.02; DESK=6371; HALF=D['light_w']/2; SPEED=D['speed']; EASE=D.get('ease',E0)
def leg(a,b,wary,seen=[]):
    """从 a 飞到 b，一格一格记灯在哪；wary：桌子正上头多停 0.7 秒"""
    L=abs(b-a); T=L/SPEED+EASE; e=EASE/T; out=[]; t=0.; stop=0.; done=False
    while t<T:
        u=t/T; k=u*u/(2*e)/(1-e) if u<e else (u-e/2)/(1-e) if u<=1-e else 1-(1-u)**2/(2*e)/(1-e)
        x=a+(b-a)*k; out.append(x)
        if wary and not done and (DESK-x)*(1 if b>a else -1)<8: stop+=DT; done=stop>=.7; continue
        t+=DT
    return out
def round_(wary,loot=True):
    if not loot: return leg(D['to'],D['from'],wary)+[D['from']]*int(D['hold']/DT)+leg(D['from'],D['to'],wary)+[D['to']]*int(D['hold']/DT)
    o=leg(D['to'],W['from'],wary)
    for _ in range(W['laps']): o+=[W['from']]*int(W['hold']/DT)+leg(W['from'],W['to'],wary)+[W['to']]*int(W['hold']/DT)+leg(W['to'],W['from'],wary)
    return o+[W['from']]*int(D['hold']/DT)+leg(W['from'],D['to'],wary)+[D['to']]*int(D['hold']/DT)
def gaps(path,x):
    on=[abs(p-x)<HALF for p in path]; j=on.index(True); g=[];c=0
    for v in on[j:]+on[:j]+[True]:
        if v:
            if c: g.append(round(c*DT,1))
            c=0
        else: c+=1
    return g
items=lambda g:max(0,int((g-.3-.57)/.85)+1) if g>.87 else 0        # 手 0.55 秒够一件，缩回来 0.3 再够下一件；灯到以前留 0.3 秒收手
if __name__=='__main__':
    for name,loot,wary in (('桌上没东西',0,0),('桌上有赃物，今天没拿过',1,0),('桌上有赃物，今天拿过',1,1)):
        p=round_(wary,loot); print(f'\n{name}：一轮 {len(p)*DT:.1f} 秒')
        for side,x in (('桌子左边',6345),('正中',6371),('右边',6398)):
            g=gaps(p,x); print(' ',side,'空当',g,'→ 拿',[items(v) for v in g],'件')
        for s,x in (('卖罐子的',6670+282),('卖布的',6670+620)):
            on=[abs(q-x)<HALF for q in p]; g=gaps(p,x); print(' ',s,f'灯在头上 {100*sum(on)/len(on):.0f}%，最长空着 {max(g)} 秒')
    # 巡街那一趟上，灯一离开就开始拿：第一件以后灯几秒到，一共够拿几件。照 drone.gd 的 missed、_dwell：0.35 秒才响，刹住，掉头，3 倍快赶到离桌子 150，再照平常飞
    import re
    src=(R/'scripts/drone.gd').read_text(); num=lambda n:float(re.search(rf'const {n} := ([\d.]+)',src).group(1)); HURRY,NEAR=num('HURRY'),num('HURRY_TO'); T=abs(D['to']-W['from'])/SPEED+EASE; HOLD=D['hold']; LAP=2*(T+HOLD)
    def at(t):
        t%=LAP; w=t<T+HOLD; u=min((t if w else t-T-HOLD)/T,1); e=EASE/T; k=u*u/(2*e)/(1-e) if u<e else (u-e/2)/(1-e) if u<=1-e else 1-(1-u)**2/(2*e)/(1-e)
        return (D['to']+(W['from']-D['to'])*k if w else W['from']+(D['to']-W['from'])*k),-1 if w else 1
    def back(t0,x):
        """t0 这一刻拿到第一件 → 灯几秒以后照到 x"""
        t=t0; pace=1.; about=rush=False; s=0.
        while s<60:
            s+=DT
            if s-DT<.35<=s: px,w=at(t); about=(DESK-px)*w<0; rush=about or abs(px-DESK)>NEAR
            if rush and not about and abs(at(t)[0]-DESK)<NEAR: rush=False
            pace+=((0 if about else HURRY if rush else 1)-pace)*min(DT*12,1); t+=DT*pace
            if about and pace<.06: about=False; t=(2*T+HOLD-t)%LAP
            if abs(at(t)[0]-x)<HALF: return s
    print('\n巡街那一趟，少一件就掉头')
    for side,x in (('桌子左边',6345),('正中',6371),('右边',6398)):
        t=T+HOLD
        while at(t)[0]<x+HALF and t<LAP: t+=DT      # 灯往东走，过了她才算走了
        res=[]; q=t+.57
        while q<LAP+T and not(at(q)[1]<0 and abs(at(q)[0]-x)<HALF): px,w=at(q+.35); res.append((back(q,x),(DESK-px)*w<0 or abs(px-DESK)>NEAR)); q+=.1
        n=lambda v:1+int(max(v-.3,0)/.85); hot=[v for v,k in res if k]
        print(' ',side,f'灯一走就拿：{res[0][0]:.1f} 秒后照到，够拿 {n(res[0][0])} 件；等它飞到最远才拿：{max(hot):.1f} 秒，{n(max(hot))} 件；惊动它以后最快 {min(hot):.1f} 秒照到（躲要 1.1 秒）')
