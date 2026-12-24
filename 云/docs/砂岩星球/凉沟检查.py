# python3 -B 凉沟检查.py：拿 cloud_steam/scripts/player.gd 里的真数，一帧一帧算跳和落；算镜头看得见哪些地方、每段多少秒。只读 cloud_steam。
import re,os,heapq,math,sys
sys.dont_write_bytecode=True
import 凉沟布局 as K
from 布局 import at_
A=K.A; HERE=K.os.path.dirname(os.path.abspath(__file__)); SRC=open(HERE+'/../../../cloud_steam/scripts/player.gd').read(); MAIN=open(HERE+'/../../../cloud_steam/scripts/main.gd').read()
c=lambda n: float(re.search(rf'const {n} := ([\d.]+)',SRC).group(1))
RUN,FAST,ACC,JV,GR,MF,CL,LIFT=[c(n) for n in('RUN_SPEED','FAST','ACCEL_TIME','JUMP_V','GRAVITY','MAX_FALL','CLIMB_SPEED','LIFT_SPEED')]
FOOT=tuple(float(v) for v in re.search(r'FOOT_ON_SCREEN := Vector2\((\d+), (\d+)\)',MAIN).groups()); DT=1/60; HALF=5
if not hasattr(A,'D'): A.build(K.notes)
def fly(vx,vy,n=400):                         # 离地以后每帧的 (dx, dy)
    x=y=0; out=[(0,0,0)]
    for _ in range(n): vy=min(vy+GR*DT,MF); x+=vx*DT; y+=vy*DT; out.append((x,y,vy))
    return out
UP=-min(p[1] for p in fly(0,-JV)); WALKS=[p for p in A.P if p['kind'] not in('ladder','lift')]; LAD=[p for p in A.P if p['kind']=='ladder']
deg={}
for p in WALKS: deg[p['a']]=deg.get(p['a'],0)+1; deg[p['b']]=deg.get(p['b'],0)+1
WALL=[]                                       # area.gd：只连着一条路的头，外侧 6 像素立墙，高 wall_h
for p in WALKS:
    for n,Q in((p['a'],p['pts']),(p['b'],p['pts'][::-1])):
        if deg[n]==1 and n not in A.D['open_ends']: d=1 if Q[0][0]>Q[1][0] else -1; WALL.append((Q[0][0]+6*d,Q[0][1]-A.D['wall_h'],Q[0][1]+4))
def lands(x,y,vx,vy):                          # 从 (x,y) 飞出去，最先落在哪条路上
    F=fly(vx,vy); off=0
    for (a,b,_),(c_,d,v) in zip(F,F[1:]):
        a+=off; c_+=off
        for wx,t,u in WALL:                     # 碰墙：身子 10 宽 40 高
            if y+d>t and y+d-40<u and (x+a+HALF<=wx<x+c_+HALF or x+a-HALF>=wx>x+c_-HALF): off+=a-c_; c_=a
        if v<=0: continue
        best=None
        for p in WALKS:
            for px in(x+c_-HALF,x+c_,x+c_+HALF):
                g=at_(p['pts'],px)
                if g is not None and y+b<=g+.6 and y+d>=g and (best is None or g<best[0]): best=(g,p,x+c_)
        if best and best[0]>y+1 or best and vy<0: return best
    return None
def check():
    bad=[]; print(f'跳：player.gd 起跳 {JV:.0f}、重力 {GR:.0f}，60 帧下实际最高 {UP:.1f} 像素'); worst=(99,'')
    for j in A.jumps:
        r,g=j['rise'],j['gap']; m=UP-r
        F=fly(RUN,-JV); far=max(x for x,y,v in F if y<=-r)+HALF*2-g if g else 99
        worst=min(worst,(m,j['to'])); 
        if m<4 or far<8: bad.append(f"跳不稳 {j['from']} → {j['to']} 高余 {m:.1f} 远余 {far:.0f}")
    print(f'  {len(A.jumps)} 处要跳，最高的一处离极限还差 {worst[0]:.1f} 像素（{worst[1]}）')
    deep={0:(0,''),-JV:(0,'')}
    for n in A.D['open_ends']:
        p=next(p for p in WALKS if n in(p['a'],p['b'])); x,y=A.N[n]; d=1 if x>=max(q[0] for q in p['pts'])-.1 else -1
        for sp in(RUN,RUN*FAST):
            for vy in(0,-JV):
                t=lands(x+d*HALF,y,d*sp,vy)
                if not t: bad.append(f'走出去没有地方接 {n} 速度{sp:.0f} {"跳" if vy else "走"}')
                elif not 1004<=t[2]<=2670: bad.append(f'落到墙外 {n} x{t[2]:.0f}')
                else: deep[vy]=max(deep[vy],(round(t[0]-y),n))
    print(f'  {len(A.D["open_ends"])} 处特意留的边，走出去、跑出去、跳出去都有地方接；走出去最多落 {deep[0]}，使劲跳出去最多落 {deep[-JV]}')
    L=sorted(((p['pts'][1][1]-p['pts'][0][1],p['a']+'~'+p['b']) for p in LAD),reverse=True); print(f'  {len(LAD)} 架梯子，最长 {L[0][0]:.0f} 像素（{L[0][1]}），爬 {L[0][0]/CL:.1f} 秒；中间 {L[len(L)//2][0]:.0f}')
    for a,n in L:
        if a>250: bad.append(f'梯子太长 {n} {a:.0f}')
    for p in LAD:
        if abs(p['pts'][0][0]-p['pts'][1][0])>1: bad.append('梯子不直 '+p['a'])
        x=p['pts'][0][0]                         # 爬的路上要是横着一层能走的，会从中间穿过去
        for q in WALKS:
            y=at_(q['pts'],x)
            if y is not None and p['pts'][0][1]+4<y<p['pts'][1][1]-4: bad.append(f"梯子 {p['a']} 中间穿过 {q['a']}~{q['b']}")
    top={}                                      # 头顶：脚下 46 高要站得直
    for p in WALKS:
        for q in WALKS:
            if p is q: continue
            for x in range(int(min(a[0] for a in p['pts'])),int(max(a[0] for a in p['pts']))+1,8):
                u,v=at_(p['pts'],x),at_(q['pts'],x)
                if u is not None and v is not None and q['kind']=='platform' and not q['a'].startswith('吊床') and 0<u-v<34 : bad.append(f"头顶太低 {p['a']}~{p['b']} 上面是 {q['a']}~{q['b']} 差{u-v:.0f}"); break
    return bad
def cam(x,y):
    q=next((c for c in A.extra['cameras'] if c['when'][0]<=x<=c['when'][0]+c['when'][2] and c['when'][1]<=y<=c['when'][1]+c['when'][3]),None); assert q,(x,y)
    a,b,w,h=q['box']; return min(max(x-FOOT[0],a),a+w-480),min(max(y-FOOT[1],b),b+h-270)
def stand():                                   # 人能到的地方：路、梯子、跳起来、菜筐
    for p in A.P:
        for (a,b),(c_,d) in zip(p['pts'],p['pts'][1:]):
            n=max(1,int(math.hypot(c_-a,d-b)//8))
            for k in range(n+1): x,y=a+(c_-a)*k/n,b+(d-b)*k/n; yield x,y; 
            if p['kind']!='ladder':
                for k in range(n+1): yield a+(c_-a)*k/n,b+(d-b)*k/n-UP
    for y in range(2262,3086,8): yield 2600,y
S=4
def seen():
    M=[bytearray(3600//S+1) for _ in range(3153//S+2)]; one=b'\1'*(480//S); done=set()
    for x,y in stand():
        cx,cy=cam(x,y); k=(int(cx)//S,int(cy)//S)
        if k in done: continue
        done.add(k)
        for r in range(k[1],min(k[1]+270//S+1,len(M))): M[r][k[0]:k[0]+480//S]=one
    return M
COLS=dict(甲=1000,乙=1427,丙=1853,丁=2280); ROWS=[round((3153-270)*i/11) for i in range(12)]
def cells(M):
    o={}
    for i,y in enumerate(ROWS):
        for c_,x in COLS.items(): o[f'{c_}{i+1}']=sum(sum(M[r][x//S:(x+480)//S]) for r in range(y//S,(y+270)//S))/((480//S)*(270//S))
    return o
def times():                                   # 点到点最快几秒：走、爬、落
    G={n:[] for n in A.N}
    for p in A.P:
        l=sum(math.dist(a,b) for a,b in zip(p['pts'],p['pts'][1:])); t=l/(CL if p['kind']=='ladder' else RUN); G[p['a']].append((p['b'],t)); G[p['b']].append((p['a'],t))
    P={p['a']+'~'+p['b']:p for p in A.P}
    for (i,j) in A.E:                           # 按 ↓ 落、跳：两条线最近的两头，加半秒
        for u in(P[i]['a'],P[i]['b']):
            for v in(P[j]['a'],P[j]['b']): d=abs(A.N[u][0]-A.N[v][0]); G[u].append((v,d/RUN+.7))
    def go(a):
        D={a:0}; h=[(0,a)]
        while h:
            t,u=heapq.heappop(h)
            if t>D[u]: continue
            for v,k in G[u]:
                if t+k<D.get(v,1e9): D[v]=t+k; heapq.heappush(h,(t+k,v))
        return D
    return go
if __name__=='__main__':
    bad=check(); M=seen(); C=cells(M); a=sum(sum(r[1000//S:2760//S]) for r in M)*S*S; b=sum(sum(r[:1000//S]) for r in M)*S*S
    print(f'镜头：沟里 1760×3153 看得见 {a/(1760*3153):.0%}，左边两条道 1000×1080 看得见 {b/1.08e6:.0%}'); rows=[i*S for i,r in enumerate(M) if any(r[1000//S:2760//S])]; print('  沟里看得见的高低',rows[0],'到',rows[-1]+S)
    print('  一格一格',{k:f'{v:.0%}' for k,v in C.items()})
    go=times(); D=go('上洞西'); print('从暗渠进来，几秒到',{k:round(D[k],1) for k in('上洞口','出口台尖','姥姥家东头','吊床西头','茶棚西头','葡萄桥','吊桥东头','泉眼','沟底','盆码头','筐口','瀑布底','绞盘')}); D=go('吊桥西头'); print('从最上头下来到码头',round(D['筐口'],1)); D=go('筐口'); print('从码头爬到最上头',round(min(D['吊桥西头'],D['吊桥东头']),1)); print('菜筐',round((3357-2262)/LIFT,1),'秒')
    print('有问题：',bad or '没有')
