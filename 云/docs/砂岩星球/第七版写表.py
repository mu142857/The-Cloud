# 把 第七版.py 写成 房间表.json（给脚本读）和 房间表.md（给人看）。 python3 -B 第七版.py 写
import json,os,importlib
V=importlib.import_module('第七版'); HERE=os.path.dirname(os.path.abspath(__file__)); ROOM=V.ROOM
NUM={r:i+1 for i,r in enumerate([x for x in ROOM if x!='gj'])}
def scr(v): return round(v['rect'][2]/480,1),round(v['rect'][3]/270,1)
SIDE=lambda v,d: '往里' if d[3]=='里' else '左边' if d[1]==0 else '右边' if d[1]==v['rect'][2] else '顶上' if d[2]==0 else '脚下'
def links():
    o={}
    for a,b,k,see in V.LINK: o[a]=(b,k,see); o[b]=(a,k,see)
    return o
def write(r):
    bad,E,D0,D1,res,steps=r; L=links(); lk=lambda g:V.LK.get(g,V.LK.get(L[g][0])); nm=lambda r:ROOM[r]['name']
    out=dict(_说明=['砂岩星球第七版，第七版.py 写出来的，别手改。坐标单位是像素。',
     'rect = [左, 上, 宽, 高]，整颗星球一张平面，和 陶瓦镇其余部分.json、集市.json 是同一套坐标；cloud_steam/data/maps/sand.json 里的坐标 = 这里减 (1960, 460)。暗渠现在单独一圈，搬进这张平面就是 at (640, -1960)；不搬也行，凉沟跟着它放在同一圈，两边只差菜筐那一处要写 roads。',
     'places、roads、doors 里的 x y 都是这间房自己的，左上角是 0,0。这是路怎么走的骨架：落脚的板子、跳多远，搭那一间之前还要细排一遍。',
     'doors.side：左边 / 右边 / 顶上 / 脚下 / 往里（按 ↑）。doors.shortcut 是堵住的捷径的号码，没写就是一开始就开着。',
     '已搭好的三间，places 和 roads 只是示意，准的在各自的 json 里。'],wrap=V.WRAP,rooms=[],shortcuts=[],links=[],rings=[],when=[dict(name=a,what=c) for a,b,c in V.WHEN],oneway=[dict(name=a,where=b,note=c) for a,b,c in V.ONEWAY])
    for i,v in ROOM.items():
        w,h=scr(v); out['rooms'].append(dict(id=i,no=NUM.get(i),name=v['name'],zone=v['zone'],kind=v['kind'],status=v['st'],rect=list(v['rect']),screens=[w,h],why=v['why'],different=v['diff'],
          places=[dict(id=k,name=p[0],x=p[1],y=p[2]) for k,p in v['P'].items()],
          roads=[dict(a=e[0],b=e[1],name=e[2],kind=e[3],points=[list(p) for p in V.line(i,e)],**({'shortcut':V.LK[f'{i}:{e[0]}-{e[1]}']+1} if f'{i}:{e[0]}-{e[1]}' in V.LK else {})) for e in v['E'] or []],
          ground=[list(p) for p in v['top']] if v.get('top') else None,
          doors=[dict(id=g,side=SIDE(v,d),x=d[1],y=d[2],from_place=d[0],kind=d[3],points=[list(p) for p in V.dline(i,g)],to=L[f'{i}.{g}'][0],see=L[f'{i}.{g}'][2],**({'shortcut':lk(f'{i}.{g}')+1} if lk(f'{i}.{g}') is not None else {})) for g,d in v['D'].items()],
          small=[dict(name=n,x=x,y=y,kind=k,inside=t) for n,x,y,k,t in v['small']],foot_y=V.FOOT[i],foot_note=V.FOOTNOTE.get(i),police=v['cop'],mimic=v['mimic'],when=v['when']))
    for k,l in enumerate(V.LOCK):
        q=res[k]; out['shortcuts'].append(dict(no=k+1,name=l[0],kind=l[1],at=l[2],seen_from=l[3],open_from=l[4],why=l[5],how=l[6],seconds_before=None if q['first'] is None or q['first']>1e8 else round(q['first']),seconds_after=round(q['now']),seconds_without_it=round(q['last'])))
    out['links']=[dict(a=a,b=b,kind=k,see=s) for a,b,k,s in V.LINK]; out['rings']=[dict(name=n,what=w,doors=d,seconds=round(V.ring_len(E,d))) for n,w,d in V.RING]
    dump(out,HERE+'/房间表.json')
    m=['# 房间表（第七版）','','`第七版.py` 写出来的，别手改。同样的内容、加上每条路的坐标，在 [`房间表.json`](房间表.json)。图是 [总房间图](第七版_总房间图.png)。','',
       '- 大小按屏算，一屏 480×270。','- 「往里」是按 ↑ 走的口。红字号码是堵住的捷径，看最下面那张表。','- 「脚底 y」是章鱼的脚在屏幕上的高度：开阔的 224，街上和地下 203。游戏里现在只有 203 一档（`main.gd` 的 `FOOT_ON_SCREEN`），要改成跟着房间走，换房间时慢慢移过去。','- 除了「已搭好」的，人、警察、小房间里的东西全是建议。','','## 一眼看全','','| 号 | 房间 | 宽×高（屏） | 通到 | 堵住的捷径 | 小房间 | 脚底 y | 警察 | |','|---|---|---|---|---|---|---|---|---|']
    for i,v in ROOM.items():
        w,h=scr(v); ds=[(g,L[f'{i}.{g}'][0].split('.')[0],lk(f'{i}.{g}')) for g in v['D']]; opened=list(dict.fromkeys(nm(r) for g,r,k in ds if k is None)); shut=sorted({k+1 for g,r,k in ds if k is not None}|{k+1 for x,k in V.LK.items() if x.startswith(i+':')})
        m.append(f"| {NUM.get(i,'—')} | {v['name']} | {w}×{h} | {'、'.join(opened) or '一开始都堵着'} | {'、'.join(map(str,shut)) or '—'} | {len(v['small'])} | {V.FOOT[i]} | {'有' if v['cop'][0] in '123456早傍' else '没有'} | {'已搭好' if v['st']==V.有 else '新'} |")
    m+=['','## 每一间','']
    for i,v in ROOM.items():
        w,h=scr(v); m+=[f"### {str(NUM[i])+' ' if i in NUM else ''}{v['name']}　{w}×{h} 屏　{v['st']}",'',f"**来这儿干什么：** {v['why']}。　**和别处不同：** {v['diff']}。",'','| 口子 | 在哪 | 通到 | 隔着看见、听见什么 |','|---|---|---|---|']
        for g,d in v['D'].items():
            o,k,see=L[f'{i}.{g}']; n=lk(f'{i}.{g}'); s=SIDE(v,d); pos=f"{s}，{'离顶' if s in('左边','右边') else '离左边'} {(d[2]/270 if s in('左边','右边') else d[1]/480):.1f} 屏"
            m.append(f"| {v['P'][d[0]][0]} | {pos} | {nm(o.split('.')[0])}·{ROOM[o.split('.')[0]]['P'][ROOM[o.split('.')[0]]['D'][o.split('.')[1]][0]][0]}{f'　**堵着 {n+1}**' if n is not None else ''}{'　只能单向' if '单向' in(d[3],ROOM[o.split('.')[0]]['D'][o.split('.')[1]][3]) else ''} | {see} |")
        m+=['','小房间：','']+[f"- **{n}**（{k}）：{t}" for n,x,y,k,t in v['small']]+['',f"警察：{v['cop']}。　能变：{v['mimic']}。　一天：{v['when']}。",'',f"脚底：屏幕 y {V.FOOT[i]}。{V.FOOTNOTE[i]+'。' if i in V.FOOTNOTE else ''}",'']
    m+=['## 堵住的捷径','','「没通时」是玩家刚看见它的时候，绕到对面要跑多久；括号里是别的捷径都通了以后还要绕多久。','','| 号 | 堵着什么 | 先从哪儿看见，为什么过不去 | 从哪边、怎么弄通 | 没通时 → 通了以后 |','|---|---|---|---|---|']
    for k,l in enumerate(V.LOCK):
        q=out['shortcuts'][k]; m.append(f"| {k+1} | {l[0]} | **{nm(l[3])}**：{l[5]} | **{nm(l[4])}**：{l[6]} | {q['seconds_before'] or '过不去'} 秒 → {q['seconds_after']} 秒（{q['seconds_without_it']}） |")
    m+=['','## 看时候才开的','']+[f'- **{a}**：{c}。' for a,b,c in V.WHEN]+['','## 只能单向走的','']+[f'- **{a}**：{b}，{c}。' for a,b,c in V.ONEWAY]+['']
    # 设计稿：正文在 第七版设计稿.md，两张表从这儿填进去
    t=open(HERE+'/第七版设计稿.md').read(); one=lambda x:x.replace('|','/')
    A=['| 号 | 房间 | 几屏 | 来这儿干什么 | 和别处不同 |','|---|---|---|---|---|']+[f"| {NUM[i]} | {v['name']}{'（已搭好）' if v['st']==V.有 else ''} | {scr(v)[0]}×{scr(v)[1]} | {one(v['why'])} | {one(v['diff'])} |" for i,v in ROOM.items() if i in NUM]
    B=['| 号 | 堵着什么 | 从哪间看见 | 从哪边、怎么弄通 | 省多少 |','|---|---|---|---|---|']+[f"| {q['no']} | {q['name']} | {nm(q['seen_from'])} | **{nm(q['open_from'])}**：{one(q['how'])} | {q['seconds_before'] or '过不去'} → {q['seconds_after']} |" for q in out['shortcuts']]
    for k,x in(('{{房间}}','\n'.join(A)),('{{锁}}','\n'.join(B)),('{{锁数}}',str(len(V.LOCK))),('{{堵法}}',str(len({l[1] for l in V.LOCK}))),('{{老井}}',next(f"{q['seconds_before']} 秒变成 {q['seconds_after']} 秒" for q in out['shortcuts'] if q['no']==36))): assert k in t; t=t.replace(k,x)
    open(HERE+'/../砂岩星球_设计.md','w').write(t)
    open(HERE+'/房间表.md','w').write('\n'.join(m)); print('写好了 房间表.json 房间表.md')
def dump(o,f):                                  # 短的列在一行，好看
    import re; s=json.dumps(o,ensure_ascii=False,indent=1); s=re.sub(r'\[\s+(-?[\d.]+(?:,\s+-?[\d.]+)*)\s+\]',lambda m:'['+re.sub(r'\s+',' ',m[1])+']',s); s=re.sub(r'\[\s+(\[[-\d., ]+\](?:,\s+\[[-\d., ]+\])*)\s+\]',lambda m:'['+re.sub(r'\s+',' ',m[1])+']',s); open(f,'w').write(s)
