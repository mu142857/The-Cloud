"""用甲的画法画「上街」最挤的一屏。房子只换光、不重画；天、云、远处、街面照 定调说明.md。
python3 上街.py 出全部。三种房子换光：甲 = 晒到和影子里都换；折中 = 晒到的一点不动；原色 = 全不动。"""
import sys,json; sys.dont_write_bytecode=True
from 底子 import *
from 甲 import CL,LIT,SHD,AIR,AIRS,sky
sys.path.insert(0,str(ROOT/'tools/sand_town'))
import 街拼 as J
C,UP=200,44                      # 镜头左边在「槐树下」这块的 x；上街的线 y 180 落在屏幕 224
B=ROOT/'art/sand_town/标杆_镇里'
G=lambda: Lay(0)
def at_(n): return json.loads((B/f'_层/{n}.json').read_text())
def layer(n): return np.array(Image.open(B/f'_层/{n}.png').convert('RGBA'))
def full(im,x,y):
    """贴进一张 480×270 的空图。"""
    l=G(); l.paste(np.array(im.convert('RGBA')) if isinstance(im,Image.Image) else im,x,y); return l.a
# ---------- 光：晒到 True。三样东西挡太阳：天上的云、屋檐和阳台、房子自己
GX,GY=np.meshgrid(np.arange(W0),np.arange(H))
def cloudlit(edge,seed,amp=12,sx=26,sy=7):
    e=np.interp(GY[:,0],*zip(*edge)); return GX<e[:,None]+(fbm(W0,H,sx,sy,seed)-.5)*amp*2
def para(x0,x1,y0,y1,slope=.55,seed=1,wob=0):
    """从 y0 那条横边往下投的影子：太阳在左上，两头往右斜。"""
    d=GY-y0; return (GX>=x0+d*slope)&(GX<x1+d*slope)&(GY>=y0)&(GY<y1+(noise(W0,1,14,9,seed)[0][None]-.5)*wob)
def house_shadow():
    """小楼自己投的：屋檐压在二楼上、阳台压在粉墙上。"""
    sc=np.abs(np.sin(GX*np.pi/11.))*2.2        # 筒瓦檐口的影子是一牙一牙的
    d=GY-98; a=(GX>=30+d*.55)&(GX<212+d*.55)&(d>=0)&(d<12+sc); return a|para(108,206,164,179,.55,4,2)|para(34,109,164,170,.55,5,1)
ALL=np.ones((H,W0),bool); BANK=(GX>=272)            # 云影在墙上的边藏在银行背后：巷口整个晒着，银行整个在影子里
FORCE=False                       # 量影子占多少用：全部当作晒到
def mix(im,lit,mode):
    lit=lit|FORCE
    """im 是整张 480×270。"""
    A=im if mode in('折中','原色') else relight(im,lambda L:-.02+L*1.07,(.012,.012),1.25)
    if mode=='原色': return im
    D=relight(im,lambda L:np.clip(.150+(L-.33)*.64,.13,1),(.010,-.026),.80); return np.where(lit[...,None],A,D)
def bg(seed=5,R=(22,40),warp=3.,mix=.55):
    s=sky(); s2=G(); s2.a=s.a.copy()
    # 云从小楼背后立起来，往右盖过去
    l=G(); X=l.X()
    top=lambda x:curve(x,[(-20,140),(166,116),(176,100),(200,88),(212,70),(232,58),(246,34),(270,22),(284,2),(310,-20),(520,-60)])
    base=lambda x:curve(x,[(-20,118),(168,120),(240,124),(330,120),(480,126),(520,126)])
    m,v=cumulus(W0,H,top,base,seed=seed,light=(-.5,-.8,.35),dark=40,warp=warp,mix=mix,R=R); v=v-np.clip((X-300)/200,0,1)[None]*.20; m=despeck(despeck(m,4),4)
    h=(GY>top(X)[None]+12)&(GY<base(X)[None]-12)&~m&(X[None]>200); v=np.where(h,box(v*m,5)/np.maximum(box(m*1.,5),.05),v); m|=h; h=~m&(box(m*1.,3)>.62)&(X[None]>200); v=np.where(h,box(v*m,5)/np.maximum(box(m*1.,5),.05),v); m|=h      # 补上漏天的小洞
    l.idx(m,clean(clean(tone(np.clip((box(v*m,1)/np.maximum(box(m*1.,1),.05)*.6+v*.4-.08)/.78,0,.999),10),3,m),2,m,2),CL)
    # 远山和盐湖
    f=G(); FL=fade(ramp([(.58,.08,30),(.72,.08,45),(.86,.05,70),(.93,.03,85)],6),AIR,.45); FS=fade(ramp([(.30,.06,320),(.40,.065,340),(.50,.06,0)],6),AIRS,.55)
    for x0,x1,t,sd,P in((-30,30,128,3,FL),(396,560,118,8,FS)): mm,vv=mesa(f,x0,x1,153,t,sd); f.idx(mm,clean(tone(vv,6)),P)
    c=151+(noise(W0,1,40,9,2)[0]-.5)*1.5; mm=(GY>=c[None])&(GY<200); q=np.clip((GY-c[None])/14,0,.999)+(noise(W0,H,60,2.5,4)-.5)*.5
    f.idx(mm,clean(tone(np.clip(q,0,.999),4)),np.array([(255,252,240),(250,243,226),(236,226,210),(226,206,188)],np.uint8))
    return [s2,l,f]
def slow(n,k,lit,air,flatk):
    """慢层：先按晒/影换光，再把明暗压平一点、往空气色靠。"""
    x,y=at_(n); im=full(layer(n),int(round(x-C-(2590-C)*(1-k))),y+UP); o=im.copy(); m=im[...,3]>127
    lit=lit|FORCE; lab=rgb2lab(im[...,:3]); L0=.66; L=L0+(lab[...,0]-L0)*flatk
    a=np.stack([np.clip(L*1.10-.0,0,.93),lab[...,1]*1.15+.010,lab[...,2]*1.2+.012],-1); d=np.stack([np.clip(L*.60-.02,.16,1),lab[...,1]*.8+.012,lab[...,2]*.7-.026],-1)
    la=lab2rgb(a)*(1-air[0])+np.array(AIR)*air[0]; ld=lab2rgb(d)*(1-air[1])+np.array(AIRS)*air[1]; o[...,:3]=np.where(lit[...,None],la,ld).round().astype(np.uint8); o[~m]=0; l=G(); l.a=o; return l
def ground():
    """上街是崖顶上的街：线底下是崖面，不是路。最上面 9 像素踩白，往下是原来的崖面、草帘、大台阶，只换光。"""
    l=G(); d=GY-224; lit=cloudlit([(0,264),(224,264),(230,256),(240,214),(250,150),(260,70),(270,-30),(274,-80)],10,12); lit&=~para(30,212,222,229,1.6,8,2); lit|=FORCE
    cl=full(J.lay('cliff'),-C,UP); up=full(J.lay('upper'),-C,UP); k=up[...,3]>127; cl[k]=up[k]; top=np.exp(-(d/6.)**2)*.13
    m=(cl[...,3]>127); lab=rgb2lab(cl[...,:3]); L=lab[...,0]; st=(GX-429>(270-GY)*(51/46.)-3)
    A=np.stack([np.clip(.74+(L-.66)*1.75+top-np.clip(d-12,0,60)*.003,.1,.965),lab[...,1]*1.25+.014,lab[...,2]*1.35+.018],-1); D=np.stack([np.clip(.335+(L-.66)*1.15+top*.8-np.clip(d-6,0,60)*.0036+st*.03,.15,1),lab[...,1]*1.1+.016,lab[...,2]*.8-.012],-1)
    D[...,1:]*=np.clip(D[...,:1]/.36,.45,1); q=np.where(lit[...,None],lab2rgb(A),lab2rgb(D)); l.put(m&(GY>=224),q)
    # 街面：一层浮土，盖住墙脚，起伏 2～4 像素
    xs=np.arange(W0); c=224-curve(xs,[(-10,3),(60,1),(206,1),(238,3),(272,1),(400,1),(440,4),(490,2)])+(line1(W0,13,14)-.5)*2; n=fbm(W0,H,30,3,51,4); b=(GY>=c[None])&(d<2.6+(noise(W0,1,9,9,17)[0][None]-.5)*3); l.idx(b&lit,clean(tone(np.clip(.80+(n-.5)*.5,0,.99),9)),LIT); l.idx(b&~lit,clean(tone(np.clip(.72+(n-.5)*.6,0,.99),7)),SHD)
    l.paste(mix(full(J.lay('lower'),-C,UP),~ALL,'甲'),0,0); return l,lit
def street(mode):
    l,glit=ground(); hs=house_shadow(); wall=~BANK; low=GX<330
    # 墙和杆子：小楼的影子落在矮墙左头
    x,y=at_('街后'); q=mix(full(layer('街后'),x-C,y+UP),low,'甲'); b=G(); b.paste(q,0,0)
    it=json.loads((B/'件.json').read_text()); one=lambda n,md,li=wall: b.paste(mix(full(np.array(Image.open(B/f'件/{n}.png').convert('RGBA')),it[n]['x']-C,it[n]['y']+UP),li,md),0,0)
    for n in('晾绳','晾_条纹单子','晾_小褂','晾_袜子','鸽子_木杆'): one(n,mode)
    out=G(); g=l.a[...,3]>0
    out.a=b.a.copy(); out.paste(l.a,0,0)
    f=G()
    for h in J.WK['houses']:
        if h['id'] not in('piao','bank'): continue
        im=Image.new('RGBA',(W0,H))
        for n in('屋身','室内','前墙','前景'):
            p=J.hs(h['id'],n)
            if p: t=Image.new('RGBA',(W0,H)); t.paste(p,(h['at'][0]-C,h['at'][1]+UP)); im.alpha_composite(t)
        f.paste(mix(np.array(im),(ALL&~hs) if h['id']=='piao' else ~ALL,mode),0,0)
    for p in J.WK['props']:
        if p['id'] in('洗衣盆','银行门口的花缸'): im=J.prop(p['id']); f.paste(mix(full(im,p['at'][0]-C,J.foot(p)-im.height+UP),wall,mode),0,0)
    out.paste(f.a,0,0); b=out
    for n in('鸽子_屋脊一','鸽子_屋脊二'): one(n,mode)
    x,y=at_('墙根'); q=full(np.where(layer('墙根')[...,3:]>200,layer('墙根'),0).astype(np.uint8),x-C,y+UP); q[(q[...,1].astype(int)<q[...,0]-12)]=0; out.paste(mix(q,wall,'甲'),0,0)
    # 章鱼：站在巷口那一小块太阳里
    sx=238; o=load('art/characters/octo/octo.png')[:,:96]; m=((GX-sx-4)/33)**2+((GY-225)/4.2)**2<1; m&=out.a[...,3]>0; out.a[m,:3]=SHD[2]
    o=relight(o,lambda L:np.where(L>.8,L,np.clip(-.10+L*1.17,0,.93)),(.012,.012),1.15); out.paste(o,sx-48,224-60); return out
def front():
    l=G(); F=ramp([(.15,.035,318),(.18,.04,328),(.22,.045,345),(.31,.055,5),(.42,.06,22)],6); F2=ramp([(.15,.035,318),(.19,.045,332),(.23,.05,350),(.31,.06,10),(.40,.07,28),(.50,.07,40)],7)
    c=curve(GX[0],[(-10,257),(40,259),(110,274),(380,276),(440,266),(490,262)])+(line1(W0,22,31)-.5)*5
    g=Tone(W0,H); tuft(g,64,270,18,28,13,4,w0=3); l.idx(g.M,tone(g.T*.9,6),F); jar(l,4,190,100,38,-.16,F2,3,hole=(14,.44,13,.10),sun=(236,206,170)); l.a[:,0]=l.a[:,1]=l.a[:,2]
    m=GY>=c[None]; v=.35+(fbm(W0,H,30,4,33)-.5)*.6+np.where(GY-c[None]<2,.3,0); l.idx(m,clean(tone(np.clip(v,0,.99),6)),F); return l
def build(mode='甲'):
    L=bg(); e2=e1=GX<330
    return L+[slow('后二',.6,e2,(.20,.30),.55),slow('后一',.82,e1,(.08,.12),.75),street(mode),front()]
def busy(a,y0,y1): return round(float((np.abs(np.diff(a[y0:y1].astype(int),axis=1)).sum(-1)>0).mean()*100),1)
def nums(n,a):
    L=lum(a); p=np.percentile(L,[5,50,95]).round().astype(int).tolist(); print(n,'最暗5/中间/最亮5:',p,'暗<45: %d%%'%round((L<45).mean()*100),'亮>220: %d%%'%round((L>220).mean()*100),'变色 天0-90/中100-180/地226-270:',busy(a,0,90),busy(a,100,180),busy(a,226,270))
def main():
    global FORCE; from PIL import ImageDraw,ImageFont; O=ROOT/'art/sand_town/定调一屏/上街'; R={}
    base=build('甲')
    for m in('原色','甲','折中'): R[m]=flat(base[:5]+[street(m)]+base[6:]); nums(m,R[m])
    old=np.array(Image.open(B/'_preview/上街.png').convert('RGB')); nums('现状',old)
    FORCE=True; a=flat(build('甲')); FORCE=False; sh=np.abs(a.astype(int)-R['甲']).sum(-1)>0; g=np.zeros((H,W0),bool)
    for l in base[3:6]: g|=l.a[...,3]>0
    g&=~(base[6].a[...,3]>0); print('影子占画面 %d%%，占房子和地 %d%%'%(round(sh.mean()*100),round((sh&g).sum()/g.sum()*100)))
    for m,n in(('甲','上街_甲'),('折中','上街_折中')): save(R[m],O/f'{n}.png'); save(R[m],O/f'{n}_4倍.png',4)
    # 对照：上排整屏 2 倍，下排房子 3 倍
    T=[('房子原来的颜色（一点没动）','原色'),('甲：晒到和影子里都换','甲'),('折中：晒到的不动，只压暗影子里的','折中')]; W=Image.new('RGB',(980*3-10,1704),(28,24,30)); d=ImageDraw.Draw(W); ft=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',28)
    for i,(t,m) in enumerate(T):
        x=i*980; im=Image.fromarray(R[m]); d.text((x+6,7),t,font=ft,fill=(236,226,210)); W.paste(im.resize((960,540),0),(x,44))
        if i==0: d.text((x+6,594),'放大看小楼（晒着的）',font=ft,fill=(236,226,210)); d.text((x+6,1150),'放大看银行（在云影里）',font=ft,fill=(236,226,210))
        W.paste(im.crop((30,58,222,160)).resize((960,510),0),(x,634)); W.paste(im.crop((268,84,460,186)).resize((960,510),0),(x,1194))
    W.save(O/'对照.png')
if __name__=='__main__': (ROOT/'art/sand_town/定调一屏/上街').mkdir(exist_ok=True); main()
