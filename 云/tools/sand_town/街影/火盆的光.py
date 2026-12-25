# 火盆的光照在飞船、沙地、主角身上的样子，早晚 × 火小、半旺、烧满。只出看图，游戏里是 cloud_steam/scripts/fire_cast.gdshader 和 sun.gdshaderinc 的 by_fire()，两边一样的算法。
# 盆、火苗、圆火光是游戏里那几张（art/newlook/brazier），圆 = brazier.gd 的 _draw_add 乘多少。跑法：python3 -B 火盆的光.py（几秒）
import os, numpy as np; from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../../cloud_steam'))
S='../云/art/sand_town/街影/'; D='art/newlook/areas/sand_zhenxi/'; X0,Y0,W,H=200,300,330,150
def 图(n): return np.array(Image.open(D+n+'.png').convert('RGBA').crop((X0,Y0,X0+W,Y0+H))).astype(float)/255
def 船图():                                                       # 飞船和船前的土拆成单独两张了（sand_jing.json），镇坐标 + 1960 = 镇西这块图里的位置
    im=Image.fromarray((图('lower')*255).round().astype(np.uint8))
    for n,x,y in (('飞船',-1722,355),('船前的土',-1701,399)): im.alpha_composite(Image.open('art/jing/新/镇/'+n+'.png').convert('RGBA'),(x+ZX-X0,y+ZY-Y0))
    return np.array(im).astype(float)/255
ZX,ZY=1960,0; 地,船=图('main'),船图(); 盆=(390-X0,392-Y0); Y,X=np.mgrid[0:H,0:W]
def 乱(x,y): v=np.sin(x*12.9898+y*78.233)*43758.5453; return v-np.floor(v)
def 匀(x,y):
    i,j=np.floor(x),np.floor(y); f,g=x-i,y-j; f,g=f*f*(3-2*f),g*g*(3-2*g); return (乱(i,j)*(1-f)+乱(i+1,j)*f)*(1-g)+(乱(i,j+1)*(1-f)+乱(i+1,j+1)*f)*g
def 移(a,dx,dy): # a 在 (x+dx,y+dy) 的值
    return a[np.clip(Y+dy,0,H-1),np.clip(X+dx,0,W-1)]
def 照(t,火,reach,力,是地):
    A=t[...,3]>.5; dx,dy=火[0]-X,火[1]-Y; d=np.hypot(dx,dy*1.15); n=np.stack([dx,dy])/np.maximum(d,1)
    ex,ey=np.round(n[0]*1.4).astype(int),np.round(n[1]*1.4).astype(int); 边=移(A,ex,ey)==0
    k=1-d/(reach if 是地 else reach*.80-10)+(匀(X/(13. if 是地 else 9.),Y/(3. if 是地 else 6.))-.5)*(.5 if 是地 else .34)
    if 是地:
        面=np.select([~移(A,0,-2),~移(A,0,-5),~移(A,0,-9),~移(A,0,-14)],[1.,.72,.42,.2],0.); k=k*面; 边=边&False
    q=np.ceil(np.clip(k,0,1)*5)/5; L=(t[...,:3]*(.3,.59,.11)).sum(-1)
    o=(t[...,:3]*(1.15,.56,.20)+np.array((.13,.045,.006)))*(q*力*(1-.55*L))[...,None]*(.62 if 是地 else .9); o+=(边&A)[...,None]*np.array((.34,.15,.04))*(q*力)[...,None]
    return np.where(A[...,None],o,0)
格=(0,0,80,76); 站=(100,226)
件='art/newlook/brazier/'; 火盆图=lambda n: Image.open(件+n+'.png').convert('RGBA')
def 圆光(tall,力,圆):                                                # brazier.gd 的 glow() 和 _draw_add：半径 24 + 火高 × 2.2，叠亮
    r=24+tall*2.2; s=round(r*2); g=np.array(火盆图('火光').resize((s,s),0)).astype(float)[...,:3]/255; o=np.zeros((H,W,3)); x0,y0=round(盆[0]-r),round(盆[1]-tall*.4-r); a,b=max(y0,0),min(y0+s,H); c,d=max(x0,0),min(x0+s,W); o[a:b,c:d]=g[a-y0:b-y0,c-x0:d-x0]*力*圆; return o
def 屏(晚,烧,跳=0,有=1,圆=.2,倍=3):
    tall=min(6+烧,30)+跳; reach=26+(tall-6)/24*70; 力=(.35+.65*晚)*(.92*(1+.015*跳))*有; 色=np.array((1,.8,.66))*晚+(1-晚); 天=np.array((.93,.62,.42)) if 晚 else np.array((.98,.86,.70)); im=np.ones((H,W,3))*天
    火=(盆[0],盆[1]-tall*.4)
    for t,g in ((船,False),(地,True)): A=t[...,3:]>.5; im=np.where(A,t[...,:3]*色*(.72 if 晚 and not g else .86 if 晚 else 1),im); im=im+照(t,火,reach,力,g)
    a=np.array(Image.open('art/hero/hero.png').convert('RGBA').crop(格)).astype(float)/255; h,w=a.shape[:2]; ys,xs=np.nonzero(a[...,3]>.5); 底=ys.max()+1
    for px in 站:
        x0,y0=px-w//2,404-Y0-底; y_,x_=np.mgrid[0:h,0:w]; A=a[...,3]>.5; q=np.pad(A,2); n=np.zeros((2,h,w)); 沿=np.zeros((h,w),bool)
        for i in range(-2,3):
            for j in range(-2,3):
                if i or j: e=~q[2+j:2+j+h,2+i:2+i+w]; l=np.hypot(i,j); n+=np.stack([e*i/l,e*j/l]); 沿|=e&(abs(i)+abs(j)==1)
        n/=np.maximum(np.hypot(*n),1e-6); vx,vy=火[0]-(x_+x0),火[1]-(y_+y0); d=np.hypot(vx,vy*.8); k=np.floor(np.clip(1-d/(reach*1.5),0,1)*5+.5)/5*力; c=a[...,:3]*(色*.9); 朝=(n[0]*vx+n[1]*vy)/np.maximum(np.hypot(vx,vy),1)
        c=c+(c*np.array((.34,.34,.06))+np.array((.05,.026,.004)))*(k*np.clip(.55+.45*np.sign(vx)*(x_-w/2)/14,0.1,1))[...,None]; m=(沿&(朝>.35))[...,None]; c=np.where(m,c*(1-np.minimum(k*1.7,.85))[...,None]+np.array((1.,.63,.30))*np.minimum(k*1.7,.85)[...,None],c); im[y0:y0+h,x0:x0+w]=np.where(A[...,None],c,im[y0:y0+h,x0:x0+w])
    o=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).convert('RGBA'); b=火盆图('盆_晚' if 晚 else '盆'); o.alpha_composite(b,(390-X0-15,405-Y0-18))
    f=火盆图('火苗'); row=max(i for i,v in enumerate((6,12,18,24,30)) if v<=tall); o.alpha_composite(f.crop((24*2,44*row,24*3,44*row+44)),(盆[0]-12,盆[1]-43)) if 有 else None
    im=np.array(o.convert('RGB')).astype(float)/255+圆光(tall,力,圆)
    return Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).resize((W*倍,H*倍),0)
if __name__=='__main__':
    O=Image.new('RGB',(W*6+6,H*12+18))
    for i,(烧,跳,有) in enumerate(((24,0,0),(0,0,1),(12,0,1),(24,0,1))):      # 第一排：没有这层光，好比较
        for j,晚 in enumerate((0,1)): O.paste(屏(晚,烧,跳,有),(j*(W*3+6),i*(H*3+6)))
    O.save(S+'看图_火盆的光.png')
    近=[屏(1,24,0,有).resize((W,H),0).crop((85,45,265,135)).resize((900,450),0) for 有 in (0,1)]      # 放大看，底下一排去色
    O=Image.new('RGB',(1806,906))
    for j,im in enumerate(近): O.paste(im,(j*906,0)); O.paste(im.convert('L').convert('RGB'),(j*906,456))
    O.save(S+'看图_火盆的光_放大.png')

    O=Image.new('RGB',(W*2*2+6,H*2*3+12))                                  # 圆火光单独比：左晌午右傍晚，都烧满；从上到下 没有圆的 / 原来 .6 / 现在
    for i,圆 in enumerate((0,.6,.2)):
        for j,晚 in enumerate((0,1)):
            im=屏(晚,24,0,1,圆,1); a=np.array(im).astype(float); L=a.mean(-1); y,x=盆[1],盆[0]; print('圆',圆,'傍晚' if 晚 else '晌午','顶到头的格',int((a[...,0]>=254).sum()),'火旁边 20 格的亮',round(L[y-12:y,x-30:x-14].mean()),'火苗上头的天',round(L[y-60:y-45,x-8:x+8].mean()),'暗处(左边)',round(L[y-30:y,0:20].mean()))
            O.paste(im.resize((W*2,H*2),0),(j*(W*2+6),i*(H*2+6)))
    O.save(S+'看图_火盆的光_圆火光.png')
