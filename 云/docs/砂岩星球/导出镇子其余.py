# 从 镇子.py 导出「槐树下」以外的陶瓦镇，写成 陶瓦镇其余部分.json。和 槐树下.json 同一个写法，但全用世界坐标。
import json,os,sys,re
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.dont_write_bytecode=True
from 镇子 import *
import 镇子 as Z, 导出槐树下 as HS
r1=lambda p:[round(p[0],1),round(p[1],1)]
def police():                                      # 世界坐标一份；for_world_json 是换成块内坐标的，能直接抄进 world.json
    import copy; B='sand_zhenxi'; P=copy.deepcopy(POLICE2); L=copy.deepcopy({k:POLICE2[k] for k in('officers','tables','out','stalls')}); sh=lambda y: round(y-460,1)
    for o in P['officers']: [q.update(block=B) for q in o['posts']]
    for t in P['tables']+P['out']+P['flags']: t['block']=B
    for o in L['officers']:
        for q in o['posts']: q['area']=B; q['y']=sh(q['y']); q.pop('note')
    for t in L['tables']: t['area']=B; t['at'][1]=sh(t['at'][1]); t['slots']=[[x,sh(y)] for x,y in t['slots']]
    for t in L['out']: t['area']=B; t['y']=sh(t['y'])
    return dict(P,for_world_json=L)

def where(pts):                                    # 这几个点归哪一块；块边放宽 12，晒场那条线优先归晒场
    ok=[i for i,_,(x,y,w,h),_ in BLOCKS if all(x-12<=p[0]<=x+w+12 and y-12<=p[1]<=y+h+12 for p in pts)]; return ok
def blocks(ps):
    out={i:dict(id=i,name=n,at=[r[0]-BX,r[1]-BY],rect=list(r),holds=t,paths=[],rooms=[],props=[],people=[]) for i,n,r,t in BLOCKS}
    for p in ps:
        w=where(p['pts']) 
        if (p['a'],p['b'])==('晒场台阶口','晒场口'): continue            # 这一段写在 bridges
        if not w: raise SystemExit('这条路跨块没断开 '+p['a']+'~'+p['b'])
        out[w[0]]['paths'].append(p['a']+'~'+p['b'])
    for k,L in(('props',[(p['id'],p['x'],p['y']) for p in PROPS2]),('people',[(n,x,y) for n,s,a,x,y,f,w,t in NOON2]),('rooms',[(h['name'],h['x']+h['w']/2,h['base'] or g(h['x']+20)) for h in [h for h in HOUSES if h['id'] in('che','pu')]+ROOMS2])):
        for n,x,y in L: out[[i for i,_,r,_ in BLOCKS if r[0]<=x<r[0]+r[2] and r[1]<=y<=r[1]+r[3]+12][0]][k].append(n)
    return list(out.values())
def build():
    ps=paths2(); CN=dict(walk='地面',stairs='台阶',platform='平台',ladder='梯子'); rooms=[]
    for h in [h for h in HOUSES if h['id'] in('che','pu')]+ROOMS2:
        i=h['id']; x,w=h['x'],h['w']; k=i=='yao'; b=h['base'] if not k else None
        fl=[dict(points=[[x+6,g(x+6)],[x+w-6,g(x+w-6)]])] if k else [dict(y=b,x0=x+4,x1=x+w-4)]+([dict(y=b-FLOOR_H,x0=x+4,x1=x+w-4)] if h['f']==2 else [])
        top=g(x+w)-58 if k else b-h['h']; floor=g(x) if k else b; dx=x+h['door'][0]; e=dict(center=dx+h['door'][1]/2,x=dx,w=h['door'][1],h=54 if k else 54 if i=='peng' else DOOR_H,foot=round(g(dx+16),1) if k else b)
        rooms.append(dict(id=i,name=h['name'],house=h['name'],left=x,right=x+w,top=round(top,1),floor=round(floor,1),enter='door_up',rect=[x,round(top,1),w,round(floor-top,1)],door=e,roof=dict(shape=h['roof'],h=h['r'],overhang=7),floors=fl,
          ladders=[dict(name='上楼的梯子',x=1128,top=867-FLOOR_H,bottom=867)] if i=='che' else [dict(name='通风井，下到老窑',x=3990,top=g(3990),bottom=under(3990))] if k else [],props=[p['id'] for p in PROPS2 if p['at']==i],people=[p[0] for p in NOON2 if p[6]==i]))
    rooms[-1]['door2']=dict(center=4392,x=4378,w=28,h=54,foot=g(4392)); rooms[0]['exits']=[]
    if rooms[1]['id']=='pu': rooms[1]['door2']=dict(center=3556,x=3542,w=28,h=DOOR_H,foot=LOW)
    ROOM=[r['id'] for r in rooms]; HOUSED={('通风井口','老窑井脚'):'yao'}
    lines=[dict(id=f"{p['a']}~{p['b']}",kind=p['kind'],cn=CN[p['kind']],start=r1(p['pts'][0]),end=r1(p['pts'][-1]),points=[r1(q) for q in p['pts']],room=HOUSED.get((p['a'],p['b']))) for p in ps]
    for r in rooms:
        for n,f in enumerate(r['floors']):
            pt=f.get('points') or [[f['x0'],f['y']],[f['x1'],f['y']]]; lines.append(dict(id=f"{r['name']}{'一二'[n]}楼",kind='walk',cn='地面',start=pt[0],end=pt[-1],points=pt,room=r['id']))
        for l in r['ladders']:
            if r['id']!='yao': lines.append(dict(id=r['name']+l['name'],kind='ladder',cn='梯子',start=[l['x'],l['top']],end=[l['x'],l['bottom']],points=[[l['x'],l['top']],[l['x'],l['bottom']]],room=r['id']))
    L0=[BX,BY]
    return {"_说明":["陶瓦镇除了「槐树下」的部分，晌午。写法和 槐树下.json 一样，键的意思看那一份的 _说明。",
      "坐标全是世界坐标：整个镇子 6000×1400，左上角 (0,0)。槐树下.json 里的坐标加上 (1960,460) 就是世界坐标。",
      "blocks 按 cloud_steam/docs/大地图_边走边加载.md 切：at 是相对「槐树下」左上角的位置，每块都不超过 2048×1080；paths / props / people / rooms 写明归哪一块，块里的坐标 = 世界坐标减 rect 的左上角。跨块的路都在块边 12 像素以内断开，左右能自动接；上下那一处写在 bridges。",
      "falls：敞着的崖边（也写在 open_ends 里），走出去落到「槐树下」的那个地方，不立墙。",
      "jumps 里 cross=true 的是两条线打叉的地方，高差只有四五像素：平时一直沿着脚下那条走，跳一下换到上面，按 ↓ 换到下面。",
      "to_draw：等美术补的地方，现在用色块盖着；不能变，也拿不走。空的就是都补好了。",
      "joins：八个接头，名字和 槐树下.json 里的点一样，坐标也一样。接上以后，槐树下 exits 里那八处的墙拆掉。",
      "exits：通往别的大区。side = 左 / 右 是走到头出去；往里 是站在那儿按 ↑。那边没做好以前先立墙，往里的先不给提示。",
      "凉了的窑：从窑口按 ↑ 进，里面一路上坡，另一头从 door2 出来。它和外面的坡是同一条地面，进去以后只是窑身淡掉。通风井只有在窑里才有。",
      "装车台上的东西 cargo 写着要去哪：以后做「扮成货被捎走」用，现在先当普通东西。",
      "坑壁的台阶约 62 度，比地面能走的 74 度缓；如果章鱼爬着难看，改成梯子，上下两头的点不变。",
      "layers 和 槐树下 相同，尺寸换成 6000×1400；front 要按 1.25 倍加宽。"],
     "size":[W,H_],"huaishu_offset":L0,"spawn":"飞船","wall_h":90,"nodes":{k:r1(v) for k,v in NODES2.items()},"paths":[dict(dict(a=p['a'],b=p['b'],kind=p['kind'],points=[r1(q) for q in p['pts']]),**({'house':HOUSED[(p['a'],p['b'])]} if (p['a'],p['b']) in HOUSED else {})) for p in ps],
     "open_ends":OPEN2,"joins":[dict(name=n,world=r1(NODES[n]),huaishu=[round(NODES[n][0]-BX,1),round(NODES[n][1]-BY,1)]) for n in JOINS],
     "blocks":blocks(ps),"bridges":[dict(a='sand_huaishu/晒场台阶口',b='sand_shaichang/晒场口',kind='stairs')],"layers":HS.build()['layers'],"rooms":rooms,"lines":lines,"jumps":[dict(j,cross=True) if j['gap']==0 and j['rise']<6 else j for j in HS.jumps(lines)],
     "falls":[dict(a=a,b='sand_huaishu/'+b) for a,b in FALLS2],"to_draw":[dict(id=d['id'],block='sand_shaichang',**{'from':r1(NODES2[d['from_']]),'to':r1(NODES2[d['to']])},note=d['note']) for d in FIX2],
     "props":[dict(id=p['id'],kind=p['kind'],left=round(p['x']-p['w']/2,1),top=round(p['y']-p['h'],1),inside=p['at'] in ROOM,mimic=True,fade_with=front2(p['x'],p['w'],p['at']),x=p['x'],foot=round(p['y'],1),w=p['w'],h=p['h'],at=p['at'],carry=p['move'],front_of=front2(p['x'],p['w'],p['at']),**({'cargo':CARGO_TO[p['id']]} if p['id'] in CARGO_TO else {})) for p in PROPS2],
     "people":[dict(name=n,inside=w in ROOM,fade_with=front2(x,20,w),sprite=s,pose=a,x=x,foot=round(y,1),facing=f,at=w,doing=t,front_of=front2(x,20,w)) for n,s,a,x,y,f,w,t in NOON2],
     "guards":GUARDS2,"police":police(),"exits":[dict(at=a,to=b,road=r,side=s,open=False) for a,b,r,s in EXITS2]}
H_=Z.H; CARGO_TO={'装车台的瓦垛':'戏坑 后台','装车台的罐一':'盐湖 盐砖屋','装车台的罐二':'盐湖 盐砖屋','装车台的罐三':'盐湖 盐砖屋','装车台的盐袋':'大石头 奶酪窖','装车台的面袋':'陶瓦镇 面铺'}
def test(D):
    bad=[]; h=json.load(open(HERE+'/槐树下.json')); O=lambda p:[round(p[0]+BX,1),round(p[1]+BY,1)]
    for j in D['joins']:
        if O(h['nodes'][j['name']])!=j['world'] or D['nodes'][j['name']]!=j['world']: bad.append('接头对不上 '+j['name'])
    bad+=['崖边没敞开或落点不对 '+f['a'] for f in D['falls'] if f['a'] not in D['open_ends'] or f['b'].split('/')[1] not in {r['name']+'门口' for r in h['rooms']}]
    if BLOCKS[2][2][1]+BLOCKS[2][2][3]!=BY: bad.append('晒场没贴着槐树下的顶')
    if sum(j.get('cross',False) for j in D['jumps'])!=6: bad.append('打叉的地方不是六处')
    ps=[dict(p,points=[O(q) for q in p['points']],own=0) for p in h['paths']]+[dict(p,own=1) for p in D['paths']]
    ps+=[dict(a='拉坯铺地面',b='下街东口*',kind='walk',points=[[2700,LOW],[2800,LOW]],own=0,room=1)]
    F=[p for p in ps if p['kind']!='ladder']; n=len(F); nm=lambda i:F[i]['a']+'~'+F[i]['b']
    def ys(p,x): return [a[1]+(b[1]-a[1])*(x-a[0])/((b[0]-a[0]) or 1) for a,b in zip(p['points'],p['points'][1:]) if min(a[0],b[0])<=x<=max(a[0],b[0])]
    E={i:{} for i in range(n)}; op=set(D['open_ends'])|set(h['open_ends'])
    for i,p in enumerate(F):
        X=[q[0] for q in p['points']]; lo,hi=min(X),max(X); ends={q[0]:k for k,q in((p['a'],p['points'][0]),(p['b'],p['points'][-1]))}
        for j,t in enumerate(F):
            if i==j: continue
            if {p['a'],p['b']}&{t['a'],t['b']}: E[i][j]=0; continue
            Y=[q[0] for q in t['points']]
            if min(Y)>hi+44 or max(Y)<lo-44: continue
            best=None
            for x in range(int(lo),int(hi)+1,4):
                for dx in range(-44,45,4):
                    for y0 in ys(p,x):
                        for y1 in ys(t,x+dx):
                            r=y0-y1; end=(x-lo<5 and dx<0 and ends.get(lo) in op) or (hi-x<5 and dx>0 and ends.get(hi) in op)
                            if (0<=r<=STEP_MAX) or (r<0 and ((dx==0 and p['kind']=='platform') or end)): best=r if best is None or abs(r)<abs(best) else best
            if best is not None: E[i][j]=round(best,1)
    for p in ps:
        if p['kind']=='ladder':
            A=[i for i in range(n) if p['a'] in(F[i]['a'],F[i]['b'])]; B=[i for i in range(n) if p['b'] in(F[i]['a'],F[i]['b'])]
            if not A or not B: bad.append('梯子一头没地 '+p['a']+' '+p['b'])
            for i in A:
                for j in B: E[i][j]=E[j][i]=0
    def reach(s,rev=False):
        S={s}; q=[s]
        while q:
            u=q.pop()
            for v in range(n):
                if v not in S and ((u in E[v]) if rev else (v in E[u])): S.add(v); q.append(v)
        return S
    s=next(i for i in range(n) if F[i]['a']=='西边'); a,b=reach(s),reach(s,True); bad+=['到不了 '+nm(i) for i in range(n) if i not in a and not F[i].get('room')]+['回不来 '+nm(i) for i in range(n) if i not in b and not F[i].get('room')]
    print('要跳的（自己这一份里）',[(j['from'],j['to'],j['rise'],j['gap']) for j in D['jumps']])
    for p in D['paths']:
        for u,v in zip(p['points'],p['points'][1:]):
            an=math_deg(u,v)
            if p['kind']!='ladder' and an>66: bad.append(f"太陡 {p['a']} {u}{v} {an:.0f}")
    R={r['id']:r for r in D['rooms']}; P=D['props']
    for i,p in enumerate(P):
        if p['w']>128 or p['h']>120 or p['w']<16: bad.append('大小 '+p['id'])
        if p['at'] in R:
            r=R[p['at']]
            if p['left']<r['left']+4 or p['left']+p['w']>r['right']-4: bad.append('碰墙 '+p['id'])
        elif min([abs(y-p['foot']) for f in F for y in ys(f,p['x'])]+[99])>2.5: bad.append('悬空 '+p['id'])
        for q in P[i+1:]:
            if q['at']==p['at'] and abs(q['foot']-p['foot'])<30 and abs(q['x']-p['x'])-(p['w']+q['w'])/2<4: bad.append(f"挨着 {p['id']} {q['id']}")
    W2=h['props']; bad+=['和槐树下同名 '+p['id'] for p in P if p['id'] in {q['id'] for q in W2}]
    print('有问题：',bad or '没有'); return bad
def math_deg(u,v): import math; return math.degrees(math.atan2(abs(u[1]-v[1]),abs(u[0]-v[0])))
if __name__=='__main__':
    D=build(); test(D); s=json.dumps(D,ensure_ascii=False,indent=1); s=re.sub(r'\[\s+(-?[\d.]+),\s+(-?[\d.]+)\s+\]',r'[\1, \2]',s); open(HERE+'/陶瓦镇其余部分.json','w').write(s); json.loads(s); print(len(D['nodes']),'个点',len(D['paths']),'段路',len(D['props']),'件东西',len(D['rooms']),'间屋',len(D['people']),'个人')
