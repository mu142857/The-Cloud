"""雪原冰脉城。上方冰光照进浴场后室，沿白瓷炉、热管和融冰罐转暖。剖面三层，从背冰到设备至近槽。
指定 AI Oscar Python，--design / --thumbs / --review / --preview --check。选很亮档。"""
from pathlib import Path
import argparse, math,sys,json
from random import Random
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,"/Users/jiamulin/Desktop/程序programs/AI Oscar")
import oscarkit
from oscarkit.palette import from_lch
from oscarkit.checks import check_image,report
from snowfield_art import components,chen_frame
ROOT=Path(__file__).resolve().parents[1]
NAME='snow_heat'
OUT=ROOT/'art'/NAME;P=OUT/'_preview';DS=OUT/'_design'
W=720;H=270
S={'back':(.38,.38),'main':(1.,1.),'front':(1.16,1.12)}
def size(k):
    a,b=S[k];return math.ceil(480+(W-480)*a),math.ceil(270+(H-270)*b)
def c(L,C,h):return tuple(int(x) for x in from_lch(L,C,h))+(255,)
def mk(L,C,h,T):return [c(L+i*T,C+.009*math.sin(i*.25),h+i*3.3) for i in range(13)]
ICE=mk(.27,.034,280,.054);IRON=mk(.16,.024,265,.050);EN=mk(.25,.032,267,.052);COP=mk(.235,.055,310,.049);SUN=mk(.32,.055,34,.047)
def poly(d,p,v):d.polygon([(round(x),round(y)) for x,y in p],fill=v)
def ln(d,p,v,w=1):d.line([(round(x),round(y)) for x,y in p],fill=v,width=w,joint='curve')
def rect(d,a,v):d.rectangle(tuple(round(q) for q in a),fill=v)
def el(d,x,y,rx,ry,v):d.ellipse(tuple(round(q) for q in (x-rx,y-ry,x+rx,y+ry)),fill=v)
def cv(a,b,c1,z,n=22):
    return [((1-t)**3*a[0]+3*t*(1-t)**2*b[0]+3*t*t*(1-t)*c1[0]+t**3*z[0],(1-t)**3*a[1]+3*t*(1-t)**2*b[1]+3*t*t*(1-t)*c1[1]+t**3*z[1]) for t in np.linspace(0,1,n)]
def riv(d,x,y,sz=2,p=IRON):
    el(d,x,y,sz+1,sz+1,p[2]);el(d,x,y-1,sz,sz,p[6]);ln(d,[(x,y-1),(x+sz-1,y-2)],p[9])
def beam(d,ps,w,p=IRON):
    ln(d,ps,p[2],w);ln(d,[(x,y-1) for x,y in ps],p[5],max(2,w-3));ln(d,[(x+1,y-2) for x,y in ps],p[8],max(1,w//6))
def ladder(d,x,top,bot):
    for u in (x-6,x+6):rect(d,(u-1,top-3,u+1,bot),IRON[2]);ln(d,[(u+1,top-3),(u+1,bot-2)],IRON[7])
    for y in range(top+4,bot-2,9):rect(d,(x-6,y,x+6,y+2),IRON[4]);ln(d,[(x-4,y),(x+4,y)],IRON[8])
def deck(d,pts,p=IRON):
    poly(d,pts+[(x,y+8+(i%2)*2) for i,(x,y) in reversed(list(enumerate(pts)))],p[2]);ln(d,pts,p[7],3)
def portal(d,x,y,w,h,p=IRON,shape=0):
    coords=[(x-w//2,y),(x-w//2,y-h+10),(x-w//2+8,y-h),(x+w//2-5,y-h),(x+w//2,y-h+5),(x+w//2,y)]
    poly(d,coords,p[4]);px=[(i+(4 if i<x else -4),min(y,j+4)) for i,j in coords];poly(d,px,p[8]);px=[(i+(3 if i<x else -3),min(y,j+3)) for i,j in px];poly(d,px,p[1])
    if shape==0:
        rect(d,(x-w//2+10,y-h+11,x+2,y-2),p[4]);ln(d,[(x-1,y-h+11),(x-1,y-3)],p[6],2);ln(d,[(x-6,y-20),(x-1,y-21)],p[9],2)
    if shape==1:
        for xx in (x-5,x+6):ln(d,[(xx,y-2),(xx,y-h+14)],p[6],2)
        for yy in range(y-h+18,y-3,9):ln(d,[(x-5,yy),(x+6,yy)],p[6],2)
def spec():
    return dict(size=[W,H],spawn='city',nodes=N,paths=[dict(a=a,b=b,kind=k,points=[N[a]]+VIA.get((a,b),[])+[N[b]]) for a,b,k in E],doors=[dict(at=a,to=b,entry=k) for a,b,k in DO],layers=[dict(name=k,speed=s) for k,s in S.items()],actions=ACT,effects=FX)
def design():
    db=spec();(OUT/'walk.json').write_text(json.dumps(db,indent=2)+'\n')
    im=Image.new('RGB',(W,H),'#d8cedc');d=ImageDraw.Draw(im);blocks(d)
    for e in db['paths']:ln(d,e['points'],'#fff0be',3)
    for x,y in N.values():el(d,x,y,3,3,'#e68260')
    im.save(DS/'布局.png')
def thumbs():
    for light in (False,True):
        im=Image.new('RGB',(240,135),ICE[8 if light else 6]);d=ImageDraw.Draw(im);study(d,light)
        im.resize((480,270),Image.Resampling.NEAREST).save(P/'thumbs'/('thumb_bright.png' if light else 'thumb_mid.png'))
def compile_layers():
    return {'back':back(),'main':main(),'front':front()}
def frame(ll,name):
    cx,cy,hx,hy=CAM[name];im=Image.new('RGBA',(480,270))
    for k,(sx,sy) in S.items():
        if k=='front':
            d=ImageDraw.Draw(im);el(d,hx-cx,hy-cy+1,11,2,IRON[3]);im.alpha_composite(Image.fromarray(chen_frame(7)),(hx-cx-28,hy-cy-56))
        x,y=round(sx*cx),round(sy*cy);im.alpha_composite(ll[k].crop((x,y,x+480,y+270)))
    return im
def checks(ll,ff):
    for n,v in ll.items():
        a=np.asarray(v)[...,3];assert set(np.unique(a))<={0,255} and v.size==size(n)
        if n=='back':assert a.min()==255;continue
        lab,nn=components(a>0,False);edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])));outside=[i for i in range(1,nn+1) if i not in edge]
        ns=[(np.count_nonzero(lab==i),tuple(np.argwhere(lab==i)[0])) for i in outside];print(n,'悬空',ns);assert not outside
    for k,im in ff.items():print(k,report(check_image(np.asarray(im),'block_room')))
def run():
    arg=argparse.ArgumentParser();arg.add_argument('--design',action='store_true');arg.add_argument('--thumbs',action='store_true');arg.add_argument('--preview',action='store_true');arg.add_argument('--review');arg.add_argument('--check',action='store_true');a=arg.parse_args()
    if a.design:design();return
    if a.thumbs:thumbs();return
    ll=compile_layers();ff={k:frame(ll,k) for k in CAM}
    if a.review:
        for k,v in ff.items():v.resize((1920,1080),Image.Resampling.NEAREST).save(P/'selfcheck'/f'{a.review}_{k}.png')
    if a.preview:
        for k,v in ll.items():v.save(OUT/(k+'.png'))
        for k,v in ff.items():v.save(P/('final.png' if k=='entry' else 'final_'+k+'.png'))
        ff['entry'].resize((1920,1080),Image.Resampling.NEAREST).save(P/'final_1920.png')
        rt=Image.new('RGBA',(W,H),ICE[7]);rt.alpha_composite(ll['main']);d=ImageDraw.Draw(rt)
        for e in spec()['paths']:ln(d,e['points'],SUN[12],2)
        for v in N.values():el(d,*v,4,4,SUN[10])
        rt.thumbnail((720,540));rt.save(P/'路线.png')
    if a.check:checks(ll,ff)
N={'city':[48,214],'hall':[194,214],'heel':[330,214],'landing':[330,135],'valve':[402,135],'end':[520,214],'pit':[607,238],'ladder':[666,238]}
E=[('city','hall','walk'),('hall','heel','walk'),('heel','end','walk'),('heel','landing','ladder'),('landing','valve','platform'),('end','pit','stairs'),('pit','ladder','walk')]
VIA={('end','pit'):[[546,221],[579,232]]}
DO=[('city','snow_spindle','heat'),('ladder','snow_power','heat')]
ACT=[{'at':'valve','flag':'coldheat'}];FX=[{'kind':'heater','p':[418,123],'size':[12,6]}]
CAM={'entry':(0,0,194,214),'valve':(130,0,402,135),'well':(240,0,607,238)}
def blocks(d):
    poly(d,[(19,206),(26,76),(102,38),(302,20),(524,34),(666,72),(699,122),(696,246),(596,250),(493,224),(25,225)],'#786a82')
    el(d,262,131,115,74,'#aaa1b2');rect(d,(338,119,451,135),'#97858a');el(d,578,174,56,53,'#8c899b')
    deck(d,[(0,214),(520,214),(607,238),(700,238)])
def study(d,b):
    t=1 if b else 0
    poly(d,[(0,70),(17,26),(74,12),(172,8),(224,21),(240,38),(240,119),(0,119)],ICE[5+t])
    el(d,121 if b else 102,65,68,43,EN[8+t]);el(d,115,63,52,35,ICE[9+t])
    for x,y in [(76,52),(86,40),(107,32),(125,32)]:ln(d,[(120,70),(x,y)],IRON[5],2)
    rect(d,(4,76,27,107),IRON[3]);el(d,204,49,16,16,COP[5]);el(d,204,49,10,10,ICE[6+t]);ln(d,[(190,67),(224,67)],IRON[4],3);ln(d,[(0,106),(240,106)],IRON[3],4)
if __name__=='__main__' and ('--design' in sys.argv or '--thumbs' in sys.argv):run();sys.exit()
def blank(k):return Image.new('RGBA',size(k))
def icewall(k,top,bottom,seed):
    sz=size(k);ww,hh=sz;Y,X=np.mgrid[:hh,:ww];r=random=Random(seed)
    t=.9*np.cos(X*.0101-Y*.004)+1.13*np.sin(X*.020+Y*.009)+.45*np.sin(X*.031-Y*.026)
    v=np.clip(np.rint(bottom+(top-bottom)*(1-Y/hh)+t*.53),1,12).astype(int)
    a=np.asarray([ICE[i] for i in range(13)],np.uint8)[v];im=Image.fromarray(a);d=ImageDraw.Draw(im)
    for j in range(34):
        x=r.randrange(ww+45)-15;y=r.randrange(hh+50)-18;w=r.randint(12,102);h=r.randint(4,29)
        n=int(v[max(0,min(y,hh-1)),max(0,min(x,ww-1))]);q=min(11,max(1,n+r.choice([-1,1])))
        poly(d,[(x-w,y+2),(x-w*.24,y-h),(x+w*.32,y-h*.82),(x+w,y-h*.3),(x+w*.41,y-1),(x+w*.27,y+4),(x-w*.48,y+6)],ICE[q])
    for i in range(11):
        x=r.randint(16,ww-16);y=r.randint(0,hh-40);ln(d,[(x-18,y),(x,y+8),(x+7,y+9),(x+10,y+17),(x+22,y+22)],ICE[max(1,int(v[y,x])-1)])
    return im
def ore(d,x,y,w,h,seed):
    r=Random(seed);ps=[(x,y),(x+w*.12,y-h*.65),(x+w*.38,y-h),(x+w*.63,y-h*.83),(x+w*.73,y-h*.91),(x+w*.92,y-h*.56),(x+w,y-1)]
    poly(d,ps,ICE[7]);poly(d,[ps[i] for i in [0,1,2,3]]+[(x+w*.42,y-h*.36)],ICE[10])
    poly(d,[ps[i] for i in [3,4,5,6]]+[(x+w*.61,y-h*.30)],ICE[9]);ln(d,[ps[2],(x+w*.46,y-h*.52),(x+w*.56,y-h*.42)],ICE[11])
def pipe(d,pts,w,p=IRON):
    ln(d,pts,p[2],w);ln(d,[(x+1,y-1) for x,y in pts],p[4],max(w-3,2));ln(d,[(x+2,y-2) for x,y in pts],p[6],max(w*.48//1,2).__int__());ln(d,[(x+2,y-3) for x,y in pts],p[8],max(1,w//9))
def ring(d,x,y,r,p,open_,spokes=5):
    for rad,idx in [(r,2),(r-2,6),(r-4,8),(r-5,3)]:el(d,x,y,rad,rad,p[idx])
    el(d,x,y,r-7,r-7,open_)
    for i in range(spokes):
        a=math.pi*(i*2/spokes+.16)
        ln(d,[(x,y),(x+(r-4)*math.cos(a),y+(r-4)*math.sin(a))],p[4],3)
    el(d,x,y,4,4,p[2]);el(d,x+1,y-1,3,3,p[7])
def tag(d,x,y,kind,p=IRON):
    poly(d,[(x-8,y-6),(x+6,y-6),(x+9,y-3),(x+9,y+7),(x-9,y+7),(x-9,y-4)],p[3]);rect(d,(x-7,y-4,x+6,y+5),p[8])
    if kind=='heat':
        for i,h in [(-3,4),(0,6),(3,4)]:ln(d,[(x+i-1,y+2),(x+i,y),(x+i-1,y-1),(x+i,y+2-h)],p[3])
    elif kind=='power':
        poly(d,[(x+1,y-4),(x-3,y+1),(x,y+1),(x-1,y+4),(x+4,y-1),(x+1,y-1)],p[2])
    elif kind=='mine':
        ln(d,[(x-4,y-2),(x+1,y-3),(x+4,y-1)],p[2],2);ln(d,[(x+1,y-2),(x-1,y+3)],p[2],2)
    elif kind=='waste':
        rect(d,(x-3,y-2,x+2,y+2),p[2]);ln(d,[(x-5,y+3),(x+4,y+3)],p[3])
def gasket(d,x,y,w,h,p=IRON):
    rect(d,(x-w,y-h,x+w,y+h),p[2]);rect(d,(x-w+2,y-h+1,x+w-1,y+h-2),p[5]);ln(d,[(x+w-2,y-h+1),(x+w-2,y+h-2)],p[8],2)
def lamp(d,x,y,p=IRON):
    ln(d,[(x-5,y-10),(x-5,y-7),(x,y-7),(x,y-3)],p[4],2);el(d,x,y,6,3,p[4]);el(d,x,y+3,4,5,SUN[8]);rect(d,(x-6,y-1,x+6,y+1),p[5]);ln(d,[(x-4,y+2),(x-3,y+8),(x+2,y+8),(x+4,y+2)],p[3]);ln(d,[(x-1,y+2),(x-1,y+6)],SUN[11])
def back():
    im=icewall('back',10,6,416);d=ImageDraw.Draw(im)
    for x,y,ww in [(39,169,109),(202,108,134),(395,151,108)]:
        ps=cv((x-ww,y+30),(x-ww,y-75),(x+ww*.65,y-108),(x+ww,y-42))
        ln(d,ps,ICE[7],8);ln(d,ps,ICE[9],3)
    return im
def furnace(d):
    # Porcelain boiler: surface bands follow the section of the shell, keeping its centre quiet.
    x,y=65,47
    for idx,pts in [(2,[(143,199),(145,111),(171,72),(219,52),(303,48),(355,62),(380,91),(384,168),(371,198),(345,211),(163,211)]),(5,[(151,185),(153,111),(179,77),(223,58),(306,55),(347,67),(370,93),(374,160),(360,186),(342,199),(166,200)]),(8,[(153,159),(158,105),(184,76),(228,59),(307,57),(345,71),(358,86),(361,127),(347,153),(327,176),(180,185),(162,180)]),(10,[(166,127),(169,104),(190,80),(236,63),(294,61),(320,65),(331,73),(316,98),(275,123),(223,142),(179,150)]),(11,[(202,81),(237,67),(277,64),(297,66),(279,75),(228,91),(205,94)])]:
        poly(d,pts,EN[idx])
    for a in [0,1,2]:
        off=a*45
        pts=cv((172+off,187),(168+off,147),(178+off,83),(221+off,56))
        ln(d,pts,EN[6],2);ln(d,[(x+2,y) for x,y in pts[3:]],EN[9])
    # End band, flanged to the right, magnesium pressure dial and capillary thermometer.
    for px,h in [(335,112),(350,98)]:
        pts=cv((px,69),(px+25,86),(px+24,149),(px-8,182));ln(d,pts,IRON[4],5);ln(d,[(x+1,y-1) for x,y in pts],IRON[7],2)
    for px,py in [(163,152),(179,84),(304,63),(343,171),(353,156),(346,78)]:riv(d,px,py,2,EN)
    # Wide face of the melting tray must show ice in liquid, not a blank display screen.
    poly(d,[(220,110),(230,99),(290,91),(307,98),(312,127),(302,141),(231,153),(219,147)],IRON[3])
    poly(d,[(225,110),(235,103),(289,97),(303,101),(305,125),(298,135),(233,146),(224,140)],IRON[6])
    poly(d,[(229,111),(237,106),(287,100),(299,103),(300,124),(295,131),(235,141),(229,137)],IRON[2])
    ore(d,232,132,34,21,450);ore(d,261,125,32,15,529);ln(d,[(230,133),(246,133),(268,129),(294,127)],ICE[9],2)
    for xx,yy in [(220,138),(228,107),(298,97),(302,131)]:riv(d,xx,yy,1)
    # Wide bellows feed the thermal jacket through the ground.
    for xx in (186,295):
        pipe(d,[(xx,244),(xx,193),(xx+6,184)],18,IRON)
        for yy in (202,213,221):gasket(d,xx,yy,12,2)
def review_one(d):
    # Land the two outlet runs against flanged sockets before anyone reaches them.
    for x,y,k in [(119,38,-1),(579,64,1)]:
        el(d,x+k*4,y,9,14,IRON[4]);el(d,x+k*3,y,6,11,IRON[7]);gasket(d,x,y,2,9,COP)
        for yy in (y-10,y+10):riv(d,x+3*k,yy,1)
    # Water skin and glazed lower lip, the melting front visible below the broadest ice chunk.
    poly(d,[(229,131),(242,130),(256,132),(270,128),(282,127),(299,124),(294,131),(233,141)],EN[6]);ln(d,[(229,131),(242,130),(257,131),(273,127),(287,127),(298,124)],ICE[10])
    for x,y in [(237,134),(264,131),(278,130),(285,128)]:el(d,x,y,1,1,ICE[9])
    ln(d,[(220,144),(226,150),(235,151),(302,139)],EN[9],2);ln(d,[(290,110),(285,116),(286,120)],ICE[11])
    # Block of cast iron seals the thermal bore to the floor.
    rect(d,(356,200,382,214),IRON[3]);gasket(d,370,202,15,4,COP);gasket(d,369,211,20,3)
    for x in (353,385):riv(d,x,211,2)
    for xx,yy in [(575,226),(619,237)]:
        poly(d,[(xx-3,210),(xx+4,210),(xx+6,yy),(xx+10,yy+1),(xx+10,yy+3),(xx-6,yy+3)],EN[4]);ln(d,[(xx+4,212),(xx+5,yy-2)],EN[8])
    rect(d,(590,151,605,163),EN[7]);el(d,598,161,7,3,EN[4]);rect(d,(597,144,598,160),COP[4]);el(d,598,150,3,3,SUN[8])
    pipe(d,[(600,215),(601,223),(611,228),(618,228)],6,EN);ring(d,618,228,8,COP,EN[4],3)
    # Work corner: wet bench nailed to the pipe wall; an actual covered basin underneath.
    beam(d,[(479,153),(532,151)],5);beam(d,[(482,164),(493,154)],4)
    for xx,hh in [(486,16),(504,9),(521,19)]:
        ln(d,[(xx,152),(xx,155),(xx+2,156),(xx,157+hh)],IRON[5],2);el(d,xx,158+hh,3,3,IRON[5]);el(d,xx-1,156+hh,1,2,ICE[6])
    poly(d,[(478,195),(516,195),(510,207),(502,212),(489,210)],EN[6]);ln(d,[(478,195),(493,193),(516,194)],EN[10],3)
    ln(d,cv((480,195),(478,175),(506,181),(514,194)),IRON[5],2);ln(d,[(487,200),(491,205),(498,206)],EN[8])

def review_two(d):
    # Short work towels share a rail. Stitch lines stop where a hem rolls out of the light.
    rect(d,(74,92,123,149),ICE[6]);ln(d,[(71,92),(89,90),(124,92)],IRON[5],3)
    for xx,w,hh,k in [(76,10,31,0),(88,16,46,1),(106,15,23,2)]:
        poly(d,[(xx,93),(xx+w,92),(xx+w-1,104),(xx+w+1,93+hh),(xx+w-4,94+hh),(xx+w-6,92+hh),(xx,93+hh),(xx+2,109)],ICE[8+k%2])
        ln(d,[(xx+w-2,96),(xx+w-3,105),(xx+w-2,89+hh)],ICE[6],2);ln(d,[(xx+1,91+hh),(xx+w-6,90+hh)],ICE[10])
    for x in (72,124):riv(d,x,93,1)
    # Restrict material detail to stress points; don’t stipple the whole barrel.
    for x,y,le in [(188,104,18),(248,71,31),(299,148,12),(237,151,18),(175,166,9)]:
        line_=cv((x,y),(x+4,y+4),(x+le*.65,y+1),(x+le,y+7))
        ln(d,line_,EN[6]);ln(d,[(x+le*.60,y+3),(x+le*.61,y+7),(x+le*.81,y+9)],EN[7])
    for x,y in [(196,76),(336,153),(172,182)]:
        poly(d,[(x-4,y),(x,y-3),(x+6,y-1),(x+8,y+4),(x+3,y+5),(x-4,y+2)],IRON[6]);riv(d,x+4,y,1);ln(d,[(x-3,y),(x,y-2)],EN[9])
    for x,y,h in [(222,149,12),(232,151,21),(301,138,14),(339,178,8)]:
        poly(d,[(x-1,y),(x+3,y),(x+2,y+5),(x+1,y+h),(x,y+h-2)],EN[5])
    # Cold branch has an ice collar under the roof, warm branch is patched in three materials.
    for x,y,h in [(445,43,11),(453,45,7),(445,67,9)]:
        poly(d,[(x-3,y),(x+4,y-2),(x+5,y+2),(x+1,y+h),(x,y+4),(x-2,y+4)],ICE[9]);ln(d,[(x+3,y),(x+1,y+h-2)],ICE[11])
    for x,y,w,rot in [(460,82,11,-2),(509,63,16,-3),(534,63,9,1)]:
        poly(d,[(x-w//2,y-6),(x+w//2,y-8+rot),(x+w//2+1,y+6+rot),(x-w//2+1,y+8)],COP[5])
        for j in range(-w//2+2,w//2,4):ln(d,[(x+j,y-5),(x+j+3,y+5)],EN[8],2)
    # Small gauges are plumbed to the pipe on the other side of the handwheel.
    for x,y,r,theta in [(396,88,11,-.42),(465,107,8,-2.68)]:
        pipe(d,[(x,y+r+2),(x,y+r+10),(x+7,y+r+15),(x+7,y+r+23)],3,COP);el(d,x,y,r,r,IRON[5]);el(d,x+1,y-1,r-2,r-2,EN[10])
        d.arc((x-r+3,y-r+3,x+r-3,y+r-3),192,340,fill=IRON[5]);ln(d,[(x,y),(x+(r-3)*math.cos(theta),y+(r-3)*math.sin(theta))],COP[3],2);el(d,x,y,1,1,IRON[2])
    for j in range(9):
        x=521+j*9;y=214+round((x-520)*24/87)
        poly(d,[(x,y),(x+9,y),(x+10,y+3),(x,y+3)],EN[6]);ln(d,[(x+1,y),(x+7,y)],EN[9])
    for x in [542,549,556,567,573]:ln(d,[(x,227+(x-542)//4),(x+3,228+(x-542)//4)],IRON[2],2)
    for x,y in [(588,145),(600,159),(590,177),(603,184)]:ln(d,[(x,y),(x+4,y),(x+6,y-1)],ICE[9])
    ln(d,[(609,137),(608,145),(609,156)],ICE[11],2);ln(d,[(587,173),(593,174),(600,173)],EN[6])
    # drain shoe and gasket connect reservoir to the walking ledge
    for x in (575,619):rect(d,(x-5,224 if x==575 else 234,x+7,229 if x==575 else 238),IRON[4])

def main():
    im=blank('main');d=ImageDraw.Draw(im)
    # Exposed pressure chamber under the rough old ice ceiling, with actual daylit slots over the bath.
    top=[(0,32),(64,37),(98,28),(129,32),(167,26),(204,28),(247,20),(289,16),(351,23),(401,18),(438,28),(491,30),(559,38),(623,33),(687,52),(719,49)]
    poly(d,[(0,0),(719,0)]+top[::-1],ICE[5]);ln(d,top,ICE[9],3)
    shell=[(23,215),(24,100),(54,69),(101,61),(132,49),(170,53),(211,32),(374,28),(489,47),(565,41),(621,67),(685,74),(700,103),(701,238),(601,245),(508,221)]
    poly(d,shell,ICE[5])
    for x,y,w,h in [(32,79,85,124),(125,65,48,123),(387,59,108,143),(498,65,70,125)]:
        poly(d,[(x,y+7),(x+6,y),(x+w,y+1),(x+w-3,y+h),(x+1,y+h)],ICE[7])
        ln(d,[(x+w-3,y+2),(x+w-5,y+h-2)],ICE[5])
    # Arch mouth, side curtain and towel rail of the bath, separated from the work floor by a drain.
    portal(d,48,214,48,69,EN);tag(d,54,134,'heat',EN)
    rect(d,(74,91,124,150),EN[5])
    for xx in (79,89,99,111):poly(d,[(xx,95),(xx+8,94),(xx+6,134),(xx+9,143),(xx+1,143),(xx-1,134)],ICE[9-(xx%3)])
    ln(d,[(72,94),(88,91),(123,92)],EN[10],3)
    pipe(d,[(119,38),(154,38),(177,49),(246,49),(269,61)],12,COP)
    furnace(d)
    # A double Y junction. Two different diameters show which patron gets the flow.
    for pts,w in [([(369,208),(369,145),(392,118),(431,111)],22), ([(422,107),(455,84),(483,84),(508,64),(579,64)],19), ([(423,107),(449,68),(450,40)],11)]:pipe(d,pts,w,COP)
    for xx,yy,ww,hh in [(369,168,14,3),(369,179,14,3),(480,84,3,13),(554,64,3,13),(451,52,8,2)]:gasket(d,xx,yy,ww,hh,COP)
    ring(d,428,103,23,COP,ICE[6]);tag(d,463,50,'heat',IRON)
    for x,y,r in [(396,88,11),(465,107,8)]:
        pipe(d,[(x,y+16),(x,y+6)],5,IRON);el(d,x,y,r,r,IRON[4]);el(d,x+1,y-1,r-2,r-2,EN[10]);ln(d,[(x,y),(x+4,y-5)],COP[4],2)
    # Reservoir with bound glass sight tube, water mass stratified behind clear glass.
    for idx,ext in [(4,0),(7,4),(8,8)]:
        xx,yy=567+ext,118+ext;rect(d,(xx,yy,632-ext,219-ext),EN[idx]);el(d,600,yy,32-ext,10,EN[idx])
    rect(d,(584,133,612,200),IRON[5]);rect(d,(587,135,609,197),ICE[10]);rect(d,(587,161,609,197),EN[7]);ln(d,[(587,161),(595,160),(609,161)],ICE[11],2)
    for yy in (127,199):gasket(d,600,yy,33,3)
    pipe(d,[(630,187),(649,187),(655,195),(655,201)],8,EN);portal(d,666,238,47,49,IRON,1);tag(d,667,179,'power')
    beam(d,[(322,159),(355,138)],6);beam(d,[(426,160),(400,138)],7);deck(d,[(316,135),(448,135)]);ladder(d,330,135,214)
    pts=[(0,214),(518,214),(546,221),(579,232),(607,238),(719,238)]
    poly(d,pts+[(719,270),(0,270)],IRON[3]);ln(d,pts,EN[8],3)
    for xx in [47,128,279,359,501,638]:riv(d,xx,229+(15 if xx>550 else 0),2)
    lamp(d,502,115)
    review_one(d);review_two(d)
    return im
def front():
    im=blank('front');d=ImageDraw.Draw(im);pipe(d,[(-7,231),(26,231),(42,247),(42,271)],19)
    for x in (8,20):gasket(d,x,231,2,12)
    poly(d,[(537,270),(550,259),(579,257),(591,253),(624,253),(649,260),(699,254),(744,251),(758,270)],IRON[2])
    return im
if __name__=='__main__':run()
