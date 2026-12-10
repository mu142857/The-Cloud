"""狭缝峡谷 · 低角度斜阳。指定 AI Oscar Python 运行本脚本 --thumbs 或 --preview --check。
沿用 canyon 的很亮色板、左上太阳、Strata 软硬层及地面高度。断面正侧视，无灭点。
形体是上下错开的涡壶、被水掏空的岩腰和岩墙间斜落的亮带。按原八层视差装配。
两稿分别试窄暗入口、透光的转弯，自选后者。
"""
from pathlib import Path
from functools import lru_cache
from random import Random
from math import sin,cos,pi
import argparse, sys, json
import numpy as np
from PIL import Image, ImageDraw
from types import SimpleNamespace
sys.path.insert(0,"/Users/jiamulin/Desktop/程序programs/AI Oscar")
import oscarkit
from oscarkit.palette import from_lch, to_lab, oklab_to_srgb
from oscarkit.checks import check_image, report
W,H=960,270
Y,X=np.mgrid[:H,:W]
R=Path(__file__).resolve().parents[1]
OUT=R/"art"/Path(__file__).stem.removesuffix("_art")
PV=OUT/"_preview"
CAM=(0,300,640)
NEAR=Image.Resampling.NEAREST
@lru_cache(maxsize=8192)
def lc(l,c,h):
    return tuple(int(n) for n in from_lch(float(l),float(c),float(h)%360))
@lru_cache(maxsize=8192)
def mix(a,b,t):
    u,v=to_lab(tuple(a)),to_lab(tuple(b))
    return tuple(int(n) for n in oklab_to_srgb((u+(v-u)*t)[None])[0])
def poly(d,points,c):
    d.polygon([(round(x),round(y)) for x,y in points],fill=c)
def stroke(d,points,c,w=1):
    d.line([(round(x),round(y)) for x,y in points],fill=c,width=w)
def tilepoly(d,points,c):
    for of in (-W,0,W):
        poly(d,[(x+of,y) for x,y in points],c)
def pack(a):
    return SimpleNamespace(a=np.asarray(a,dtype=np.uint8))
def guarded(im,path,archive=False):
    if archive and path.exists():
        raise FileExistsError(f"保留已有选稿或自查：{path}")
    if str(path.relative_to(R)) in json.loads((R/"art/手改清单.json").read_text())["files"]:
        raise ValueError(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    im.save(path)

import canyon_art as C
def frame(ls,cam):
    # Match the runtime stack, including the dust-lit air in front of the walls.
    out=Image.new("RGBA",(480,270))
    for name,scale in C.SCROLL.items():
        if name=='main':
            for j in range(11):
                y0,y1=round(218*j/6),round(218*(j+1)/6)
                for mult,alpha in [(1.,24),(.64,17),(.31,12)]:
                    sheet=Image.new("RGBA",out.size);d=ImageDraw.Draw(sheet)
                    for c in (165,624,882):
                        ax=(c-cam*.38)%960
                        for o in (-960,0):
                            xa,xb=ax+o+.83*y0,ax+o+.83*y1
                            wa,wb=(14+.037*y0)*mult,(14+.037*y1)*mult
                            poly(d,[(xa-wa,y0),(xa+wa,y0),(xb+wb,y1-1),(xb-wb,y1-1)],(255,221,164,round(alpha*(1-j*.116))))
                    out.alpha_composite(sheet)
        if name=='front':
            spr,_=C.chen_sprite(7)
            out.alpha_composite(Image.fromarray(spr),(172,round(float(C.ground_y(cam+200)))-56))
        a=ls[name].a
        out.alpha_composite(Image.fromarray(a if a.shape[1]==480 else np.roll(a,-round(cam*scale),axis=1)[:,:480]))
    return out
def floating(ls):
    result=C.check_floating(ls)
    print("各层悬空",result)
    return result

def circ(x,c): return (x-c+W/2)%W-W/2

def background(p,stage):
    # 高处的远壁几乎挡住整片天空；凹开的地方才看见后面的台地。
    q=2*pi*X/W
    lip=15+14*np.sin(q*3+.8)+11*np.sin(q*2-.4)+3*np.sin(q*13)
    light=2+.8*np.sin(q*6-.4)+.7*np.cos(q*12+.019*Y)
    stratum=C.Strata(754,top=-95,bottom=380,scale=1.65)
    tt=Y+(28+9*np.cos(Y*.025))*np.sin(q*3+.98+Y*.012)+12*np.cos(q*7+Y*.012)
    rgb=paint(p,stratum,tt,light+.3*np.sin(tt*.18)+.53*np.sin(q*9+Y*.013)+.95*np.exp(-abs(Y-lip)/3),.51)
    a=np.zeros((H,W,4),np.uint8); m=Y>=lip
    a[m,:3]=rgb[m];a[m,3]=255
    return pack(a)


def paint(p,stratum,tt,light,air):
    # inverse mapping: a curved exposed surface samples the *same* geological column.
    # All its hard seams, cream lenses and internal laminae follow the same bend.
    iy=np.clip(np.rint(tt).astype(int),-95,378)
    table=stratum.grid(0,-95,W,475)
    ids=table[iy+95,X]
    fam=stratum.fam[ids]
    hard=stratum.hard[ids]
    member=stratum.toff[ids]
    # 限住奶沙的亮度，不把细夹层画成灯。
    val=np.clip(np.rint(light+.32*member+.10*hard),0,4).astype(int)
    cols=p.ramps.copy()
    for i in range(5):
        cols[2,i]=mix(tuple(cols[1,i]),tuple(cols[2,i]),.31)
    if air:
        for f in range(4):
            for i in range(5):cols[f,i]=mix(tuple(cols[f,i]),p.haze,air)
    rgb=cols[fam,val]
    # Pinch out narrow chalk beds; the thin remnant borrows the neighbouring sandstone colour.
    if stratum is not None:
        taper=np.sin(X*np.pi/80+tt*.021)+.6*np.cos(X*np.pi/40-tt*.014)
        m=(fam==2)&(taper<.62)
        if m.any():
            adjacent=stratum.fam[np.maximum(0,ids-1)]
            rgb[m]=cols[adjacent[m],np.clip(val[m]+(taper[m]>.05),0,4)]
    return rgb


def flank(p,level,variant,stage):
    # Each projecting wall has its own ridge line in side elevation. Lobes interlock in parallax.
    a=np.zeros((H,W,4),np.uint8)
    strata=C.Strata(675 if level==1 else 1459,top=-95,bottom=380,scale=1.32,wobble=1.4)
    q=2*pi*X/W
    top_group=[(92,133,10,1),(373,119,34,-1),(612,112,-15,1),(827,117,18,-1)]
    near_group=[(9,90,-32,1),(455,78,-5,-1),(675,88,34,1),(861,93,4,1)]
    places=top_group if level==1 else near_group
    rs=Random(526+level)
    bottom=202 if level==1 else 210
    floorline=np.rint(bottom+2*np.sin(q*7+.3)+2*np.cos(q*3)).astype(int)
    for i,(x,w,top,sgn) in enumerate(places):
        if variant=='mid': x+=62*sgn;w*=1.18
        rb=rs.uniform(-.36,.36)
        phase=rs.random()*5
        t=(Y-top)/(bottom-top)
        # River water cut a rounded hollow halfway up, low floods left a broad foot.
        offset=sgn*(w*(.24+.08*(i%3))*np.sin(t*(5.1+rb*3)+.6+i*.19)+w*.24*np.cos(t*2.7+rb))
        center=circ(X,x)-offset
        mass=(1.03+.22*np.cos(5.4*t+phase)+.46*np.maximum(0,t-.65)**1.4
              -.28*np.exp(-((t-(.66+rb*.38))/(.18+.047*(i%3)))**2))
        hw=w*mass
        u=center/hw
        shoulder=top+(24+7*i)*abs(u)**2.7+5*np.sin(u*4+phase)
        m=(abs(u)<1)&(Y>=shoulder)&(Y<=floorline+4)
        # Layers wrap over the curved flanks, generally less warped at the lip and toe.
        swell=44*np.exp(-((u-.09*sgn)/.61)**2)
        curl=14*np.sin(3.9*u+phase+.021*Y)+7*np.cos(8*u-.007*Y)
        tt=Y-(swell+curl)*(.54+.56*np.sin(t*2.55))+.17*center+7*i
        face=2.8-1.95*u+.4*np.sin(5*u+2*t+phase)-2.2*np.exp(-((u-.54)/.25)**2)
        face+=.46*np.exp(-((t-.22)/.09)**2)-.96*np.exp(-((t-.73)/.11)**2)
        if stage:
            # Shale partings and cross beds taper across each meander, below the sculpted lip.
            ripple=np.sin(tt*.81+.63*np.sin(u*8)+.32*np.sin(t*13+i))
            eroded=(np.sin(tt*.092+u*.92)>.22)
            face+=(ripple>.62)*eroded*.48
            noise=C.vnoise2(H,W,15,31,np.random.default_rng(210+i),wrap=True)
            face+=.58*(noise-.50)
            for j in range(11):
                # Undercut scour: dark ceiling, soft floor in reflected ochre light.
                dx=rs.uniform(-.85,.85);dy=rs.uniform(.12,.85)
                wx=rs.uniform(.11,.53);hy=rs.uniform(.009,.039)
                bendt=t-dy-.07*(u-dx)+.09*(u-dx)**2
                radius=((u-dx)/wx)**2+(bendt/hy)**2
                cut=np.maximum(0,1-radius)
                face+=cut*(-1.66+2.15*np.clip(bendt/hy,-.75,.92))
                face+=.48*np.exp(-((radius-1)/.29)**2)*np.maximum(0,np.clip(bendt/hy,-1,1))
            edge=np.abs(u)
            face-=np.clip((edge-.88)*9,0,1)*np.where(u>0,1.12,.22)
            face+=.34*np.cos(tt*.14+u)+.19*np.cos(tt*.31-6*u)
        col=paint(p,strata,tt,face,.19 if level==1 else .03)
        if level==2:
            # Tiny amount of sand-colored bounce low in the shade.
            for k in range(1,5):
                mask=m&(np.ceil(np.clip((t-.69)/.28,0,1)*4)==k)
                if mask.any():
                    col[mask]=np.rint(col[mask]*(1-k*.088)+np.array(p.dust)*(k*.088))
        if stage:
            # After water erosion, a few fine lines within the massive beds survive in sheltered hollows.
            sheen=np.sin(tt*.55+.4*np.sin(12*u)+np.sin(tt*.07+u*5))
            thin=m&(sheen>.66)&(np.sin(tt*.10+u*2)>.36)&(noise>.37)
            col[thin]=np.rint(col[thin]*.89+np.array(p.fam['ochre'][3])*.11)
        if stage:
            # Cross beds dip into the host bed, die out on one side, and are cut off by a later flood.
            # They stay sparse except on the hard projecting shoulders.
            window=np.sin(tt*.101+.51*np.sin(u*4))+.37*np.cos(u*6+phase)+.28*np.sin(t*17+i)
            fine=tt*.94+6.8*np.sin(u*2+t*1.2+phase)+.99*np.cos(u*9)
            for pattern,alpha,target in [(np.cos(fine)>.78,.22,p.fam['ochre'][3]),
                                          (np.cos(fine+.99)>.82,.17,p.fam['rust'][0])]:
                spots=m&pattern&(window>.48)&(noise>.34)
                col[spots]=np.rint(col[spots]*(1-alpha)+np.array(target)*alpha)
            # Sheltered pocks cut small irregular pockets with darker ceilings and a reflected lower lip.
            for j in range(15 if level==2 else 9):
                ax=rs.uniform(-.96,.91);ay=rs.uniform(.10,.88)
                wide=rs.uniform(.041,.13); tall=rs.uniform(.009,.031)
                ux=(u-ax)/wide
                uy=(t-ay)/tall+.32*ux+.18*ux**2
                shape=ux**2+uy**2+.16*np.cos(ux*5+j)
                cut=m&(shape<1)
                lipmask=m&(shape>=1)&(shape<1.6)&(uy>.4)
                col[cut]=np.rint(col[cut]*.72+np.array(p.fam['plum'][0])*.28)
                col[lipmask]=np.rint(col[lipmask]*.80+np.array(p.sand[3])*.20)
        a[m,:3]=col[m];a[m,3]=255
    # Gravel bench grounding the walls.
    col=[mix(tuple(p.soil[2]),p.dust,.51),mix(tuple(p.sand[2]),p.dust,.61),mix(tuple(p.mud[1]),p.dust,.32)]
    footnoise=C.smooth1d(W,np.random.default_rng(900+level),95,2.8)
    floorline=floorline+np.rint(footnoise).astype(int)
    v=Y-floorline
    for lo,hi,k in [(0,2,1),(2,6,0),(6,300,2)]:
        m=(v>=lo)&(v<hi)
        a[m,:3]=col[k];a[m,3]=255
    if stage:
        im=Image.fromarray(a);d=ImageDraw.Draw(im)
        rng=Random(823*level)
        xs=[13,35,61,177,185,273,308,335,389,477,501,566,647,661,723,812,879,904] if level==2 else [46,72,142,218,265,359,391,453,572,582,702,772,836,881]
        for xx in xs:
            x=xx+rng.randrange(-8,9);y=floorline[0,x%W]+rng.randint(0,5)
            w=rng.randrange(9,34);h=rng.randrange(2,9)
            tilepoly(d,[(x-w,y),(x-w*.60,y-2),(x-w*.25,y-h),(x+w*.06,y-h+1),(x+w*.44,y-2),(x+w,y+1)],col[0])
            tilepoly(d,[(x-w,y),(x-w*.60,y-2),(x-w*.25,y-h),(x+w*.06,y-h+1),(x-w*.20,y-h+3)],col[1])
        for cx in ([46,346,682,905] if level==2 else [163,463,772]):
            for j in range(rng.randrange(3,8)):
                x=cx+rng.randint(-31,32);y=floorline[0,x%W]+rng.randrange(1,8)
                w=rng.randrange(4,18);h=rng.randrange(2,9)
                tilepoly(d,[(x-w,y),(x-w*.55,y-h*.54),(x,y-h),(x+w*.43,y-h*.91),(x+w,y),(x+w*.24,y+1)],tuple(p.soil[1]))
                tilepoly(d,[(x-w,y),(x-w*.55,y-h*.54),(x,y-h),(x+w*.43,y-h*.91),(x+w*.07,y-h*.50)],tuple(p.soil[3]))
        a=np.array(im)
    return a


def sunlight(a,p,level):
    # Rock receives a low oblique shaft from the left; the next wall occludes it.
    center=X-1.39*Y
    f=np.maximum.reduce([np.exp(-((circ(center,c))/(18+.073*Y))**4) for c in (50,497,750)])
    local=np.ceil(f*np.clip(1.05-Y/400,.24,1)*4)/4
    # Leave graduated dusty edges; one brighter seam within each shaft.
    local[f<.08]=0
    for k in (1,2,3,4):
        m=(local==k/4)&(a[...,3]>0)
        a[m,:3]=np.rint(a[m,:3]*(1-k*.077)+np.array(lc(.938,.068,73))*k*.077)
    return a


def build(variant,stage):
    p=C.Pal(variant);main,front=slot_ground(p,variant,stage)
    middle=flank(p,1,variant,stage)
    near=flank(p,2,variant,stage)
    if variant=='bright':middle=sunlight(middle,p,1)
    return dict(sky=C.sky(p,1),ridge=C.ridge(p,1),distant=C.distant(p,1),
                far=background(p,stage),midfar=pack(middle),mid=pack(near),main=pack(main),front=pack(front))


def slot_ground(pal,variant,stage):
    """峡缝底部的软沙、回流水痕和倾向一致的冲积扁石；漂木楔在两块石头之间。"""
    import numpy as np
    from PIL import Image,ImageDraw
    import canyon_art as C
    x=np.arange(C.W); yy,xx=np.mgrid[:270,:C.W]
    top=np.rint(C.ground_y(x)).astype(int); depth=yy-top
    rng=np.random.default_rng(60281)
    main,front=C.Layer(),C.Layer()
    def fill(layer, mask, c):
        layer.a[mask]=tuple(c)+(255,)
    def patch(layer, pts, c):
        px,py=zip(*[(int(round(x)),int(round(y))) for x,y in pts])
        x0,x1=min(px),max(px); y0,y1=min(py),max(py)
        b=Image.new("RGBA",(x1-x0+1,y1-y0+1)); d=ImageDraw.Draw(b)
        d.polygon([(a-x0,b-y0) for a,b in zip(px,py)],fill=tuple(c)+(255,))
        layer.paste(np.array(b),x0,y0)
    def blend(a,b,t):
        return C.mixc(a,b,t)
    # 被溪水侧蚀的浅岸，沙沿不像一条水平跑道，风影断开向右散去。
    noise=C.vnoise2(270,960,7,33,rng,wrap=True)
    wv=np.sin(2*np.pi*x/96+0.3)+.8*np.sin(2*np.pi*x/160)+.4*np.cos(2*np.pi*x/24)
    cut=np.rint(8+2.3*wv).astype(int)
    lamina=depth-cut[None,:]+3*np.sin(2*np.pi*xx/120+.2)+1.6*np.sin(2*np.pi*xx/192)
    fill(main,depth>=0,pal.soil[2])
    for n in range(7):
        L=n*5.1+1.3
        col=blend(pal.fam[("ochre","rust","plum","rust","ochre","rust","plum")[n]][1+(n%2)],pal.soil[2],.72)
        fill(main,(depth>=cut)&(lamina>L+noise*2.1),col)
    fill(main,(depth>=0)&(depth<cut),pal.sand[2])
    fill(main,(depth>=0)&(depth<cut*.45),pal.sand[3])
    fill(main,(depth==0)&(noise>.46),pal.sand[4])
    def gy(x):return int(top[int(x)%960])
    # 几片正在被沙掩埋的旧泥壳，与深层中更老的砾石层错开。
    for j in range(28 if stage else 10):
        z=int(rng.integers(960)); w=int(rng.integers(9,38)); y=gy(z)+int(rng.integers(4,19))
        patch(main,[(z-w,y),(z-w*.28,y-2),(z+w*.19,y-2),(z+w*.37,y-1),
                    (z+w,y-2),(z+w*.63,y+1),(z+w*.11,y+2)],blend(pal.soil[3],pal.sand[3],.57))
    if stage:
        C._bank_cobbles(main,pal,top,rng)
    def slab(layer,cx,base,w,h,seed,shade=False):
        rr=np.random.default_rng(seed)
        shoulders=[rr.uniform(-.13,.08),rr.uniform(-.12,.11)]
        pts=[(-.55,.02),(-.54,-.21),(-.4,-.47),(-.27+shoulders[0],-.84),
             (.13+shoulders[1],-1),(.28,-.76),(.43,-.63),(.56,-.13),(.45,.02)]
        def loc(p):return [(cx+u*w,base+v*h) for u,v in p]
        fam=pal.fam[("rust","ochre","plum","cream")[seed%4]]
        ramp=[blend(c,pal.front[i*3//4],.79) for i,c in enumerate(fam)] if shade else fam
        patch(layer,loc(pts),ramp[1])
        patch(layer,loc(pts[:5]+[(.34,-.61),(-.14,-.51),(-.35,-.25)]),ramp[3])
        patch(layer,loc(pts[2:5]+[(.06,-.84),(-.24,-.64)]),ramp[4])
        patch(layer,loc([(.29,-.75),(.49,-.52),(.56,-.13),(.39,-.17),(.19,-.46)]),ramp[0])
        if w>=19:
            patch(layer,loc([(-.48,-.19),(-.27,-.39),(.15,-.49),(.29,-.45),(.02,-.39),(-.28,-.29)]),ramp[2])
    def wood(z,y,w,h,reverse=1):
        def form(q,c):
            patch(main,[(z+reverse*u*w,y+v*h) for u,v in q],c)
        # 树芯被磨平，根叉的一侧削短，短分枝自芯部伸出。
        bark=pal.twig; bleached=blend(pal.mud[1],pal.twig[3],.44)
        form([(-.52,.02),(-.45,-.13),(-.31,-.22),(-.06,-.39),(.16,-.62),
              (.49,-.78),(.52,-.68),(.23,-.46),(.10,-.23),(-.21,-.10),(-.37,.04)],bark[0])
        form([(-.48,-.07),(-.31,-.23),(-.04,-.42),(.13,-.61),(.45,-.75),(.35,-.63),
              (.12,-.44),(-.09,-.27),(-.31,-.15)],bleached)
        form([(-.07,-.32),(-.16,-.61),(-.18,-.94),(-.135,-.75),(-.095,-.64),(-.02,-.41)],bark[1])
        form([(-.16,-.62),(-.26,-.70),(-.31,-.9),(-.24,-.76),(-.15,-.69)],bark[2])
        form([(.27,-.54),(.35,-.92),(.40,-1.0),(.37,-.79),(.34,-.58)],bark[2])
    if stage:
        patch(main,[(330,gy(330)+1),(354,gy(354)),(374,gy(374)+1),(342,gy(342)+3)],blend(pal.soil[0],pal.soil[2],.49))
        wood(352,gy(352)-1,60,23)
        patch(main,[(335,gy(352)-6),(346,gy(352)-10),(351,gy(352)-11),(342,gy(352)-7)],pal.twig[3])
        wood(789,gy(789),32,10,-1)
    for i,(z,w,h) in enumerate([(63,25,9),(75,12,6),(130,7,3),(326,19,8),(379,16,7),
                                  (524,15,4),(584,27,10),(602,7,3),(755,11,4),(801,19,8),(918,22,9)]):
        slab(main,z,gy(z)+1,w,h,i+33)
    if stage:
        for z in (67,345,533,580,778,924):
            for j in range(5):
                pos=z+int(rng.normal(0,12)); w=int(rng.integers(3,8))
                C.place(main,C.pebble(w,max(2,w//2),z+19*j,pal),pos,gy(pos)+1)
    # 急流冲走细砂，在近侧剩下叠瓦状的扁砾，倾向溪流下游。
    for i,(z,w,h) in enumerate([(20,71,20),(62,40,15),(78,21,8),(310,52,14),
                                  (542,84,24),(573,36,16),(724,26,10),(890,46,15),(915,22,10)]):
        slab(front,z,273,w,h,831+i,True)
    return Image.fromarray(main.a),Image.fromarray(front.a)
def main():
    ap=argparse.ArgumentParser()
    group=ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--thumbs",action="store_true")
    group.add_argument("--preview",action="store_true")
    group.add_argument("--review",choices=("r1_before","r1_after","r2_before","r2_after"))
    ap.add_argument("--check",action="store_true")
    args=ap.parse_args()
    PV.mkdir(parents=True,exist_ok=True)
    (PV/".gdignore").touch()
    if args.thumbs:
        for variant in ("mid","bright"):
            ls=build(variant,0)
            guarded(frame(ls,0),PV/"thumbs"/f"thumb_{variant}.png",True)
        return
    ls=build("bright",1)
    if args.check:
        for k,layer in ls.items():
            assert layer.a.shape==(H,480 if k=="sky" else W,4),k
            assert set(np.unique(layer.a[...,3]))<={0,255},k
        issues=floating(ls)
        assert not any(issues.values()),issues
        for cam in CAM:
            rows=check_image(np.array(frame(ls,cam).convert("RGBA")),"block_room")
            print(report(rows,f"cam {cam}"))
            assert all(row["level"]!="FAIL" for row in rows)
    if args.preview:
        for k,layer in ls.items():
            guarded(Image.fromarray(layer.a),OUT/f"{k}.png")
    for cam in CAM:
        im=frame(ls,cam)
        if args.review:
            guarded(im.resize((1920,1080),NEAR),PV/"selfcheck"/f"{args.review}_cam_{cam}.png",True)
        else:
            guarded(im,PV/f"final_cam_{cam}.png")
            if cam==0: guarded(im.resize((1920,1080),NEAR),PV/"final_1920.png")
if __name__=="__main__": main()

