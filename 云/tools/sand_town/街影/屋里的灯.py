"""屋里看得见的灯。以前傍晚屋里有光、没有灯。在 cloud_steam 下跑 python3 -B ../云/tools/sand_town/街影/屋里的灯.py
火苗别挨着布、纸、皮子。
可以放心重跑：别人添在 件.json 里的行（「窗_」「窗照_」）原样留着，没改的灯一格不变。
要和新的 室内.png 同一趟装的，写在 待 里，点名才换：屋里的灯.py yan tao。换过一次以后（taowa.json 里已经是新的），再跑不用点名。
只想看看：最后写 试 夹，只出到那个夹里。
出 云/art/sand_town/街影/屋里的灯/：灯身.png（一张大图，每盏一框）、火苗.png、光.png、件.json；scripts/morning.gd 画，拼图看 tools/town_map.py。
件.json、灯身这些 云/ 和 art/newlook/lamps/ 两份一起写。也把光的中心写回 data/sun/taowa.json「屋」每栋的「晚灯」（写完要重烘 art/sun）。坐标都是屋子自己图里的（左上角 0, 0），x、y = 火苗正中。
式：吊碗（顶 = 绳子拴在哪一行）、铁笼（同）、壁（墙上一块小搁板）、碟（坐在现成的桌面、架子上）、泡（画里本来就挂着的圆灯，只点亮）、火（灶口里的火）、灶底（也是火，灶口贴着架空的地板，墙脚有两行缝，火和光都不过地板线）、无（灯在别处，这儿只有光）"""
import json, re, math, sys, shutil, numpy as np; from pathlib import Path; from PIL import Image
D='../云/art/sand_town/街影/屋里的灯/'; 游='art/newlook/lamps/'; P=出P='data/sun/taowa.json'; 名=sys.argv[1:]
if '试' in 名: D=名[-1].rstrip('/')+'/'; 出P=D+'taowa.json'; 游=None; Path(D).mkdir(parents=True,exist_ok=True); 名=名[:名.index('试')]
#   屋              x    y   多远 多亮  式    顶
灯={'sand_huaishu/gang':[(128,103,44,.9,'火',109)],
 'sand_huaishu/mian':[(153,103,52,.9,'吊碗',88),(219,107,38,1.,'碟',0)],
 'sand_huaishu/pi':[(170,152,64,.9,'吊碗',137),(173,101,52,1.,'壁',0)],
 'sand_huaishu/yan':[(128,116,46,.9,'壁',0),(93,162,50,.9,'铁笼',147)],
 'sand_huaishu/piao':[(80,114,66,.95,'吊碗',89),(66,176,58,.9,'壁',0)],
 'sand_huaishu/bank':[(46,187,52,1.,'铁笼',174),(63,140,44,.9,'壁',0)],
 'sand_huaishu/liang':[(144,184,70,.9,'吊碗',166),(76,118,40,.8,'无',0)],
 'sand_huaishu/tuo':[(104,84,46,.9,'吊碗',67)],
 'sand_huaishu/shu':[(167,203,58,1.,'碟',0)],
 'sand_zhenxi/che':[(131,196,64,1.,'铁笼',177),(226,118,50,.8,'壁',0),(85,98,30,.8,'无',0)],
 'sand_yaopo/pu':[(150,104,78,.9,'铁笼',85)],
 'sand_yaopo/peng':[(98,82,60,.9,'铁笼',59)],
 'sand_qu_s2/gang':[(247,296,72,1.,'壁',0),(178,282,66,.95,'壁',0)],
 'sand_qu_s3/xie':[(132,72,34,.8,'铁笼',53),(84,80,30,.7,'无',0)],
 'sand_qu_x2/tao':[(92,58,44,.9,'壁',0),(134,112,62,1.,'壁',0,{'晚':.42,'起':8})],
 'sand_ji_s2/bu':[(56,67,54,.85,'壁',0),(27,121,58,.9,'吊碗',99)],
 'sand_ji_s3/guan':[(106,66,64,.95,'铁笼',28)],
 'sand_ji_s3/gu':[(17,64,50,.85,'壁',0),(86,137,54,.9,'碟',0)],
 'sand_ji_s3/zhan':[(56,112,46,.9,'无',0),(60,160,62,.95,'吊碗',144)],
 'sand_ji_s4/cai':[(67,40,62,.95,'吊碗',16)],
 'sand_ji_s4/liang2':[(68,46,50,.85,'铁笼',17),(74,116,56,.9,'铁笼',95)],
 'sand_ji_x2/xin':[(104,64,56,.95,'铁笼',48)],
 'sand_ji_x3/yao':[(90,38,66,.95,'吊碗',16)],
 'sand_ji_x3/bie':[(90,61,46,.9,'铁笼',37)],
 'sand_ji_x4/cha':[(243,26,38,.62,'泡',0),(146,110,74,.95,'吊碗',87),(291,138,40,.8,'灶底',143),(40,122,34,.42,'无',0)]}
# 最后写了 {晚, 起} 的是后来添的：身子借同屋上一盏的，不占号，后面那些灯的歪法和先后才不会跟着变
待={'sand_huaishu/yan':([(56,100,46,.9,'碟',0),(93,162,50,.9,'铁笼',147)],{"斑":{"noon":[0,1,98],"morning":[2,1.1,98],"evening":[5,1.2,98]}}),      # 床搬走，楼板上露出一条太阳光
 'sand_qu_x2/tao':([(107,58,44,.9,'壁',0),(134,112,62,1.,'壁',0,{'晚':.42,'起':8})],{})}      # 屋里补了窗，灯从窗中间让到右边
绳,暗,中,亮,沿=(62,32,27),(66,32,28),(108,56,42),(150,84,58),(186,112,78); 铁=((38,20,20),(70,40,34),(112,68,52))
def 身(式,x,y,顶,种):
    """返回 (图, 左上角)。每盏大小、歪法都差一点"""
    r=np.random.default_rng(种); W=23; 上=min(顶,y-12) if 式 in('吊碗','铁笼') else y-8; H=y+14-上; a=np.zeros((H,W,4),np.uint8); X=lambda u:u+W//2; Y=lambda v:v-上
    def 点(u,v,c):
        if 0<=X(u)<W and 0<=v-上<H: a[v-上,X(u)]=(*c,255)
    if 式=='吊碗':
        半=5+int(r.integers(0,2)); 结=y-9-int(r.integers(0,2)); 深=4+int(r.integers(0,2)); 歪=int(r.integers(0,2))
        for v in range(上,结+1): 点(0,v,绳)
        点(-1,上,暗); 点(1,上,暗); 点(-1,结,绳); 点(1,结,绳); 口=y+3
        for v in range(结,口+1):
            k=(v-结)/(口-结); 点(round(-半*k),v,绳); 点(round(半*k),v,绳)
        for v in range(深):
            h=半*math.sqrt(1-(v/深)**2*.92)
            for u in range(-半,半+1):
                if abs(u)<=h: 点(u,口+v,沿 if v==0 and u<半-2 else 中 if v==0 else 亮 if u<-h*.45 and v<深-1 else 暗 if u>h*.35 or v==深-1 else 中)
        点(-1+歪,口+深,暗); 点(歪,口+深,暗)
    if 式=='铁笼':
        半=4; 上沿,下沿=y-6,y+5
        for v in range(上,上沿-2): 点(0,v,绳 if (v-上)%3 else 铁[2])                 # 一节一节的链子
        点(-1,上沿-2,铁[1]); 点(1,上沿-2,铁[0]); 点(0,上沿-3,铁[2])
        for u in range(-2,3): 点(u,上沿-1,铁[1] if u<1 else 铁[0])
        for u in range(-半,半+1): 点(u,上沿,铁[2] if u<1 else 铁[1]); 点(u,下沿,铁[1]); 点(u,下沿+1,铁[0])
        for v in range(上沿+1,下沿): 点(-半,v,铁[2] if v%4 else 铁[1]); 点(半,v,铁[0])
        for u in range(-1,2): 点(u,下沿-1,中 if u<1 else 暗)
        点(-3,下沿+2,铁[0]); 点(3,下沿+2,铁[0])
    if 式 in('壁','碟'):
        口=y+3; 半=3+int(r.integers(0,2)) if 式=='碟' else 3
        for u in range(-半,半+1): 点(u,口,沿 if u<1 else 亮)
        for u in range(-半+1,半): 点(u,口+1,亮 if u<-1 else 中)
        for u in range(-半+2,半-1): 点(u,口+2,暗)
        if 式=='壁':
            for u in range(-6,7): 点(u,口+3,(128,76,56) if u<5 else (92,50,40)); 点(u,口+4,(70,36,31))
            for i in range(5): 点(-4+i//2,口+5+i,(84,44,36)); 点(4-i//2,口+5+i,(56,28,26))
            [点(u,y-5+int(r.integers(0,3))-abs(u),(50,25,24)) for u in (-1,0,1)]                # 墙上熏的一小抹黑
    return a,(x-W//2,上)
列=[]; 件=[]; 左=0; 单=json.loads(open(P).read()); 本=单['屋']; n=0
for q,(新,添) in 待.items():
    if q.split('/')[1] in 名 or 本[q]['晚灯']==[list(v[:4]) for v in 新]: 灯[q]=新; 本[q].update(添); print(q,'用新位置')
for q,ls in 灯.items():
    ox,oy=本[q]['在']; 本[q]['晚灯']=[[x,y,k,z] for x,y,k,z,*_ in ls]
    for x,y,k,z,式,顶,*后 in ls:
        后=后[0] if 后 else None; n+=not 后
        if 式=='无': continue
        if 式 in('吊碗','铁笼','壁','碟'):
            a,(l,t)=身(式,x,y,顶,n*7+1); 件.append({"图":"灯身","框":[左-(a.shape[1] if 后 else 0),0,a.shape[1],a.shape[0]],"在":[ox+l,oy+t],"格":1,"毫秒":100,"层":"屋里","加":False,"时":"常"}); 
            if not 后: 列.append(a); 左+=a.shape[1]
        起=后['起'] if 后 else (n*5)%12; 晚=后['晚'] if 后 else .3+.05*(n%7)
        if 式=='泡': 件.append({"图":"圆灯","在":[ox+x-6,oy+y-6],"格":1,"毫秒":100,"层":"屋里","加":False,"时":"晚","晚":晚,"起":0})
        elif 式 not in('火','灶底'): 件.append({"图":"火苗","在":[ox+x-4,oy+y-6],"格":12,"毫秒":100,"层":"屋里","加":False,"时":"晚","晚":晚,"起":起})
        else: 件.append({"图":"灶火","在":[ox+x-6,oy+顶-13],"格":12,"毫秒":100,"层":"屋里","加":False,"时":"晚","晚":.3,"起":起})
        件.append({"图":"光" if 式!='灶底' else "光_贴地","在":[ox+x-17,oy+y-17],"格":12,"毫秒":100,"层":"屋里","加":True,"时":"晚","晚":晚,"起":起})
H=max(a.shape[0] for a in 列); T=np.zeros((H,左,4),np.uint8); u=0
for a in 列: T[:a.shape[0],u:u+a.shape[1]]=a; u+=a.shape[1]
Image.fromarray(T).save(D+'灯身.png')
def 苗(W,H,舌,N=12):
    o=[]
    for f in range(N):
        w=2*math.pi*f/N; a=np.zeros((H,W,4)); y,x=np.mgrid[0:H,0:W]
        for cx,h,m,p,g0 in 舌:
            hh=h*(.88+.12*math.sin(w*m+p)); v=np.clip((H-1-y)/hh,0,1.2); c=cx+(1.0*math.sin(w*m+p*1.7))*v*v; g=g0*np.where(v<.22,.62+v*1.7,np.clip(1-(v-.22)/.8,0,1)**.8)
            for s,q in ((1,(222,92,32)),(.66,(252,170,64)),(.34,(255,238,178))): a[(abs(x+.5-c)<g*s)&(v<.62+.38*s)]=(*q,255)
        o.append(a)
    return np.hstack(o).astype(np.uint8)
Image.fromarray(苗(9,10,[(4.5,8.6,1,.4,2.5)])).save(D+'火苗.png'); Image.fromarray(苗(13,14,[(3.4,5,1,0,1.9),(6.3,8,2,1.1,2.3),(9.2,6,3,2.2,1.9)])).save(D+'灶火.png')
o=[]
for f in range(12):
    w=2*math.pi*f/12; y,x=np.mgrid[0:34,0:34]; d=np.hypot(x-16.5,y-16.5)+.9*np.sin(x*.9+y*.4)+.7*np.sin(y*1.1-x*.5); v=np.floor(np.clip(1-d/(16.5*(.95+.03*math.sin(w)+.02*math.sin(2*w+1))),0,1)**1.5*6+.4)/6
    o.append(np.dstack([v*112,v*56,v*18,np.full_like(v,255)]))
g=np.hstack(o).astype(np.uint8); Image.fromarray(g).save(D+'光.png'); Image.fromarray(g[:22]).save(D+'光_贴地.png')
y,x=np.mgrid[0:13,0:13]; d=np.hypot(x-6,y-6); e=np.hypot(x-5,y-7); a=np.zeros((13,13,4),np.uint8); a[d<5.6]=(214,120,58,255); a[(d<5.6)&(e<4.4)]=(246,176,92,255); a[(d<5.6)&(e<2.6)]=(255,226,158,255); Image.fromarray(a).save(D+'圆灯.png')
自家={'灯身','火苗','光','光_贴地','圆灯','灶火'}; 别家=[]
for f in ('art/newlook/lamps/件.json','../云/art/sand_town/街影/屋里的灯/件.json'): 别家+=[q for q in json.load(open(f)) if q['图'] not in 自家 and q not in 别家]
件+=别家; json.dump(件,open(D+'件.json','w'),ensure_ascii=False,indent=1)
if 游: [shutil.copy(D+f,游+f) for f in ('灯身.png','火苗.png','灶火.png','光.png','光_贴地.png','圆灯.png','件.json')]
# 写回 taowa.json：只动「屋」那几行，别的一个字不动
s=open(P).read()
for q in 灯:
    v=本[q]; line=f'  "{q}": '+json.dumps(v,ensure_ascii=False); s,c=re.subn(r'(?m)^  "'+re.escape(q)+r'": \{"图".*?\}(?=,?$)',lambda m:line,s); assert c==1,(q,c)
json.loads(s); open(出P,'w').write(s); print(len([k for k in 件 if k.get('时')=='常']),'盏灯身',T.shape)
