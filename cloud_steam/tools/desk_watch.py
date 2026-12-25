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
