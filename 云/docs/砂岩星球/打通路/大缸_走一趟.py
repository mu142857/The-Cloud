#!/usr/bin/env python3
"""跟着大缸走一整趟：照 jar_cart.gd 的写法推缸，飞碟从每个拍子上开始各走一遍，她跟在棚子底下，反应慢几拍。
python3 -B 打通路/大缸_走一趟.py。数现读 cloud_steam/data/jar_cart.json、drones.json，不开 Godot。"""
import json
from pathlib import Path
C=Path(__file__).resolve().parents[4]/"cloud_steam/data"; J=json.loads((C/"jar_cart.json").read_text()); G=J["goose"]; W=next(d for d in json.loads((C/"drones.json").read_text())["list"] if d["id"]=="西街的飞碟"); E=W["while"]; R=json.loads((C/"drone.json").read_text())["drone"]; roof=W["cover"][0]
DT=1/60; LEG=(E["to"]-E["from"])/E["speed"]; LAP=2*(LEG+E["hold"]); DESK=6355; half=R["light_w"]/2
def fly(t):
    t%=LAP; w=t<LEG+E["hold"]; u=min((t if w else t-LEG-E["hold"])/LEG,1); return E["to"]-(E["to"]-E["from"])*u if w else E["from"]+(E["to"]-E["from"])*u
ss=lambda a,b,v:(lambda k:k*k*(3-2*k))(min(max((v-a)/(b-a),0),1))
def run(ph,slow,learn,log=None):
    """slow = 反应几秒；learn = 知道赶鹅那一下要往前挪。返回 (走到桌边没有, 在哪被抓, 几秒)"""
    x=J["home"]; i=0; st=0.; state="W"; tilt=-1.; lean=0.; cough=False; her=x; m=0.; t=0.; hist=[]; hold=0.; out=False
    while t<90:
        t+=DT; st+=DT; L=fly(ph+t)
        if state=="W":
            to=J["stops"][i][0]; x=max(x-J["speed"]*DT,to)
            if x<=to: state="S"; st=0.; cough=False
        elif state=="S":
            w=J["stops"][i][1]
            if w=="goose":
                if tilt<0:
                    k=next((n*.1 for n in range(31) if abs(fly(ph+t+n*.1)-(G["at"]+10))<half),9e9)
                    cough|=G["early"]+G["lead"]<k<=G["cough"]
                    if cough and 0<k<=G["early"] or st>G["most"] and k>1e9: tilt=0.
                else:
                    tilt+=DT; lean=ss(0,.25,tilt)*(1-ss(G["tilt"],G["tilt"]+.3,tilt))
                    if tilt>=G["tilt"]+.3: tilt=-1.; lean=0.; i+=1; state="W"
            elif w=="her":
                if out=="back" and abs(her-x)<=J["half"]: return True,None,t
                if st>=J["wait"]: return False,"没等到空当",t
            elif st>=w: i+=1; state="W"
        shade=x-G["lean"]*lean; hist.append(shade if learn else x); goal=hist[max(0,len(hist)-1-int(slow/DT))]
        if state=="S" and J["stops"][i][1]=="her":
            if not out and st>slow and L>x+20 and fly(ph+t+.1)>L: out="go"          # 灯刚从头顶过去、正往东走
            if out=="go":
                goal=DESK
                if her<=DESK+18:                                     # 桌边 14 以内够得着
                    goal=her; hold+=DT
                    if hold>=J["untie"]: out="back"
            if out=="back": goal=x-J["half"]+6
        v=150 if abs(goal-her)>1.5 else 0; her+=max(-v*DT,min(v*DT,goal-her)) if v else 0
        dark=roof["x0"]<=her<=roof["x1"] or abs(her-shade)<=J["half"]
        m=m+DT/(R["seen_move"] if v else R["seen_still"]) if abs(L-her)<half and not dark else max(0,m-DT/R["forget"])
        if m>=1: return False,f"{her:.0f} 被抓",t
    return False,"走不完",t
if __name__=="__main__":
    from collections import Counter
    P=[k*LAP/60 for k in range(60)]
    for name,slow,learn in (("反应 0.2 秒，赶鹅时知道往前挪",.2,True),("反应 0.35 秒，知道往前挪",.35,True),("反应 0.5 秒，知道往前挪",.5,True),("赶鹅时站着没动",.2,False)):
        r=[run(p,slow,learn) for p in P]; ok=[q[2] for q in r if q[0]]; print(f"{name}：{len(ok)}/60 走成"+(f"，{min(ok):.0f}～{max(ok):.0f} 秒" if ok else ""),dict(Counter(q[1] for q in r if not q[0])))
