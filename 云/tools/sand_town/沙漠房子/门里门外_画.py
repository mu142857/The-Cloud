"""外墙的开口里看进去的那一块，换成屋里同一格真有的东西（屋里.png + 屋里的小件）。只换看进去的格子（贴片_前墙）；屋里那头也要跟着改的出 贴片_室内；要挖成透明的出 挖_前墙（不透明的格子 = 挖掉）。窗框、花盆、窗帘、糖条、茶壶这些长在外墙上的一格不动。
python3 -B -W ignore 门里门外_画.py          出到 art/sand_town/沙漠房子/待审/门里门外/areas/<块>/houses/<屋>/贴片_前墙.png。不开 Godot"""
import sys,os; from pathlib import Path; H=Path(__file__).resolve().parent; 游=H.parents[3]/'cloud_steam'; 审=H.parents[2]/'art/sand_town/沙漠房子/待审/门里门外/areas'
os.chdir(游); sys.path.insert(0,str(H.parent/'街影')); import numpy as np; from PIL import Image; import 屋里三段 as R
hx=lambda s:np.array([[int(c[i:i+2],16) for i in (0,2,4)] for c in s.split()],float)
def 图(k,f): b,h=k.split('/'); return np.array(Image.open(f'art/newlook/areas/{b}/houses/{h}/{f}.png').convert('RGBA'))
def 里(k,小=True):
    """屋里那张：没有光柱的底，加上屋里摆着的小件"""
    b,h=k.split('/'); p=Path(f'art/newlook/shafts/{b}_{h}.png'); a=Image.open(p).convert('RGB').convert('RGBA') if p.exists() else Image.fromarray(图(k,'室内'))
    for n,at in R.小件(k) if 小 else []: L=Image.new('RGBA',a.size); L.paste(Image.open(f'art/newlook/areas/{b}/props/{n}.png').convert('RGBA'),at); a.alpha_composite(L)
    return np.array(a)[...,:3].astype(float)
def 是(a,色): return (np.abs(a[...,None,:3].astype(float)-hx(色)[None,None])<1.5).all(-1).any(-1)
def 框(a,x0,y0,x1,y1): m=np.zeros(a.shape[:2],bool); m[y0:y1,x0:x1]=1; return m
出={}
def 深(a,y0,y1,p,q): return np.interp(np.arange(a.shape[0]),[y0,y1],[p,q])[:,None,None]      # 开口里头上暗下亮
def 换(k,m,色,f='前墙'): p=出.setdefault((k,f),np.zeros_like(图(k,f))); p[m,:3]=np.round(np.clip(色[m] if 色.ndim==3 else 色,0,255)); p[m,3]=255
# 茶馆：左边那口从街上就看得见说书的布垂在里头，右边那口后头是放了半截的席子。当中那口挖透，后头就是屋子：说书的在，看见的是他本人；不在就是屋里那片天
k='sand_ji_x4/cha'; a=图(k,'前墙'); b=里(k,False); Y,X=np.mgrid[:a.shape[0],:a.shape[1]]
m=框(a,56,22,72,32)&(b[...,0]-b[...,2]>90); b[m]=b[34,50]      # 布上那个日头只露得出一条边，不要
天=是(a,'d59a88 dfa892 f7dea6 f3d394 e7b39b f8e6b9'); 帘=框(a,183,30,205,64)&~是(a,'dfa892'); 帘[:,:187]&=True
换(k,天&框(a,39,27,82,69),b)
def 席(b):
    """放了半截的草席，外头是天光：席子透亮，一根根草之间漏出一道道亮。越靠下、越靠右越亮（太阳在右边）。缝是连着的线，粗细深浅有变化，不等距"""
    s=b.copy(); 上=30; 缝=[33,36,38,41,44,46,49,51]; 草=hx('7d4a31 93593a a96b45 bd7f52'); 亮=hx('d9a06a e8b87c f2cd94')
    n=lambda y,x:(np.sin(x*.31+y*1.7)+np.sin(x*.13-y*.9))*.5
    for y in range(27,55):
        for x in range(183,224):
            c=b[y,x]
            if not 席面[y,x]: continue
            u=(y-上)/24.+(x-203)/70.+.16*n(y,x); q=草[int(np.clip(u*3+.6,0,3))]
            沉=y-round((x-184)*.05)      # 席子往右边坠一点，缝跟着斜
            if 沉 in 缝 and n(y//3,x)>-.72: q=亮[int(np.clip(u*2.4+.5*n(y,x),0,2))]
            if x in (192,193,211,212): q=q*(.72 if x in (192,211) else .86)      # 两根穿席子的绳
            s[y,x]=q
    return s
底=np.array(Image.open('art/newlook/shafts/sand_ji_x4_cha.png')); 席面=(底[...,3]==255)&框(a,184,27,225,54)&是(底,'512d25 45231d 391a16 2f1312 5e392e 6b4639'); s=席(b); m=天&框(a,183,28,224,69)&~帘; 换(k,m,s)
无光=np.zeros_like(底); 无光[席面,:3]=np.round(s[席面]*.7); 无光[席面,3]=255      # 屋里那头：游戏里用的是没有光柱的那张（shafts），贴在出光柱那一步后头；室内.png 是带光柱的旧样子，跟着亮一点就行
亮屋=图(k,'室内')[...,:3].astype(float); 换(k,席面,s*.7*np.clip((亮屋+1)/(底[...,:3].astype(float)+1),1,1.25),'室内')
# 大茶壶从墙上拆下来单独成一件：说书的不在，摆在当中窗台上；他在（中午、下午），挪到左边那口拱的栏杆后头。两张画布一样大、放同一个地方，换时段就一起换
壶=是(a,'572e26')&框(a,106,50,139,69); 壶图=np.zeros((22,100,4),np.uint8); 壶二=壶图.copy(); 边=壶&~np.roll(壶,1,0)&(X>112); 壶色=np.where(边[...,None],hx('8d5443'),np.where((np.hypot((X-126)/9.,(Y-60)/5.)<.62)[...,None],hx('663529'),hx('572e26')))      # 天光从后头来，上沿一线亮
壶图[壶[48:70,40:140],:3]=壶色[48:70,40:140][壶[48:70,40:140]]; 壶图[壶[48:70,40:140],3]=255
壶二[:,:36]=壶图[:,64:]; 栏=~天[48:70,40:140]; 壶二[栏]=0      # 栏杆、拱边挡在它前头
挖=np.zeros_like(a); 挖[(天|壶)&框(a,107,22,158,69)]=(255,0,255,255); d=审/'sand_ji_x4/houses/cha'; d.mkdir(parents=True,exist_ok=True); Image.fromarray(挖).save(d/'挖_前墙.png'); Image.fromarray(无光).save(d/'贴片_无光.png'); Image.fromarray(壶图).save(d/'茶壶_当中.png'); Image.fromarray(壶二).save(d/'茶壶_左边.png')

# 药铺：当中那扇窗后头是药柜，一格格抽屉
k='sand_ji_x3/yao'; a=图(k,'前墙'); b=里(k); 换(k,是(a,'301513 2c1411 1d0504 220807 351916')&框(a,116,50,133,69),b*.86)
# 车马店：楼上左边那扇，后头正对着一扇关着、漏一道光的窗。原来画的架子和罐子屋里没有
k='sand_zhenxi/che'; a=图(k,'前墙'); b=里(k); q=b*.8; q[b[...,0]>180]=b[b[...,0]>180]*.94
换(k,框(a,137,126,152,146)&~是(a,'381311 461d19 85513b 955f4f 542921 643529 65342c c6877a d29585 b87970'),q)
# 客栈：左边和右边两扇拱窗，后头的窗上着板
k='sand_ji_s3/zhan'; a=图(k,'前墙'); b=里(k); 窗边='6f4338 a3694e 65392f 4d2821 784639 7e4b3e 76463a 925e4d 5a3229 5f3d33 60342a 915944 48241d 6e4434 7b4c3e 4e281d'
换(k,(框(a,18,96,27,115)|框(a,142,101,149,113))&~是(a,窗边),b*.78)
# 老瘪的棚：船舷窗的玻璃和屋里那块是同一块
k='sand_ji_x3/bie'; a=图(k,'前墙'); b=里(k); m=是(a,'f8e7bb f7dfa6 f3d393 dda590 eec87f fbf0ce c7897b ba7c72 e6b29a e7ba6e d39786')&框(a,46,52,69,75); 换(k,m,b)
# 糖铺：熬糖口里那团金光照原样留着，长口锅和勺子是金光前头的剪影，和屋里那口锅同一个位置、同一样宽。烟道、糖条、横杆一格不动
k='sand_ji_s2/tang'; a=图(k,'前墙'); c=a[...,:3].astype(float).copy(); 金圈=hx('f3d394 eec880 e7bb6f e0ad5f'); Y,X=np.mgrid[:a.shape[0],:a.shape[1]]
旧=(是(a,'2c1110')&框(a,80,99,111,102))|(是(a,'3a1e1a 2c1110')&框(a,93,88,111,102)); 远=np.hypot((X-95)/23.,(Y-103)/15.5)
for y,x in np.argwhere(旧): c[y,x]=金圈[int(np.clip((远[y,x]-.18)/.24,0,3))]
锅=框(a,75,96,102,97)|框(a,73,97,105,99)|框(a,74,99,104,102); 勺=np.zeros_like(锅)
for y in range(87,97): 勺[y,[97+(96-y)//2,98+(96-y)//2]]=1
勺[86,102:105]=1; c[锅]=hx('2c1110')[0]; c[勺]=hx('3a1e1a')[0]; c[锅&(Y==96)]=hx('6b3a22')[0]
口=框(a,72,84,118,102); 换(k,(旧|锅|勺)&口,c)
# 屋里：灶台后面的墙上同样一团金光。光归 sand-air，这里只出一张样子（样_金光.png），不装
b=里(k,False); g=b.copy(); 金=np.hypot((X-95)/23.,(Y-103)/15.5); 圈=hx('f3d394 eec880 e7bb6f e0ad5f')
for r,q in ((1.,3),(.78,2),(.56,1),(.34,0)): g[金<=r]=圈[q]
m=(金<=1)&((Y<103)|(X>=107))      # 灶身挡住的那块不画；灶右边是空墙，圆的下半边接着画完，别切成一条平边
样=np.zeros_like(图(k,'室内')); 样[m,:3]=np.round(g[m]); 样[m,3]=255; d=审/'sand_ji_s2/houses/tang'; d.mkdir(parents=True,exist_ok=True); Image.fromarray(样).save(d/'样_金光_室内.png')
# 菜铺：铺面里头那片黑，换成屋里真的后墙。菜架、萝卜、白菜长在铺面口上，不动
k='sand_ji_s4/cai'; a=图(k,'前墙'); b=里(k); L=a[...,:3].astype(int); 换(k,框(a,30,38,98,97)&(L[...,0]<66)&(L[...,0]-L[...,2]>18)&(L[...,1]<34)&(np.arange(a.shape[0])[:,None]>43)&(np.arange(a.shape[0])[:,None]<84),np.minimum(b,hx('6e4030'))*深(a,44,80,.55,.86))
# 大缸茶铺：卖茶的小口后头是墙，搁板的底边。杯子和草帘不动
k='sand_qu_s2/gang'; a=图(k,'前墙'); b=里(k); L=a[...,:3].astype(int); 换(k,框(a,260,302,285,324)&(L[...,0]<40),b*深(a,303,320,.5,.95))
# 药铺：外面的窗往右让出三格（占的是右边那条窗框），露出药柜右边那一线天光；屋里那扇往左收三格，两头对上
k='sand_ji_x3/yao'; a=图(k,'前墙'); r=图(k,'室内')[...,:3].astype(float); s=r.copy(); s[39:72,134:148]=r[39:72,137:151]; s[39:72,148:151]=r[39:72,151:154]; m=框(a,134,39,151,72); 换(k,m,s,'室内')
天=里(k); 小=天.copy(); 小[39:72,134:148]=np.where((s!=r)[39:72,134:148],s[39:72,134:148],天[39:72,134:148]); q=a[...,:3].astype(float).copy(); m=框(a,133,53,136,69); q[m]=小[m]*.97; m|=框(a,136,53,137,69); q[53:69,136]=a[53:69,135,:3]*.92; 换(k,m,q)
# 通铺：屋里左头那道亮门缝是山墙上的侧门。外面从正面看，露出来的是门楣的木头头、包着墙角的门框、一级脚踏
k='sand_yaopo/pu'; a=图(k,'屋身'); q=a[...,:3].astype(float).copy(); 门=np.zeros(a.shape[:2],bool)
def 涂(x0,y0,x1,y1,色):
    q[y0:y1,x0:x1]=hx(色)[0]; 门[y0:y1,x0:x1]=1
涂(14,102,21,103,'8f5f48'); 涂(14,103,21,105,'4a2a22'); 涂(16,105,21,106,'7a4c3b'); 涂(16,106,17,144,'a8734f'); 涂(17,106,18,144,'6b4233'); 涂(18,106,19,144,'4a2a22')
涂(14,144,23,145,'c49a80'); 涂(14,145,23,147,'7a5242')
门&=~((a[...,3]>0)&(np.arange(a.shape[0])[:,None]>=136)&(a[...,:3].astype(int).sum(-1)<330)); 换(k,门,q,'屋身')      # 墙根那丛草在前头
for (k,f),p in 出.items():
    b_,h=k.split('/'); a=图(k,f); 
    if f!='屋身': p[a[...,3]<255]=0
    p[(p==a).all(-1)]=0; d=审/b_/'houses'/h; d.mkdir(parents=True,exist_ok=True); Image.fromarray(p).save(d/f'贴片_{f}.png'); print(k,f,int((p[...,3]>0).sum()),'格',Image.fromarray(p).getbbox())
