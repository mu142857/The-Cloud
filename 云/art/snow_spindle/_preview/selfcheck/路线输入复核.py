"""Icevein physical-input graph. Reads project data only. Invoke in project root with AI Oscar Python -B."""
from itertools import product
from collections import deque,Counter
from functools import lru_cache
from pathlib import Path
from math import hypot
import json,hashlib,re
ROOT=Path(__file__).resolve().parents[4]; AREAS=['spindle','orefold','fan','heat','power','waste']
D={n:json.loads((ROOT/'art'/('snow_'+n)/'walk.json').read_text()) for n in AREAS}
FB=json.loads((ROOT/'art/fungal_bellworks/walk.json').read_text())
flags=['pass','badge','poweroff','fanoff','coldheat','strike']
def has(m,k):return bool(m&(1<<flags.index(k)))
def req(k,m):
 if k in ('','always'):return True
 if k=='scanned':return has(m,'pass') or has(m,'poweroff')
 if k=='lift':return has(m,'pass') and not has(m,'poweroff')
 if k=='work':return has(m,'pass') or has(m,'badge') or has(m,'poweroff')
 return has(m,k)
def norm(u,v):r=hypot(u,v);return (u/r,v/r) if r>0 else (0.,0.)
def subt(p,q):return norm(p[0]-q[0],p[1]-q[1])
def dot(p,q):return p[0]*q[0]+p[1]*q[1]
DIR={k:norm(x,y) for k,x,y in [('←',-1,0),('→',1,0),('↑',0,-1),('↓',0,1),('↖',-1,-1),('↗',1,-1),('↙',-1,1),('↘',1,1)]}
@lru_cache(None)
def edges(a,n,m):
 d=D[a];c=[]
 for e in d['paths']:
  if not req(e.get('requires',''),m) or n not in [e['a'],e['b']]:continue
  rev=n==e['b']
  if rev and e.get('oneway'):continue
  ps=e.get('points',[]).copy()
  if not ps or ps[0]!=d['nodes'][e['a']]:ps.insert(0,d['nodes'][e['a']])
  if ps[-1]!=d['nodes'][e['b']]:ps.append(d['nodes'][e['b']])
  if rev:ps=ps[::-1]
  dest=e['a' if rev else 'b'];c.append((dest,subt(ps[-1],ps[0]),subt(ps[1],ps[0]),e))
 selected={}
 for key,dd in DIR.items():
  best=.23;choice=None
  for dest,h,t,e in c:
   score=max(dot(dd,h),dot(dd,t)*.96)
   if score>best:best=score;choice=dest,h,t,e
  if choice:
   dest,h,t,e=choice;axis=dot(dd,h)
   if abs(axis)<.15:axis=dot(dd,t)
   # If starting direction indicates the opposite winding, can hold actual direction once selected.
   if axis>.14:selected.setdefault(dest,(key,e))
 return selected
def children(st,toggles,areas,banned):
 a,n,m=st
 if a not in D:return
 for v,(key,e) in edges(a,n,m).items():
  if e.get('kind') in banned:continue
  yield (a,v,m),key
 door=None
 for d in D[a].get('doors',[]):
  if d['at']==n and req(d.get('requires',''),m):
   door=d;break
 if door:
  to=door['to'].removeprefix('snow_');v=door['entry']
  if ('door' not in banned and ('exit',a,n) not in banned and to in areas):yield (to,v,m),'E'
 for q in D[a].get('actions',[]):
  if q['at']==n:
   k=q['flag']
   if k in toggles:
    m2=m|(1<<flags.index(k)) if k in ('pass','badge') else m^(1<<flags.index(k))
    yield (a,n,m2),'Q/'+k
   break
def bfs(start,goal,allow=(),areas=AREAS,banned=()):
 q=deque([start]);prev={start:None}
 while q:
  st=q.popleft()
  if goal(st):break
  for s,cmd in children(st,allow,areas,banned):
   if s not in prev:prev[s]=(st,cmd);q.append(s)
 else:return [],prev
 path=[]
 while prev[st]:
  old,cmd=prev[st];path.append((st,cmd));st=old
 return [(st,'起点')]+path[::-1],prev
def tests():
 o=[];err=[]
 def add(x):o.append(x)
 add('# 冰脉城六区 · 带状态输入图复核')
 for n in AREAS:
  b=ROOT/'art'/('snow_'+n)/'walk.json';add(f'- snow_{n} {len(D[n]["nodes"])} 节点，{len(D[n]["paths"])} 条折线 · {hashlib.md5(b.read_bytes()).hexdigest()[:12]}')
 runtime=ROOT/'scripts/snow_spindle_test.gd';used=runtime if runtime.exists() else ROOT/'scripts/fungal_bellworks_test.gd'
 add(f'\n按 {used.name} 的 allowed、choose、trigger 重建八向按键；分岔按键以标准方向或两键对角输入，状态用 SceneTree 的六个布尔标志。此检查不代替 Godot 进程加载。')
 def check(name,ok,facts):
  add(f'- {"通过" if ok else "问题"} {name}。{facts}')
  if not ok:err.append(name)
 add('\n## 输入图与出口')
 links=[];invalid=[]
 for a,d in D.items():
  for door in d['doors']:
   dest=door['to'].removeprefix('snow_');nb=D.get(dest,FB if dest=='fungal_bellworks' else None)
   if door['at'] not in d['nodes'] or not nb or door['entry'] not in nb['nodes']:invalid.append((a,door))
   if nb:
    reverse=any(q['at']==door['entry'] and q['to']=='snow_'+a and q['entry']==door['at'] for q in nb.get('doors',[]))
    if reverse==bool(door.get('oneway',False)):invalid.append((a,'reciprocity',door))
   links.append((a,door))
 check('门和落脚节点存在，双向与单向配置一致',not invalid,f'{len(links)} 个有方向的出口，异常 {invalid}')
 blocked=set()
 for a in AREAS:
  for e in D[a]['paths']:
   for start,end in [(e['a'],e['b']),(e['b'],e['a'])]:
    if start==e['b'] and e.get('oneway'):continue
    allowedstates=[m for m in range(64) if req(e.get('requires',''),m)]
    if not any(end in edges(a,start,m) for m in allowedstates):blocked.add((a,start,end))
 check('每条预期方向至少有一种按键实际能启动',not blocked,str(sorted(blocked)))
 start=('spindle',D['spindle']['spawn'],0)
 _,allstates=bfs(start,lambda s:False,flags,AREAS+['fungal_bellworks'])
 targets=set((a,n) for a in D for n in D[a]['nodes']);seen=set((a,n) for a,n,m in allstates)
 check('从城市默认出生点能走到六区全部节点',not(targets-seen),f'{len(allstates)} 个可达状态，{len(targets)} 个本星节点；未达 {sorted(targets-seen)}')
 add('\n## 系统路径（逐键可启动的最短实路）')
 def path(name,a,n,b,v,allow=(),areas=AREAS,mask=0,banned=(),need=()):
  seq,_=bfs((a,n,mask),lambda s:s[0:2]==(b,v) and all(has(s[2],k) for k in need),allow,areas,banned)
  fmt=' → '.join(f'{r[0]}.{r[1]}{("/"+cmd) if cmd.startswith("Q") else ""}' for r,cmd in seq)
  check(name,bool(seq),fmt or '无路')
 path('免票冷层至中层公共折返梯','spindle','cold','spindle','plaza',areas=['spindle'],banned=['ladder','lift'])
 path('西风道由黑市进公园，再到高管区','spindle','market','spindle','exec',areas=['spindle'],banned=['stairs','lift'])
 for a in ('wash','canteen'):
  path(a+' 的单向下滑','spindle',a,'waste','chute')
 path('排气单向回发射场','waste','vent','spindle','launch')
 path('旧矿口单向到矿脉深处','spindle','adit','orefold','deep')
 path('压罐单向去真菌星','waste','can','fungal_bellworks','start',areas=AREAS+['fungal_bellworks'])
 path('浴场经供热分流到维修梯、电站总闸','spindle','bath','power','master',allow=['coldheat','poweroff'],need=['coldheat','poweroff'])
 # Badge is documented as its own method. Exclude the named alternatives, then route to the public side of the work gate.
 indirect=[('exit','spindle','wash'),('exit','spindle','canteen'),('exit','spindle','adit'),('exit','snow_fan','outside'),'ladder','lift']
 path('宿舍借牌，独立到达换班口正面','spindle','dorm','orefold','gate',allow=['badge'],areas=['spindle','orefold'],need=['badge'],banned=indirect)
 ab,s0=bfs(('spindle','dorm',0),lambda s:s[:2]==('orefold','gate'),(),['orefold','spindle'],indirect)
 check('无牌不能走借牌独立通路',not ab,'同样排除风道、垃圾滑道、地表旧矿、电梯和经维修梯倒灌矿区')
 path('由换班门前带借牌进入站台','orefold','gate','orefold','track',mask=2,areas=['orefold'],banned=['ladder'])
 for n,m in [('无证有电',0),('有证有电',1),('有证停电',5),('无证停电',4)]:
  scanned='warmgate' in edges('spindle','scangate',m);lift='warmlift' in edges('spindle','midlift',m)
  check(n+'实际输入',scanned==req('scanned',m) and lift==req('lift',m),f'扫描阶梯 {scanned}，电梯 {lift}')
 path('热站维修梯至发电站，再到矿车','heat','ladder','orefold','cart',areas=['heat','power','orefold'])
 on='wheel' in edges('fan','bridge',0);off='wheel' in edges('fan','bridge',8);check('风扇叶后的路必须手动停机',not on and off,f'开机通行 {on}，停机通行 {off}')
 path('经风扇开关从地面入城','spindle','vent','spindle','cold',allow=['fanoff'],areas=['spindle','fan'],need=['fanoff'],banned=['stairs','lift'])
 path('从广场取得通行证进入暖层','spindle','plaza','spindle','warmgate',allow=['pass'],areas=['spindle'],banned=['ladder','lift'],need=['pass'])
 path('断电后通过扫描门','spindle','scangate','spindle','warmgate',mask=4,areas=['spindle'],banned=['ladder','lift'])
 check('扫码和轿厢的权限分离',[req('scanned',m) for m in [0,1,4,5]]==[False,True,True,True] and [req('lift',m) for m in [0,1,4,5]]==[False,True,False,False],'裸身／有证／断电／有证断电，扫描门依次关开开开，电梯依次关开关关')
 check('职工门支持借牌、通行证和停电放行',all(('track' in edges('orefold','gate',m))==val for m,val in [(0,False),(2,True),(1,True),(4,True)]),'orefold.gate → track')
 check('两条垃圾滑道、排气、旧矿、跨星均没有反向门',all(x[1].get('oneway') for x in links if (x[0],x[1]['at']) in [('spindle','wash'),('spindle','canteen'),('spindle','adit'),('waste','vent'),('waste','can')]),'禁止直接反穿同一扇门；平台和检修梯仍可绕回')
 add('\n## 运行场景及状态反馈')
 for n in AREAS:
  g=ROOT/'scripts'/('snow_'+n+'_test.gd');t=ROOT/'scenes'/('snow_'+n+'_test.tscn')
  add(f'- snow_{n} · gd={g.is_file()} tscn={t.is_file()} · 可视反馈 {[(fx["kind"]) for fx in D[n].get("effects",[])]}')
 add('\n## 限制\n借牌和领证按现有 actions 直接获得。美术事件、NPC 对话与动态表现没有通过这次离线图算法测试。')
 print('\n'.join(o));return err
if __name__=='__main__':tests()
