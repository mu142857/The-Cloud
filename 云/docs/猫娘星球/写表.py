# 房间.py 查完以后写出 房间表.json、房间表.md、切块表.md。 python3 -B 房间.py 写
import json,os,collections
import 房间 as V
ROOM=V.ROOM
已,未='已开工','还没开'
# 每间一条任务：(状态, 第几批, 要画的大件, 依赖谁)。画的东西放 云/art/cat_planet/<代号>/，出图脚本放 云/tools/cat_planet/<代号>_*.py
TASK=dict(
 wj=(已,1,'一排猫窝房子（甜甜圈窝、拱顶窝）、逗猫棒路灯、扫项圈的拱门、签约厅和地上那个垂着合同的洞、鱼干铺；远处露出的炮口','人物线程的大小两种居民'),
 dp=(已,1,'比一屏还大的斜炮、炮膛和检查窗、控制台、上下两层走廊、传送带进炮膛的口、底舱','人物线程的宝宝和胶囊'),
 zx=(未,1,'摞成两层的纸箱屋、胶带封口、箱顶的晾毛台、老呼噜家（地板缝冒热气）、巷口；远处是窝街的绒布','窝街定下来的地面高度和配色'),
 ht=(未,1,'一口九屏深的竖井、从顶挂到底的一整卷合同、签字台、井腰的走廊、合同中段的小隔间、井底的盖章桌和堆在地上的下半截合同','窝街的签约厅（井口的样子）'),
 ng=(未,1,'只有一人高的暖气管、睡满人的弯头、阀门、往上往下的小猫门（共 6 个口）、拱门底下的偷听口','没有，可以马上开'),
 bz=(未,2,'秤和量耳朵的尺、装胶囊的机器手、传送带、吐发货单的机器、胶囊库；**流水线公共件也归这块：胶囊、传送带、保温小窝**','大炮线程定下来的胶囊样子'),
 hs=(未,2,'一排排保温小窝、暗灯、呼噜椅、奶瓶间、从顶上漏下来的砂堆、通暖管道的格栅','包装线的小窝和胶囊'),
 pd=(未,2,'一条往上的长传送带、排队的胶囊、「本月已发 / 合同还差」的大牌子、值班员的小桌','包装线的传送带；大炮的上膛口'),
 hb=(未,2,'大小两种更衣柜、打卡钟、休息室、从公寓掉下来的洗衣滑道口和那堆工作服、通大炮的大门','没有，可以马上开'),
 st=(未,3,'连成一片的窝顶、晒太阳的大个子（躺着的几种姿势）、鱼骨天线、晒垫子的棚','窝街的房子（窝顶是同一批房子的顶）'),
 pj=(未,3,'十一屏高的猫爬架：麻绳柱、绒布平台、吊床层、升降窝、墙里的小楼梯、大堂信箱墙、顶上的窝','没有，可以马上开'),
 pk=(未,3,'伸出地面的炮口和检修梯、硬地广场、观礼台、路障；发射时所有人捂耳朵的那一下','大炮的炮管粗细和角度'),
 tx=(未,3,'一片鱼骨天线、大碟子、控制小屋、滚着「还差多少只」的屏幕；往下看得见整个镇子','没有'),
 ms=(未,4,'猫砂丘、停着的飞船、铲子站、埋到一半的旧家具、往下的坑','没有'),
 sd=(未,4,'一层一层埋下来的旧东西、头顶漏下来的砂、旧项圈堆、往下的漏斗、通暖管道的管口','猫砂滩的坑口'),
 dm=(未,4,'软的毛坡、滚大了的毛球（能住人）、两层楼高的梳子、往纸箱巷放的绳梯','没有'),
 bh=(未,4,'一片猫薄荷、挂满项圈的桩子、落回来的空壳堆、一大一小的秋千、喷热气的格栅','没有'),
 pq=(未,4,'烧黑的直道、避风洞、滚着的空壳、通田里的两个口','大炮的东门'),
)
BATCH={1:'第一批：第一个环，加上大炮',2:'第二批：发货的流水线',3:'第三批：屋顶和高处',4:'第四批：野地'}
def side(v,d):
    w,h=v['rect'][2:]
    if d[1]==0: return f'左边，离顶 {d[2]/270:.1f} 屏'
    if d[1]==w: return f'右边，离顶 {d[2]/270:.1f} 屏'
    if d[2]==0: return f'顶上，离左边 {d[1]/480:.1f} 屏'
    return f'脚下，离左边 {d[1]/480:.1f} 屏'
def write(r):
    bad,E,D0,D1,res,steps,nbs=r; assert not bad,bad
    num={k:i+1 for i,k in enumerate(ROOM)}; other={}; see={}; lockof={}
    for a,b,k,s in V.LINK: other[a]=b; other[b]=a; see[a]=see[b]=s; lockof[a]=lockof[b]=V.LK.get(a,V.LK.get(b))
    J=dict(screen=[V.SW,V.SH],start=V.START,rooms=[],links=[dict(a=a,b=b,kind=k,see=s,lock=(V.LK.get(a,V.LK.get(b)) or 0)+1 if V.LK.get(a,V.LK.get(b)) is not None else None) for a,b,k,s in V.LINK],
           locks=[dict(n=i+1,name=l[0],how=l[1],at=l[2],seen=ROOM[l[3]]['name'],by=ROOM[l[4]]['name'],look=l[5],open=l[6],detour=round(res[i]['last']),after=round(res[i]['now'])) for i,l in enumerate(V.LOCK)],
           rings=[dict(name=n,why=w,doors=ds,secs=round(V.ring(E,ds))) for n,w,ds in V.RING],first=V.FIRST)
    for k,v in ROOM.items():
        J['rooms'].append(dict(n=num[k],id=k,name=v['name'],kind=v['kind'],rect=v['rect'],screens=[round(v['rect'][2]/480,1),round(v['rect'][3]/270,1)],ground=v.get('top'),underground=bool(v.get('cave')),
            places={p:dict(name=q[0],x=q[1],y=q[2]) for p,q in v['P'].items()},
            paths=[dict(a=e[0],b=e[1],name=e[2],kind=V.base(e[3]),small=V.small(e[3]),line=V.line(k,e)) for e in v['E']],
            doors={g:dict(place=d[0],x=d[1],y=d[2],kind=V.base(d[3]),small=V.small(d[3]),line=V.dline(k,g),to=other[f'{k}.{g}'],lock=None if lockof[f'{k}.{g}'] is None else lockof[f'{k}.{g}']+1) for g,d in v['D'].items()},
            small=[dict(name=s[0],x=s[1],y=s[2],kind=s[3],what=s[4]) for s in v['small']],why=v['why'],diff=v['diff'],guards=v['cop'],mimic=v['mimic'],when=v['when'],task=dict(state=TASK[k][0],batch=TASK[k][1],draw=TASK[k][2],needs=TASK[k][3])))
    json.dump(J,open(os.path.join(V.HERE,'房间表.json'),'w'),ensure_ascii=False,indent=1)
    lk=collections.defaultdict(list)
    for i,l in enumerate(V.LOCK):
        for x in {res[i]['a'].split('.')[0],res[i]['b'].split('.')[0]}: lk[x].append(i+1)
    o=['# 猫娘星球房间表（第一版）','','`房间.py` 写出来的，别手改。同样的内容加上每条路的坐标在 [`房间表.json`](房间表.json)。图是 [总房间图](总房间图.png)。','',
       '- 大小按屏算，一屏 480×270。口子的位置就是各块之间的接口，**画的时候不能挪**，要挪先改 `房间.py`。','- 「小」是小猫洞：只有小个子和章鱼钻得过。红字号码是堵住的捷径，看最下面那张表。','- 除了猫窝街区和地下的大炮是 Lyu 定的，房间、人、保安、小房间里的东西全是建议。','',
       '## 一眼看全','','| 号 | 房间 | 代号 | 哪一类 | 宽×高（屏） | 通到 | 堵住的捷径 | 小房间 | 保安 |','|---|---|---|---|---|---|---|---|---|']
    for k,v in ROOM.items(): o.append(f"| {num[k]} | {v['name']} | `{k}` | {v['kind']} | {v['rect'][2]/480:.1f}×{v['rect'][3]/270:.1f} | {'、'.join(ROOM[x]['name'] for x in ROOM if x in nbs['全通了'][k])} | {'、'.join(map(str,sorted(lk[k]))) or '—'} | {len(v['small'])} | {'没有' if v['cop'].startswith('没有') else '有'} |")
    o+=['','## 每一间']
    for k,v in ROOM.items():
        o+=['',f"### {num[k]} {v['name']}　{v['rect'][2]/480:.1f}×{v['rect'][3]/270:.1f} 屏　{v['kind']}",'',f"**来这儿干什么：** {v['why']}。　**和别处不同：** {v['diff']}。",'','| 口子 | 在哪 | 通到 | 隔着看见、听见什么 |','|---|---|---|---|']
        for g,d in v['D'].items():
            t=other[f'{k}.{g}']; tr,tg=t.split('.'); L=lockof[f'{k}.{g}']; kd=V.base(d[3]); kd2=V.base(ROOM[tr]['D'][tg][3])
            ex=('　**堵着 %d**'%(L+1) if L is not None else '')+('　小' if V.small(d[3]) else '')+('　只能出去' if kd=='单向' else '　只能进来' if kd2=='单向' else '')
            o.append(f"| {v['P'][d[0]][0]} | {side(v,d)} | {ROOM[tr]['name']}·{ROOM[tr]['P'][ROOM[tr]['D'][tg][0]][0]}{ex} | {see[f'{k}.{g}']} |")
        o+=['','**小房间：** '+'；'.join(f'{s[0]}（{s[4]}）' for s in v['small'])+'。','',f"**保安：** {v['cop']}。　**能变成什么躲起来：** {v['mimic']}。　**什么时候：** {v['when']}。"]
    o+=['','## 堵住的捷径','','都是本来就会有的东西，不用找钥匙：走到另一头，动一下就开了。「省多少」是别的捷径都通了以后，这一条不通要绕的秒数 → 通了以后的秒数。','','| 号 | 是什么 | 先在哪儿看见 | 看见什么 | 从哪儿弄通 | 怎么通 | 省多少 |','|---|---|---|---|---|---|---|']
    for i,l in enumerate(V.LOCK): o.append(f"| {i+1} | {l[0]} | {ROOM[l[3]]['name']} | {l[5]} | {ROOM[l[4]]['name']} | {l[6]} | {res[i]['last']:.0f} → {res[i]['now']:.0f} 秒 |")
    o+=['','## 看时候才过得去的','','| 哪儿 | 什么时候 |','|---|---|']+[f'| {a} | {c} |' for a,b,c in V.WHEN]
    o+=['','## 只能单向走的','','| 哪儿 | 从哪到哪 | 想回去 |','|---|---|---|']+[f'| {a} | {b} | {c} |' for a,b,c in V.ONEWAY]
    o+=['','## 环','','| 环 | 怎么走 | 跑一圈 |','|---|---|---|']+[f'| {n} | {w} | {V.ring(E,ds):.0f} 秒 |' for n,w,ds in V.RING]
    open(os.path.join(V.HERE,'房间表.md'),'w').write('\n'.join(o)+'\n')
    c=['# 猫娘星球切块表','','`房间.py 写` 写出来的。**一个小场景一条任务**，每条任务只动自己的目录，互相不改同一个文件。','',
       '| 每条任务自己的地方 | |','|---|---|','| 画出来的图 | `云/art/cat_planet/<代号>/` |','| 出图脚本 | `云/tools/cat_planet/<代号>_*.py` |','| 这一间的说明和进度 | `云/docs/猫娘星球/区/<代号>.md` |','',
       '- **接口就是房间表里的口子**：在哪条边、离边多远、是大门还是小猫洞。两间之间只认这个，所以各画各的也接得上。','- `房间.py`、总房间图、房间表只由排总图的这条任务改。哪一块觉得口子要挪，回来说，改完重出表。','- 大小两种居民、项圈、单片镜、宝宝和胶囊归人物那条任务，各块只拿来用。','- `云/PROJECT.md` 的改动记录每条任务都要加一条，合并时两边都留。','']
    for b,t in BATCH.items():
        c+=[f'## {t}','','| 号 | 小场景 | 代号 | 大小（屏） | 状态 | 要画什么 | 和谁接（口子数） | 要等谁 |','|---|---|---|---|---|---|---|---|']
        for k,v in ROOM.items():
            if TASK[k][1]!=b: continue
            n=collections.Counter(other[f'{k}.{g}'].split('.')[0] for g in v['D'])
            c.append(f"| {num[k]} | {v['name']} | `{k}` | {v['rect'][2]/480:.0f}×{v['rect'][3]/270:.0f} | {'**已开工**' if TASK[k][0]==已 else TASK[k][0]} | {TASK[k][2]} | {'、'.join(f'{ROOM[x]['name']} {m}' for x,m in n.items())} | {TASK[k][3]} |")
        c.append('')
    c+=['## 先开哪几条','','1. 窝街和大炮已经在画。**现在就能同时开的：纸箱巷、合同井、暖管道**，三条凑上窝街就是第一个环，跑一圈 %d 秒。'%round(V.ring(E,V.RING[0][2])),'2. 不等任何人、也能马上开的还有：换班厅、爬架公寓。','3. 大炮的胶囊和炮管定了以后，再开包装线（它顺手做流水线公共件），然后哄睡厅、排队厅、炮口广场。','4. 野地五间最后，互相不依赖，可以一起开。','']
    open(os.path.join(V.HERE,'切块表.md'),'w').write('\n'.join(c))
    print('写了 房间表.json 房间表.md 切块表.md')
