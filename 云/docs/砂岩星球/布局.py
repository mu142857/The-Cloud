# 大区搭建数据的公用部分：把点、路、屋、东西、人、警察拼成一份 json（和 陶瓦镇其余部分.json 同一个写法），再查一遍走不走得通。
# 用它的：暗渠布局.py、集市布局.py。坐标在脚本里用大区自己的，写进 json 时加 off，变成这一圈的世界坐标。
import json,math,os,re,sys
sys.dont_write_bytecode=True
HERE=os.path.dirname(os.path.abspath(__file__))
JUMP,REACH,FLOOR_H,DOOR_H=40,44,64,58          # 屋顶一级最多高多少、横着最多隔多远（章鱼跳 49）；楼上地板离地；门高
DAY=('morning','noon','afternoon','evening'); DAYCN=dict(zip(DAY,('早上','晌午','下午','傍晚')))
def at_(P,x):                                  # 折线在 x 处的高度
    for (a,b),(c,e) in zip(P,P[1:]):
        if min(a,c)<=x<=max(a,c) and a!=c: return b+(e-b)*(x-a)/(c-a)
class Area:
    def __init__(s,name,off,size,blocks,ring=''):
        s.name,s.off,s.size,s.ring=name,off,size,ring; s.blocks=blocks; s.N={}; s.P=[]; s.open=[]; s.rooms=[]; s.props=[]; s.people=[]; s.extra={}; s.small,s.apart=16,4; s.lead=set(); s.block_ring={}
    def way(s,kind,*pts,mid=(),tag='街'):         # pts：名字 或 (名字,x,y)；mid：只有两个点时中间的折点
        L=[]
        for p in pts:
            if not isinstance(p,str): 
                assert p[0] not in s.N or s.N[p[0]]==(p[1],p[2]),p; s.N[p[0]]=(p[1],p[2]); p=p[0]
            L.append(p)
        for a,b in zip(L,L[1:]): s.P.append(dict(a=a,b=b,kind=kind,tag=tag,pts=[s.N[a],*(mid if len(L)==2 else ()),s.N[b]]))
    def along(s,kind,poly,names,tag='街'):         # 一条起伏的线，上面在几个 x 处有名字
        names=sorted(names,key=lambda t:t[1])
        for n,x in names: s.N[n]=(x,round(at_(poly,x),1))
        for (a,x0),(b,x1) in zip(names,names[1:]): s.P.append(dict(a=a,b=b,kind=kind,tag=tag,pts=[s.N[a],*[(x,y) for x,y in poly if x0<x<x1],s.N[b]]))
    def flat(s,name,x0,y0,x1,y1=None,kind='platform',tag='屋顶',at=(),open_='both'):      # 一块平台；at：上面还要有名字的点
        y1=y0 if y1 is None else y1; s.along(kind,[(x0,y0),(x1,y1)],[(name+'左',x0),(name+'右',x1),*at],tag)
        s.open+= [name+'左',name+'右'] if open_=='both' else [name+open_] if open_ else []
    def ladder(s,top,bottom,tag='街',house=None): s.P.append(dict(a=top,b=bottom,kind='ladder',tag=tag,pts=[s.N[top],s.N[bottom]],**({'house':house} if house else {})))
    def room(s,id,name,x,w,h,foot,door,f=1,roof='flat',r=0,ladders=(),enter=True,**k): s.rooms.append(dict(id=id,name=name,x=x,w=w,h=h,foot=foot,door=door,f=f,roof=roof,r=r,ladders=ladders,enter=enter,**k))
    def prop(s,id,kind,x,y,w,h,at='street',carry=False,**k): s.props.append(dict(id=id,kind=kind,x=x,foot=round(y,1),w=w,h=h,at=at,carry=carry,**k))
    # ------------------------------------------------------------ 切块
    def cut(s):
        X=sorted({b['rect'][0] for b in s.blocks}|{b['rect'][0]+b['rect'][2] for b in s.blocks}); Y=sorted({b['rect'][1] for b in s.blocks}|{b['rect'][1]+b['rect'][3] for b in s.blocks}); out=[]
        for p in s.P:
            if p['kind']=='ladder': out.append(p); continue
            Q=[tuple(q) for q in p['pts']]; R=[Q[0]]; cuts=[]
            for a,b in zip(Q,Q[1:]):
                xs=[x for x in X if min(a[0],b[0])+1<x<max(a[0],b[0])-1] if a[0]!=b[0] else []
                for x in sorted(xs,reverse=a[0]>b[0]): c=(x,round(a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]),1)); R.append(c); cuts.append(c)
                R.append(b)
            ends=[p['a']]; segs=[[R[0]]]
            for q in R[1:]:
                segs[-1].append(q)
                if q in cuts and q!=R[-1]: n=f"接缝{q[0]}_{round(q[1])}"; s.N[n]=q; ends.append(n); segs.append([q])
            ends.append(p['b'])
            for (a,b),g in zip(zip(ends,ends[1:]),segs):         # 上下跨块的：在折点处断开，剩下直的一段写成 bridges
                if s.where(g): out.append(dict(p,a=a,b=b,pts=g)); continue
                L=[a]; 
                for q in g[1:-1]: n=f"{p['a']}·折{round(q[0])}_{round(q[1])}"; s.N[n]=q; L.append(n)
                L.append(b); out+= [dict(p,a=u,b=v,pts=[s.N[u],s.N[v]]) for u,v in zip(L,L[1:])]
        s.P=out
    def where(s,pts,slack=12): return [b['id'] for b in s.blocks for x,y,w,h in [b['rect']] if all(x-slack<=q[0]<=x+w+slack and y-slack<=q[1]<=y+h+slack for q in pts)]
    def home(s,x,y): return next(b['id'] for b in s.blocks if b['rect'][0]<=x<=b['rect'][0]+b['rect'][2] and b['rect'][1]<=y<=b['rect'][1]+b['rect'][3])
    def node_block(s,n):
        for p in s.P:
            if n in(p['a'],p['b']) and p.get('block'): return p['block']
        return s.home(*s.N[n])
    # ------------------------------------------------------------ 拼
    def build(s,notes):
        s.cut(); bridges=[]; O=lambda q:[round(q[0]+s.off[0],1),round(q[1]+s.off[1],1)]; CN=dict(walk='地面',stairs='台阶',platform='平台',ladder='梯子')
        for p in s.P: w=s.where(p['pts'],1 if p['kind']=='ladder' else 12); p['block']=w[0] if w else None
        for p in s.P:
            if not p['block']: assert len(p['pts'])==2,('跨块要是直的',p); bridges.append(dict(a=s.node_block(p['a'])+'/'+p['a'],b=s.node_block(p['b'])+'/'+p['b'],kind=p['kind'],**({'house':p['house']} if 'house' in p else {})))
        rooms=[]
        for r in s.rooms:
            b=r['foot']; x,w,h=r['x'],r['w'],r['h']; rooms.append(dict(id=r['id'],name=r['name'],house=r['name'],block=s.home(x+w/2,b-10),left=x+s.off[0],right=x+w+s.off[0],top=round(b-h+s.off[1],1),floor=round(b+s.off[1],1),enter='door_up' if r['enter'] else None,rect=[x+s.off[0],round(b-h+s.off[1],1),w,h],
              door=dict(center=x+r['door']+14+s.off[0],x=x+r['door']+s.off[0],w=28,h=DOOR_H,foot=round(b+s.off[1],1)),roof=dict(shape=r['roof'],h=r['r'],overhang=0 if r['roof']=='flat' else 7),floors=[dict(y=round(b+s.off[1],1),x0=x+4+s.off[0],x1=x+w-4+s.off[0])]+([dict(y=round(b-FLOOR_H+s.off[1],1),x0=x+4+s.off[0],x1=x+w-4+s.off[0])] if r['f']==2 else []),
              ladders=[dict(name=n,x=lx+s.off[0],top=round(t+s.off[1],1),bottom=round(bt+s.off[1],1)) for n,lx,t,bt in r['ladders']],props=[p['id'] for p in s.props if p['at']==r['id']],people=[p['name'] for p in s.people if any(q.get('house')==r['id'] for q in p['day'])],look=r.get('look','')))
        RID={r['id'] for r in s.rooms if r['enter']}
        s.lines=[dict(id=p['a']+'~'+p['b'],kind=p['kind'],cn=CN[p['kind']],start=O(p['pts'][0]),end=O(p['pts'][-1]),points=[O(q) for q in p['pts']],room=p.get('house')) for p in s.P]
        for r in rooms:
            for k,f in enumerate(r['floors']): u,v=[f['x0'],f['y']],[f['x1'],f['y']]; s.lines.append(dict(id=f"{r['name']}{'一二'[k]}楼",kind='walk',cn='地面',start=u,end=v,points=[u,v],room=r['id']))
            for l in r['ladders']: u,v=[l['x'],l['top']],[l['x'],l['bottom']]; s.lines.append(dict(id=r['name']+l['name'],kind='ladder',cn='梯子',start=u,end=v,points=[u,v],room=r['id']))
        s.links(); near=lambda p: next((r['id'] for r in s.rooms if r['enter'] and p['at']=='street' and abs(r['foot']-p['foot'])<9 and p['x']+p['w']/2>r['x'] and p['x']-p['w']/2<r['x']+r['w']),None)
        D={'_说明':notes,'area':s.name,'ring':s.ring,'offset':list(s.off),'size':list(s.size),'wall_h':90,
         'nodes':{k:O(v) for k,v in s.N.items()},'paths':[dict(a=p['a'],b=p['b'],kind=p['kind'],block=p['block'],points=[O(q) for q in p['pts']],**({'house':p['house']} if 'house' in p else {})) for p in s.P],'open_ends':sorted(set(s.open)),
         'blocks':[dict(id=b['id'],name=b['name'],rect=[b['rect'][0]+s.off[0],b['rect'][1]+s.off[1],*b['rect'][2:]],holds=b['holds'],paths=[p['a']+'~'+p['b'] for p in s.P if p['block']==b['id']],rooms=[r['name'] for r in rooms if r['block']==b['id']],props=[p['id'] for p in s.props if s.home(p['x'],p['foot'])==b['id']],people=[p['name'] for p in s.people if any(s.home(q['x'],q['y'])==b['id'] for q in p['day'])],**({'note':b['note']} if 'note' in b else {})) for b in s.blocks],
         'bridges':bridges,'rooms':rooms,'lines':s.lines,'jumps':s.jumps,'drops':s.drops,'steps':s.steps,
         'props':[dict(id=p['id'],kind=p['kind'],block=s.home(p['x'],p['foot']),left=round(p['x']-p['w']/2+s.off[0],1),top=round(p['foot']-p['h']+s.off[1],1),inside=p['at'] in RID,mimic=True,fade_with=near(p),x=p['x']+s.off[0],foot=round(p['foot']+s.off[1],1),w=p['w'],h=p['h'],at=p['at'],carry=p['carry'],**{k:v for k,v in p.items() if k in('look','when','cargo','stall')}) for p in s.props],
         'people':[dict(name=p['name'],who=p['who'],job=p['job'],day=[dict({k:v for k,v in q.items() if k not in('x','y')},block=s.home(q['x'],q['y']),at=q['x']+s.off[0],y=round(q['y']+s.off[1],1)) for q in p['day']]) for p in s.people]}
        D.update(s.extra); s.D=D; return D
    def links(s):                                 # 靠跳、靠落连起来的
        L=[p for p in s.P if p['kind']!='ladder' and not p.get('house')]; f=lambda p,x: at_(p['pts'],x) if min(q[0] for q in p['pts'])<=x<=max(q[0] for q in p['pts']) else None
        sp=[(min(q[0] for q in p['pts']),max(q[0] for q in p['pts']),min(q[1] for q in p['pts']),max(q[1] for q in p['pts'])) for p in L]; comp=list(range(len(L)))
        def root(i):
            while comp[i]!=i: i=comp[i]
            return i
        for i,p in enumerate(L):
            for j,t in enumerate(L[:i]):
                if {p['a'],p['b']}&{t['a'],t['b']}: comp[root(i)]=root(j)
        s.jumps=[]; s.steps=[]; s.E={}; O=lambda x,y:[round(x+s.off[0],1),round(y+s.off[1],1)]; ident=lambda p:p['a']+'~'+p['b']
        for i,p in enumerate(L):
            for j,t in enumerate(L):
                if i==j or sp[j][0]>sp[i][1]+REACH or sp[j][1]<sp[i][0]-REACH or sp[j][2]>sp[i][3]+4 or sp[j][3]<sp[i][2]-JUMP or root(i)==root(j): continue
                best=None
                for x in range(math.ceil(sp[i][0]),int(sp[i][1])+1,4):
                    for dx in range(-REACH,REACH+1,4):
                        u,v=f(p,x),f(t,x+dx)
                        if u is None or v is None: continue
                        r=u-v; k=(abs(dx)*2+abs(r),x,u,x+dx,v,r)
                        if -4<r<=JUMP and (best is None or k<best): best=k
                if best:
                    _,x,u,x2,v,r=best; (s.jumps if r>=4 else s.steps).append({'from':ident(p),'to':ident(t),'from_at':O(x,u),'to_at':O(x2,v),'rise':round(r,1),'gap':abs(x2-x)}); s.E[(ident(p),ident(t))]='跳'
        for i,p in enumerate(L):                  # 隔着空当往下跳
            for j,t in enumerate(L):
                if i==j or (ident(p),ident(t)) in s.E or root(i)==root(j) or sp[j][0]>sp[i][1]+REACH or sp[j][1]<sp[i][0]-REACH: continue
                for (x,u) in(p['pts'][0],p['pts'][-1]):
                    n=[x+d for d in range(-REACH,REACH+1,4) if f(t,x+d) is not None and 0<=f(t,x+d)-u<=130]
                    if n and p['kind']=='platform': s.E[(ident(p),ident(t))]='跳下去'
        s.drops=[]; by={ident(p):p for p in L}      # 隔着空当、按 ↓ 下不去的，写明往回跳。另开一栏，不混进 jumps
        for j in s.jumps:
            lo,hi=by[j['from']],by[j['to']]
            if j['gap']<1 or j['rise']<8 or hi['kind']!='platform': continue
            U=[q for k,q in enumerate(L) if q['kind']=='platform' and root(k)==root(L.index(hi)) and abs(q['pts'][0][1]-hi['pts'][0][1])<1]; a,b=lo['pts'][0][0],lo['pts'][-1][0]
            if any(min(q['pts'][0][0],q['pts'][-1][0])<max(a,b) and max(q['pts'][0][0],q['pts'][-1][0])>min(a,b) for q in U): continue
            s.drops.append({'from':j['to'],'to':j['from'],'from_at':j['to_at'],'to_at':j['from_at'],'rise':-j['rise'],'gap':j['gap']})
        def below(x,y,me):
            c=[(f(t,x),t) for t in L if t is not me and f(t,x) is not None and f(t,x)>y+8]; return min(c,key=lambda k:k[0])[1] if c else None
        s.falls=[]
        for i,p in enumerate(L):
            if p['kind']=='platform':
                for x in range(math.ceil(sp[i][0])+4,int(sp[i][1])-3,8):
                    t=below(x,f(p,x),p)
                    if t: s.E.setdefault((ident(p),ident(t)),'落')
            for n in(p['a'],p['b']):
                if n in s.open:
                    x,y=s.N[n]; d=1 if x>=max(q[0] for q in p['pts'])-.1 else -1; t=below(x+d*10,y,p)
                    if t: s.E.setdefault((ident(p),ident(t)),'走出去落下'); s.falls.append((n,t['a']))
    # ------------------------------------------------------------ 查
    def graph(s,ban=(),nodes=()):                 # 按点连：同一段路两头互通，跳和落是一段到一段。ban = 不许走的路，nodes = 不许踩的点
        G={n:set() for n in s.N if n not in nodes}; ok={}
        for p in s.P:
            i=p['a']+'~'+p['b']
            if i in ban or p['a'] in nodes or p['b'] in nodes: continue
            ok[i]=p; G[p['a']].add(p['b']); G[p['b']].add(p['a'])
        for (i,j) in s.E:
            if i in ok and j in ok:
                for u in(ok[i]['a'],ok[i]['b']): G[u]|={ok[j]['a'],ok[j]['b']}
        return G
    @staticmethod
    def reach(G,st,rev=False):
        if rev: R={k:set() for k in G}; [R[v].add(k) for k in G for v in G[k]]; G=R
        S=set(st)&set(G); q=list(S)
        while q:
            for v in G[q.pop()]:
                if v not in S: S.add(v); q.append(v)
        return S
    @staticmethod
    def route(G,a,b):
        if a not in G: return None
        P={a:None}; q=[a]
        for u in q:
            if u==b: break
            for v in sorted(G[u]):
                if v not in P: P[v]=u; q.append(v)
        if b not in P: return None
        o=[b]
        while P[o[-1]]: o.append(P[o[-1]])
        return o[::-1]
    def check(s,start,big,exits=()):
        bad=[]; D=s.D; G=s.graph(); A,B=s.reach(G,[start]),s.reach(G,[start],True); free=[n for n in s.N if any(n in(p['a'],p['b']) and not p.get('house') for p in s.P)]
        bad+=['到不了 '+n for n in free if n not in A]+['回不来 '+n for n in free if n not in B]
        solo=[]
        for p in s.P:                              # 断任意一条，大地方还到不到得了
            if p.get('house'): continue
            g=s.graph(ban={p['a']+'~'+p['b']}); a,b=s.reach(g,[start]),s.reach(g,[start],True); m=[n for n in big if n not in a or n not in b]
            if m: solo.append((p['a']+'~'+p['b'],m))
        near={}
        for p in s.P:
            if p['kind']=='ladder':
                for n in(p['a'],p['b']):
                    if not any(n in(t['a'],t['b']) and t['kind']!='ladder' for t in s.P) and not p.get('house'): bad.append('梯子一头没地 '+n)
                continue
            for u,v in zip(p['pts'],p['pts'][1:]):
                an=math.degrees(math.atan2(abs(u[1]-v[1]),abs(u[0]-v[0])))
                if an>62: bad.append(f"太陡 {p['a']}~{p['b']} {an:.0f}")
            for n,Q in((p['a'],p['pts']),(p['b'],p['pts'][::-1])):
                d=1 if Q[1][0]>Q[0][0] else -1; x=Q[0][0]; y=None
                L=sorted([min(q[0] for q in Q),max(q[0] for q in Q)]); X=min(max(x+40*d,L[0]),L[1]); near.setdefault((n,d),[]).append((at_(Q,X),abs(X-x),p['a']+'~'+p['b']))
        for (n,d),v in near.items():
            v.sort()
            for a,b in zip(v,v[1:]):
                if b[0]-a[0]<20*min(1,min(a[1],b[1])/40): bad.append(f'岔口分不开 {n} {"右" if d>0 else "左"} {a[2]} {b[2]} 差{b[0]-a[0]:.0f}')
            if len(v)>1 and (n,-d) not in near: bad.append(f'折返点另一边是空的 {n}')
        LX=[(p['pts'][k][0],p['pts'][k][1],p['a']+'~'+p['b']) for p in s.P if p['kind']=='ladder' for k in(0,1)]; DX=[(r['x']+r['door']+14,r['foot'],r['name']) for r in s.rooms if r['enter']]
        for x,y,n in DX:
            for a,b,m in LX: 
                if abs(a-x)<16 and abs(b-y)<24: bad.append(f'{n}的门离梯子太近 {m}')
            if not any(at_(p['pts'],x) is not None and abs(at_(p['pts'],x)-y)<5 for p in s.P if p['kind']!='ladder'): bad.append(f'{n}的门口没有路')
        for g in D.get('roads',[]):
            n=g['mine']; x,y=s.N[n]; bad+=[f'路口 {n} 离梯子 {m} 太近' for a,b,m in LX if abs(a-x)<16 and abs(b-y)<24]+[f'路口 {n} 离{m}的门太近' for a,b,m in DX if abs(a-x)<16 and abs(b-y)<24]
        for b in s.blocks:
            if b['rect'][2]>2048 or b['rect'][3]>1080: bad.append('块太大 '+b['id'])
        for i,b in enumerate(s.blocks):
            for c in s.blocks[i+1:]:
                p,q=b['rect'],c['rect']
                if p[0]<q[0]+q[2] and q[0]<p[0]+p[2] and p[1]<q[1]+q[3] and q[1]<p[1]+p[3]: bad.append(f"块叠着 {b['id']} {c['id']}")
        ends={}                                    # 左右自动焊：离块边 12 像素内的端点，只许是同一个点
        for p in s.P:
            if p['block'] and p['kind']!='ladder': [ends.setdefault((round(s.N[n][0]),round(s.N[n][1])),set()).add((p['block'],n)) for n in(p['a'],p['b'])]
        XB={b['rect'][0] for b in s.blocks}|{b['rect'][0]+b['rect'][2] for b in s.blocks}; E=[(k,v) for k,v in ends.items() if any(abs(k[0]-x)<=12 for x in XB)]
        for i,(k,v) in enumerate(E):
            for k2,v2 in E[i+1:]:
                if k!=k2 and abs(k[0]-k2[0])<=24 and abs(k[1]-k2[1])<=4 and {a for a,_ in v}!={a for a,_ in v2}: bad.append(f'会焊错 {v} {v2}')
        Rm={r['id']:r for r in s.rooms}; P=s.props; ids=set()
        for i,p in enumerate(P):
            if p['id'] in ids: bad.append('重名 '+p['id'])
            ids.add(p['id'])
            if not(s.small<=p['w']<=128 and p['h']<=120): bad.append('大小 '+p['id'])
            if p['at'] in Rm:
                r=Rm[p['at']]
                if p['x']-p['w']/2<r['x']+4 or p['x']+p['w']/2>r['x']+r['w']-4: bad.append('碰墙 '+p['id'])
                if min(abs(p['foot']-r['foot']),abs(p['foot']-r['foot']+FLOOR_H))>4 and not r.get('odd'): bad.append('屋里悬空 '+p['id'])
            else:
                ys=[abs(at_(t['pts'],p['x'])-p['foot']) for t in s.P if t['kind']!='ladder' and at_(t['pts'],p['x']) is not None]
                if min(ys+[99])>2.6: bad.append(f"悬空 {p['id']} {min(ys+[99]):.1f}")
                bad+=[f"挡着梯子 {p['id']} {m}" for a,b,m in LX if abs(a-p['x'])<p['w']/2+7 and abs(b-p['foot'])<6]+[f"挡着{m}的门 {p['id']}" for a,b,m in DX if abs(a-p['x'])<p['w']/2+16 and abs(b-p['foot'])<6]
            for t in P[i+1:]:
                if t['at']==p['at'] and abs(t['foot']-p['foot'])<30 and abs(t['x']-p['x'])-(p['w']+t['w'])/2<s.apart: bad.append(f"挨着 {p['id']} {t['id']}")
        for m in s.people:
            for q in m['day']:
                if 'house' in q: continue
                if min([abs(at_(t['pts'],q['x'])-q['y']) for t in s.P if t['kind']!='ladder' and at_(t['pts'],q['x']) is not None]+[99])>4: bad.append(f"人悬空 {m['name']} {q['when']}")
        if solo: print('  只有一条路的',[(a,m[:4]) for a,m in solo])
        n=dict(点=len(s.N),路=len(s.P),跳=len(s.jumps),屋=len([r for r in s.rooms if r['enter']]),东西=len(P),人=len(s.people),块=len(s.blocks),上下接=len(D['bridges'])); print(s.name,' '.join(f'{k}{v}' for k,v in n.items()))
        return bad
    def save(s,file):
        t=json.dumps(s.D,ensure_ascii=False,indent=1); t=re.sub(r'\[\s+(-?[\d.]+),\s+(-?[\d.]+)\s+\]',r'[\1, \2]',t); open(HERE+'/'+file,'w').write(t); json.loads(t)
LAYERS=[dict(name='sky',speed=[0,0],holds='天、云，整颗星球共用'),dict(name='plain',speed=[.12,1],holds='很远的红土地，整颗星球共用'),dict(name='cliff',speed=[1,1],holds='最后面的大东西'),dict(name='upper',speed=[1,1],holds='后排'),dict(name='lower',speed=[1,1],holds='前排'),dict(name='main',speed=[1,1],holds='脚下的土和木板；人站在这一层前面'),dict(name='front',speed=[1.25,1],holds='前景，很少，不挡人')]
