"""客栈二楼阳台那扇窗：今晚能睡的时候亮着，灯一跳一跳，栏杆上搭出一角铺盖。
python3 -B -W ignore 客栈亮窗.py [--看 出夹]     出 待审/客栈亮窗/inn/：亮窗.png（5 格）、亮窗_照.png（5 格，加亮）、搭着的铺盖.png。--看 = 再出傍晚街上的近看、整屏、动图
格：0 最旺，1～3 越来越暗，4 刚点着。脚本是 inn_window.gd，挂在前墙上。灯色和 傍晚灯.py 同一条，屋里那盏床头小灯在窗的左下边，所以左边那格最亮。
坐标都是屋子图里的（屋子左上角 = 镇坐标 8522, 86）"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image
HH=Path(__file__).resolve().parent; C=HH.parents[3]/'cloud_steam'; OUT=HH.parents[2]/'art/sand_town/沙漠房子/待审/客栈亮窗/inn'; 屋=(8522,86); 灯=(56,118)
阶=np.array([(60,30,28),(92,46,32),(124,64,38),(158,88,46),(190,122,60),(216,162,85),(232,187,113),(243,211,148)])
墙=np.array(Image.open(C/'art/newlook/areas/sand_ji_s3/houses/zhan/前墙.png').convert('RGBA')).astype(float); H,W=墙.shape[:2]; Y,X=np.mgrid[0:H,0:W]
def 盒(a,b,c,d): return (X>=a)&(X<c)&(Y>=b)&(Y<d)
深=墙[...,:3].max(-1); 洞=盒(62,91,99,110)&(深<60); 框=盒(56,84,104,113)
def 铺盖():
    """被子一角从右边那格推出来，软软堆在窗台上，过了窗台沿垂下去。布边斜着，右头长；米色那道跟着布边走，竖折越往下越开"""
    红=np.array([(92,43,42),(104,54,52),(116,65,63),(129,77,74),(142,88,86),(158,102,98),(199,157,138)]); 米=np.array([(106,88,68),(121,101,79),(133,113,90),(146,126,102),(159,138,114),(174,154,130),(190,171,148)])
    x0,y0,w,h=81,102,24,29; o=np.zeros((h,w,4)); m=np.zeros((h,w),bool); 沿=8      # 第 8 行 = 窗台顶那一行（y 110）
    顶=[99,7,7,6,6,5,5,5,4,3,2,1,1,0,0,0,1,2,4,6,99]                       # 堆着的那一团上沿：左边摊薄，右边鼓一大团
    底=[99,14,15,16,16,16,17,18,19,19,19,19,20,22,23,23,24,25,24,22,99]    # 布边，跟着折一高一低
    折=[0,3,4,5,5,4,2,3,4,4,3,3,1,3,5,5,4,4,2,1,0]
    for x in range(1,20):
        for y in range(顶[x],底[x]+1):
            到边=底[x]-y; v=折[x]
            if y<沿:                                                 # 堆着的：那一团左上迎光，右下和压着窗台的地方暗，斜着两道褶
                v={0:6 if x<16 else 4,1:4,2:4}.get(y-顶[x],3)-(1 if y==沿-1 else 0)-(1 if x>=16 else 0)-(1 if y-顶[x]>1 and (x+y in(16,) or x-y in(12,)) else 0)
            elif y==沿: v=5 if x<8 else 4 if x<17 else 3              # 翻过窗台沿的那道，一整条，往右慢慢暗
            elif y==沿+1: v=4 if x<13 else 3
            elif y==沿+2: v=2 if x not in(3,4,14,15) else 3           # 窗台底下兜着暗
            elif y<沿+6 and x in(6,12): v=3                          # 这两道褶到底下才开
            if x>=18: v-=1
            v=int(np.clip(v,0,6)); 米条=y>沿+1 and 到边 in(2,3) or y<沿 and x>=9 and y==顶[x]+3+(x>14)
            o[y,x,:3]=(米 if 米条 else 红)[v]; o[y,x,3]=255; m[y,x]=True
            if y>沿+1 and 到边==0: o[y,x,:3]=红[max(v-2,0)]
    影=np.zeros((h,w),bool)
    for dy,dx in((2,2),(1,2),(2,1),(1,1)): 影|=np.roll(np.roll(m,dy,0),dx,1)
    影&=~m; 影[:沿+1]&=False; o[影]=(40,18,20,84); return o,x0,y0
布,布x,布y=铺盖()
def 画(k,远,亮):
    """k 第几格。洞里一档一档的光，照在窗框、窗台顶、檐底的另出一张"""
    r=np.random.default_rng(23); 噪=np.kron(r.random((H//3+2,W//4+2)),np.ones((3,4)))[:H,:W]-.5; d=np.hypot(X+.5-灯[0],(Y+.5-灯[1])*.8); 近=d[洞].min(); 宽=np.ptp(d[洞])
    级=亮-3.4*((d-近)/宽).clip(0,None)**.85/远+噪*(.9 if k<3 else .5)-1.0*(洞&~np.roll(洞,1,0))-.6*(洞&~np.roll(洞,-1,1)); 级=np.clip(np.round(级),0 if k==4 else 1,7).astype(int); o=np.zeros((H,W,4)); o[洞,:3]=阶[级[洞]]; o[洞,3]=255
    s=np.zeros((H,W)); 衰=np.clip(1.12-(X-60)/52,.32,1); 外=框&~洞
    s[盒(60,110,101,111)]=.62; s[盒(61,111,100,112)]=.24; s[盒(60,88,101,90)]=.30; s[盒(61,90,100,91)]=.44            # 窗台顶、檐底
    棂=外&盒(62,91,99,110); s[棂]=.20; s[棂&np.roll(洞,1,1)&~np.roll(洞,-1,1)]=.34; s[盒(77,105,78,109)]=.7; s[盒(56,91,62,110)]=.10; s[盒(99,91,103,110)]=.08
    s=np.round(s*衰*亮/6.4*远/.05)*.05*外; g=np.zeros((H,W,4)); v=s[...,None]*墙[...,:3]*np.array([1.05,.72,.42]); g[...,:3]=v.clip(0,110); g[...,3]=255*(g[...,:3].max(-1)>1.5); g[g[...,3]==0]=0
    return o,g
档=[(1.,6.9),(.95,6.4),(.9,5.9),(.85,5.3),(.6,4.2)]
def 全(): return [画(k,*q) for k,q in enumerate(档)]
def 裁(l):
    m=np.max([a[...,3] for a in l],0)>0; y,x=np.nonzero(m); return x.min(),y.min(),x.max()+1,y.max()+1
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True); q=全()
    for i,n in enumerate(('亮窗','亮窗_照')):
        l=[a[i] for a in q]; b=裁(l); Image.fromarray(np.concatenate([a[b[1]:b[3],b[0]:b[2]] for a in l],1).clip(0,255).astype(np.uint8)).save(OUT/f'{n}.png'); print(n,'在前墙里',b[:2],'一格',(int(b[2]-b[0]),int(b[3]-b[1])))
    Image.fromarray(布.astype(np.uint8)).save(OUT/'搭着的铺盖.png'); print('搭着的铺盖 在前墙里',(布x,布y),布.shape[1::-1])
    if '--看' in sys.argv:
        S=Path(sys.argv[sys.argv.index('--看')+1]); 底=np.array(Image.open(S/'客傍.png').convert('RGB')).astype(float); 底=np.pad(底,((8,0),(0,0),(0,0)),'edge'); cx,cy=8380,82; ox,oy=屋[0]-cx,屋[1]-cy
        露=(墙[...,3]>250)&盒(20,86,130,150)&(深>60); 色=np.median(底[oy:oy+H,ox:ox+W][露]/墙[露][:,:3],0); print('傍晚墙乘',色.round(3))
        def 贴(k,出=1.,滑=1.,推=0.):
            """k 第几格灯（None = 没点）；出 = 堆着的推出来几成；滑 = 垂着的滑下去几成；推 = 风往右推多少。和 inn_window.gd 的 _draw_quilt 一样"""
            im=底.copy(); v=im[oy:oy+H,ox:ox+W]; h=布.shape[0]; 沿=9
            if k is not None:
                w,g=q[k]; v+=g[...,:3]; m=w[...,3]>0; v[m]=w[m][:,:3]
            def 行(从,到,dx): a=布[从,:,3:]/255; u=v[布y+到,布x+dx:布x+dx+布.shape[1]]; u[:]=u*(1-a)+布[从,:,:3]*色*a
            t=round(沿*出); n=round((h-沿)*滑*滑)
            for r in range(t): 行(r,沿-t+r,0)
            for i in range(n if t else 0): 行(h-n+i,沿+i,int(np.floor(推*(i/(h-沿))**1.4+.5)))
            return Image.fromarray(im.clip(0,255).astype(np.uint8))
        P=Image.new('RGB',(1280,1440)); 框_=(ox+30,oy+66,ox+130,oy+126)
        for i,im in enumerate((贴(None,0,0),贴(0),贴(1),贴(2),贴(3),贴(4,0,0))): P.paste(im.crop((ox+40,oy+74,ox+120,oy+134)).resize((640,480),0),(i%2*640,i//2*480))
        P.save(S/'亮窗近.png'); 贴(0).crop((0,8,480,278)).resize((1440,810),0).save(S/'亮窗屏.png')
        点=[(4,.28),(3,.16),(4,.1),(2,.3),(1,.36)]; 跳=[(0,.46),(1,.1),(0,.2),(2,.08),(3,.12),(1,.14),(0,.62),(1,.1),(2,.1),(0,.3),(2,.07),(0,.12),(3,.09),(2,.12),(1,.2),(0,.8),(1,.12)]; 帧=[]; sm=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0),1))
        for i in range(150):
            t=i*.05-1.; u=t-1.85; k=None
            if t>=0:
                r=t
                for c,l in 点+跳*3:
                    if r<l: k=c; break
                    r-=l
            风=.13*np.sin(t*1.6)+.07*np.sin(t*2.9)+max(0,np.sin((t-3.2)/3.2*np.pi) if 3.2<t<6.4 else 0)*.9; 推=风*2.4+(1.6*np.exp(-(u-.42)*3)*np.sin((u-.42)*9) if .42<u<4 else 0)
            帧.append(贴(k,sm((t-1.5)/.35),min(max(u/.42,0),1),推).crop((ox+0,oy+60,ox+160,oy+150)).resize((960,540),0))
        色盘=帧[60].quantize(96,dither=0); 帧=[f.quantize(palette=色盘,dither=0) for f in 帧]; 帧[0].save(S/'图_客栈亮窗_点着到搭出来.gif',save_all=True,append_images=帧[1:],duration=50,loop=0)
        P=Image.new('RGB',(4*320,320*2))
        for j,i in enumerate((22,40,51,54,57,60,66,105)): P.paste(帧[i].convert('RGB').crop((240,120,720,540)).resize((320,280),0),(j%4*320,j//4*320))
        P.save(S/'亮窗序.png')
