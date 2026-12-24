# 从 镇子.py 导出「槐树下」给搭建的会话用，并检查：跳不跳得上、东西挨没挨着。
import json,os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.dont_write_bytecode=True
import 镇子 as Z
from 镇子 import *
loc=lambda p:[round(p[0]-BX,1),round(p[1]-BY,1)]
def build():
    ps=paths(); rooms=[]
    for h in HOUSES:
        if h['x']<BX or h['x']+h['w']>BX+BW: continue
        i=h['id']; b=h['base']; x,y=loc((h['x'],b-h['h']))
        fl=[dict(y=b-BY,x0=x+4,x1=x+h['w']-4)]+([dict(y=b-FLOOR_H-BY,x0=x+4,x1=x+h['w']-4)] if h['f']==2 else [])
        rooms.append(dict(id=i,name=h['name'],house=h['name'],left=x,right=x+h['w'],top=y,floor=b-BY,enter='door_up',rect=[x,y,h['w'],h['h']],door=dict(center=x+h['door'][0]+h['door'][1]/2,x=x+h['door'][0],w=h['door'][1],h=DOOR_H,foot=b-BY),roof=dict(shape=h['roof'],h=h['r'],overhang=7 if h['roof']!='flat' else 3),floors=fl,
          ladders=[dict(name=n,x=lx-BX,top=round(y1-BY,1),bottom=round(y0-BY,1)) for r,n,lx,y0,y1 in INSIDE_LADDERS if r==i],props=[p['id'] for p in PROPS if p['at']==i],people=[p[0] for p in NOON if p[6]==i]))
    CN=dict(walk='地面',stairs='台阶',platform='平台',ladder='梯子')
    lines=[dict(id=f"{p['a']}~{p['b']}",kind=p['kind'],cn=CN[p['kind']],start=loc(p['pts'][0]),end=loc(p['pts'][-1]),points=[loc(q) for q in p['pts']],room=None) for p in ps]
    for r in rooms:
        for k,f in enumerate(r['floors']): a,b=[f['x0'],f['y']],[f['x1'],f['y']]; lines.append(dict(id=f"{r['name']}{'一二'[k]}楼",kind='walk',cn='地面',start=a,end=b,points=[a,b],room=r['id']))
        for l in r['ladders']: a,b=[l['x'],l['top']],[l['x'],l['bottom']]; lines.append(dict(id=r['name']+l['name'],kind='ladder',cn='梯子',start=a,end=b,points=[a,b],room=r['id']))
    ROOM=[r['id'] for r in rooms]
    return {
     "_说明":["「槐树下」晌午，1440×540。坐标都是这一块里的像素，左上角 (0,0)；在整张世界图里要加 (1960,460)。人和东西的 y 都是脚底。",
      "size / spawn / nodes / paths / open_ends / wall_h 和 cloud_steam 的 walk.json 同一个写法，可以直接拷。其他键是给摆东西用的。",
      "纯正面，没有侧墙。layers 里 cliff、upper、lower、main 的 speed 都是 [1,1]：下街、上街、台阶是同一个地方，必须一起动。",
      "main 层只放脚下的土、能变的东西。房子、崖面、台阶、树、竹架的柱子都放 cliff / upper / lower，不然变身会把整栋房子当成一件东西，学不了。",
      "rooms：走进门以后才算数的地板、梯子、东西、人；在外面走街时它们不存在。按 rooms 的 rect 把前墙淡掉。下泥窖的梯子只在拉坯铺屋里。",
      "rooms：left / right / top / floor 是范围，door.center 是门的中间；enter = door_up 是站在门口按 ↑ 进，走出范围算出来。从泥窖爬梯子上来，直接算进了拉坯铺。",
      "lines：能站、能爬的每一条线，start / end 是两头，room 不是 null 的只在进了那间屋以后才有。和 paths 是同一批线，多了屋里的。",
      "jumps：靠往上跳连起来的，从 from 线上的 from_at 跳到 to 线上的 to_at，rise 是高几个像素（最高 38），gap 是横着隔多远，optional 是不一定要走的。往下都是走出边缘掉下去，或按 ↓。",
      "props：left / top 是左上角，foot 是脚底。mimic 能不能变；inside 在不在屋里（屋里的进了屋才能变）；fade_with 不是 null 的，进那间屋时跟前墙一起淡掉。people 也有 inside 和 fade_with。",
      "front_of（和 fade_with 一样，留着给旧的用）：这件东西（这个人）在街上，挡在哪间屋前面。进那间屋时，跟前墙一起淡掉，也不能变成它。",
      "大台阶从中段到顶写成 platform：按 ↓ 能落到拉坯铺屋顶；从屋顶左头往上跳就回到台阶上。",
      "exits 通往还没做的地方，先立墙。",
      "guards：大个站在粮水铺屋里，只看得见进了屋的人（patrol.gd 现在没有这条，要新写）。数哥这会儿在晒场，不在这一块。"],
     "size":[BW,BH],"spawn":"下街西口","wall_h":90,
     "nodes":{k:loc(v) for k,v in NODES.items() if k!='拉坯铺地洞'},
     "paths":[dict(a=p['a'],b=p['b'],kind=p['kind'],points=[loc(q) for q in p['pts']]) for p in ps],
     "open_ends":OPEN,
     "layers":[dict(name='sky',speed=[0,0],holds='天、云'),dict(name='plain',speed=[.12,1],holds='很远的红土地',repeat=True),dict(name='cliff',speed=[1,1],holds='晒场的坡、上街的台地、大台阶、晒场台阶、泥窖的洞壁'),dict(name='upper',speed=[1,1],holds='上街五栋、吊水架的木台'),dict(name='lower',speed=[1,1],holds='下街四栋半、槐树、竹架'),dict(name='main',speed=[1,1],holds='下街的路面和土、能变的东西；人站在这一层前面'),dict(name='front',speed=[1.25,1],holds='前景：下街近处的矮草、绳子、罐口，很少，不挡人')],
     "rooms":rooms,"lines":lines,"jumps":jumps(lines),
     "props":[dict(id=p['id'],kind=p['kind'],left=p['x']-p['w']/2-BX,top=round(p['y']-p['h']-BY,1),inside=p['at'] in ROOM,mimic=True,fade_with=front_of(p['x'],p['w'],p['at']),x=p['x']-BX,foot=round(p['y']-BY,1),w=p['w'],h=p['h'],at=p['at'],carry=p['move'],front_of=front_of(p['x'],p['w'],p['at'])) for p in PROPS],
     "people":[dict(name=n,inside=w in ROOM,fade_with=front_of(x,20,w),sprite=s,pose=a,x=x-BX,foot=round(y-BY,1),facing=f,at=w,doing=t,front_of=front_of(x,20,w)) for n,s,a,x,y,f,w,t in NOON],
     "guards":[dict(name='大个',who='sand_sentry',kind='guard',at=2730-BX,room='liang',facing=-1)],
     "exits":[dict(at=a,to=b,open=False) for a,b in EXITS],
     "tree":dict(trunk=[2508-BX,2534-BX],x=2520-BX,foot=400,h=170),"leak":dict(name='面铺顶上缺的瓦',x=2297-BX,y=round(LOW-88-BY),w=20,h=12,stand='面铺檐',effect='堵住以后，屋里照在小职员脸上的光没了')}
def jumps(lines):                              # 要往上跳的每一对：从哪条线的哪个点，跳到哪条线的哪个点
    out=[]; L_=[l for l in lines if l['kind']!='ladder' and l['room'] is None]
    def pts(l):
        o=[]
        for a,b in zip(l['points'],l['points'][1:]):
            n=max(1,int(abs(b[0]-a[0])//2)); o+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
        return o
    comp={}                                      # 走着就能连上的算同一条，不用跳
    for l in L_:
        s=set(l['id'].split('~')); s=s.union(*[c for c in comp.values() if c&s]); comp.update({k:s for k in s})
    for i in L_:
        for j in L_:
            if comp[i['id'].split('~')[0]]==comp[j['id'].split('~')[0]]: continue
            if (i['id'],j['id']) in NO_JUMP: continue
            c=[(abs(q[0]-p_[0])*2+(p_[1]-q[1]),p_,q) for p_ in pts(i) for q in pts(j) if 4<=p_[1]-q[1]<=STEP_MAX and abs(q[0]-p_[0])<=44]
            if c: _,a,b=min(c); out.append({'from':i['id'],'to':j['id'],'from_at':[round(v,1) for v in a],'to_at':[round(v,1) for v in b],'rise':round(a[1]-b[1],1),'gap':round(abs(b[0]-a[0]),1),'optional':(i['id'],j['id']) in OPTIONAL})
    return out
def test(D):
    bad=[]; N=D['nodes']; ps=[p for p in D['paths'] if p['kind']!='ladder']; seg=[]
    for i,p in enumerate(ps):
        for a,b in zip(p['points'],p['points'][1:]):
            if a[0]>b[0]: a,b=b,a
            seg.append((i,a,b))
    ys=lambda i,x:[a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]) for k,a,b in seg if k==i and a[0]<=x<=b[0]]
    span=[(min(q[0] for q in p['points']),max(q[0] for q in p['points'])) for p in ps]; name=lambda i:ps[i]['a']+'~'+ps[i]['b']
    from collections import defaultdict
    E=defaultdict(dict)
    for i in range(len(ps)):
        for j in range(len(ps)):
            if i==j: continue
            if {ps[i]['a'],ps[i]['b']}&{ps[j]['a'],ps[j]['b']}: E[i][j]=0; continue
            best=None
            for x in range(int(span[i][0]),int(span[i][1])+1,4):
                for dx in range(-44,45,4):
                    for yi in ys(i,x):
                        for yj in ys(j,x+dx):
                            r=yi-yj
                            if r>=0: ok=r<=STEP_MAX and (dx==0 or abs(dx)<=44)           # 往上跳
                            else: ok=(dx==0 and ps[i]['kind']=='platform') or (dx!=0 and (abs(x-span[i][0])<5 or abs(x-span[i][1])<5))          # 落下去
                            if ok and (best is None or r<best): best=r
            if best is not None: E[i][j]=round(best,1)
    for p in D['paths']:
        if p['kind']=='ladder':
            A=[i for i in range(len(ps)) if p['a'] in(ps[i]['a'],ps[i]['b'])]; B=[i for i in range(len(ps)) if p['b'] in(ps[i]['a'],ps[i]['b'])]
            if not A or not B: bad.append('梯子一头没地 '+p['a'])
            for i in A:
                for j in B: E[i][j]=E[j][i]=0
    def reach(s,rev=False):
        S={s}; q=[s]
        while q:
            u=q.pop()
            for v in range(len(ps)):
                if v not in S and ((u in E[v]) if rev else (v in E[u])): S.add(v); q.append(v)
        return S
    s=next(i for i,p in enumerate(ps) if p['a']=='下街西口'); bad+=['到不了 '+name(i) for i in range(len(ps)) if i not in reach(s)]+['回不来 '+name(i) for i in range(len(ps)) if i not in reach(s,True)]
    # 屋顶路一格一格来回都不靠梯子
    chain=['矮墙左','缸婆檐左','缸婆脊左','横板左','面铺脊左','树枝左']; idx=[next(i for i,p in enumerate(ps) if p['a']==c) for c in chain]
    print('屋顶每一级',[(chain[k]+'→'+chain[k+1],E[idx[k]].get(idx[k+1]),E[idx[k+1]].get(idx[k])) for k in range(len(idx)-1)])
    up=[(E[i][j],name(i),name(j)) for i in E for j in E[i] if E[i][j]>0]; print('要跳的最高一级',max(up))
    st=idx[-1]; stairs=next(i for i,p in enumerate(ps) if p['kind']=='stairs' and p['a']=='大台阶脚'); fl=next(i for i,p in enumerate(ps) if p['b']=='大台阶顶' and p['kind']=='platform'); pi=next(i for i,p in enumerate(ps) if p['a']=='拉坯铺顶左'); print('树枝↔台阶',E[st].get(stairs),E[stairs].get(st),' 台阶↔拉坯铺顶',E[fl].get(pi),E[pi].get(fl))
    P=D['props']; R={r['id']:r for r in D['rooms']}
    for i,p in enumerate(P):
        if p['w']>128 or p['h']>120 or p['w']<16: bad.append('大小 '+p['id'])
        a,b=p['x']-p['w']/2,p['x']+p['w']/2
        if p['at'] in R:
            r=R[p['at']]['rect']
            if a<r[0]+4 or b>r[0]+r[2]-4: bad.append('碰墙 '+p['id'])
        gy=[y for k in range(len(ps)) for y in ys(k,p['x'])]
        if p['at'] in('street','upper','roof','under') and min(abs(y-p['foot']) for y in gy)>2: bad.append('悬空 '+p['id'])
        for q in P[i+1:]:
            if q['at']==p['at'] and abs(q['foot']-p['foot'])<30:
                gap=abs(q['x']-p['x'])-(p['w']+q['w'])/2
                if gap<4: bad.append(f"挨着 {p['id']} {q['id']} {gap}")
    for k,v in N.items():
        if not(0<=v[0]<=BW and 0<=v[1]<=BH) and k!='矮墙左': bad.append('出界 '+k)
    print('有问题：',bad or '没有'); return bad
if __name__=='__main__':
    D=build(); b=test(D)
    s=json.dumps(D,ensure_ascii=False,indent=1); import re
    s=re.sub(r'\[\s+(-?[\d.]+),\s+(-?[\d.]+)\s+\]',r'[\1, \2]',s); open(HERE+'/槐树下.json','w').write(s); json.loads(s); print(len(D['nodes']),'个点',len(D['paths']),'段路',len(D['props']),'件东西',len(D['rooms']),'间屋',len(D['people']),'个人和牛')
