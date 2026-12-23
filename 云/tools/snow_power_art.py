"""雪原冰脉城。发电洞横架的蜗壳和陡直闸刀。上层积霜，中层金属发蓝，下层集油呈深紫。洞壁、机组、近岩三层。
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
NAME='snow_power'
OUT=ROOT/'art'/NAME;P=OUT/'_preview';DS=OUT/'_design'
W=720;H=540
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
N={'city':[47,366],'left':[178,366],'shaft':[278,366],'stair':[355,366],'topstep':[460,247],'turn':[518,247],'switchdeck':[518,151],'master':[530,151],'upperfoot':[595,151],'heat':[595,72],'waste':[675,366],'pit':[178,496],'mine':[96,496],'oil':[285,496]}
E=[('city','left','walk'),('left','shaft','walk'),('shaft','stair','walk'),('stair','waste','walk'),('stair','topstep','stairs'),('topstep','turn','platform'),('turn','switchdeck','ladder'),('switchdeck','master','walk'),('master','upperfoot','walk'),('upperfoot','heat','ladder'),('left','pit','ladder'),('pit','mine','walk'),('pit','oil','walk')]
VIA={('stair','topstep'):[[388,330],[419,295]]};DO=[('city','snow_spindle','industrial'),('heat','snow_heat','ladder'),('waste','snow_waste','power'),('mine','snow_orefold','cart')]
ACT=[{'at':'master','flag':'poweroff'}];FX=[{'kind':'lamp','p':[544,124],'size':[9,6]}]
CAM={'entry':(0,157,199,366),'blade':(240,0,530,151),'drain':(22,270,202,496)}
def blocks(d):
    poly(d,[(0,296),(105,230),(207,191),(270,83),(357,55),(487,35),(650,48),(718,105),(719,0),(0,0)],'#988da6')
    el(d,295,250,121,114,'#777184');poly(d,[(290,136),(461,125),(461,205),(350,227)],'#777184')
    rect(d,(497,67,636,149),'#8a7f93');rect(d,(166,447,316,494),'#777889')
    for g in [[(0,366),(718,366)],[(90,496),(310,496)],[(458,247),(537,247)],[(499,151),(621,151)]]:deck(d,g)
def study(d,b):
    t=1 if b else 0;poly(d,[(0,65),(26,34),(97,20),(158,12),(240,24),(240,0),(0,0)],ICE[5+t])
    cx=142 if b else 111
    el(d,cx,63,59,53,IRON[4]);el(d,cx,63,47,41,ICE[7+t]);el(d,cx,63,38,32,IRON[3]);el(d,cx,63,8,8,ICE[7])
    for i in range(7):
        a=i*.898;ln(d,[(cx+8*math.cos(a),63+8*math.sin(a)),(cx+33*math.cos(a+.46),63+28*math.sin(a+.46))],ICE[7+t],4)
    rect(d,(0,108,239,111),IRON[3]);ln(d,[(178,105),(230,53)],IRON[5],4)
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
    im=icewall('back',9,6,802);d=ImageDraw.Draw(im)
    for x,y,h in [(18,119,144),(156,43,189),(368,53,190),(498,99,188)]:
        ps=cv((x,y+h),(x+8,y+95),(x-18,y+31),(x+22,y))
        ln(d,ps,ICE[4],12);ln(d,[(a+2,b-1) for a,b in ps],ICE[7],5)
    for y in (126,242,316):
        pts=cv((0,y),(123,y+64),(305,y+32),(581,y-27));ln(d,pts,ICE[5],2)
    return im
def turbine(d,cx,cy):
    # Alternator shell has a tangential exhaust, a missing inspection panel and a bent access tongue.
    shell=cv((cx-109,cy+85),(cx-139,cy+4),(cx-112,cy-102),(cx-33,cy-121))
    shell+=cv(shell[-1],(cx+17,cy-132),(cx+109,cy-104),(cx+159,cy-140))
    shell +=[(cx+178,cy-145),(cx+181,cy-82),(cx+93,cy-56),(cx+106,cy-7)]
    shell+=cv(shell[-1],(cx+113,cy+58),(cx+44,cy+104),(cx-9,cy+108))
    poly(d,shell,IRON[4]);ln(d,shell[:40],IRON[8],8);ln(d,shell[20:44],EN[9],3)
    for i in range(4):
        dx=i*13;beam(d,[(cx+97+dx,cy-113),(cx+99+dx,cy-81-i*3)],6)
    for rad,idx in [(111,3),(106,6),(101,8),(96,4),(89,2),(83,3)]:el(d,cx,cy,rad,rad*.90,IRON[idx])
    # Curved sickle blades; bases bolt onto the rotor, tips disappear into the dark throat.
    for i in range(15):
        a=i*math.tau/15+.06
        def radial(angle,rr):return (cx+math.cos(angle)*rr,cy+math.sin(angle)*rr*.90)
        root=radial(a,24);lead=cv(root,radial(a-.03,41),radial(a+.14,67),radial(a+.32,82),12)
        back_=cv(radial(a+.51,80),radial(a+.41,64),radial(a+.32,43),radial(a+.18,25),12)
        if i==11:
            poly(d,[root,radial(a+.06,46),radial(a+.13,42),radial(a+.22,48),radial(a+.26,35),back_[-1]],IRON[6]);continue
        idx=6+round(1.3*math.cos(a+.6))
        poly(d,lead+back_,IRON[idx]);ln(d,lead[2:10],IRON[min(11,idx+2)],2)
        poly(d,[back_[-1],lead[1],lead[6],back_[6]],IRON[max(3,idx-1)])
    for r,idx in [(27,3),(22,7),(17,4),(10,7),(6,3)]:el(d,cx,cy,r,r*.90,IRON[idx])
    for j in (1,3,6,8,10,13):
        a=j*math.tau/15;riv(d,cx+104*math.cos(a),cy+94*math.sin(a),2)
    # Cast-in-place mounting feet and graspable flange on either side.
    for xx,k in [(cx-68,-1),(cx+57,1)]:
        poly(d,[(xx-16,cy+72),(xx+9,cy+71),(xx+18,cy+94),(xx+24,cy+105),(xx+23,cy+115),(xx-25,cy+115),(xx-22,cy+105)],IRON[4])
        ln(d,[(xx+3,cy+79),(xx+12,cy+98),(xx+14,cy+108)],IRON[7],3);riv(d,xx+12,cy+110,2)
def review_one(d):
    # Dark bearing side, bright key and a slender pressure feed to the lower axle.
    x,y=293,252;el(d,x,y,14,13,IRON[3]);el(d,x+2,y-1,11,10,IRON[6])
    poly(d,[(286,253),(287,247),(291,243),(298,244),(302,251),(299,258),(292,260)],IRON[4]);poly(d,[(286,253),(287,247),(291,243),(298,244),(293,247)],IRON[8]);rect(d,(294,250,298,254),IRON[2])
    ln(d,cv((294,273),(320,293),(283,312),(318,330)),COP[6],3);gasket(d,315,328,4,2,COP)
    # Knife-switch handle is to the right of the operator; its copper cheeks are offset to show thickness.
    poly(d,[(558,99),(565,89),(580,81),(584,87),(570,100),(565,104)],COP[7]);ln(d,[(564,95),(577,84),(580,83)],COP[10],2);beam(d,[(578,80),(589,89)],8)
    for i,(x,h) in enumerate([(533,29),(560,41),(585,34)]):
        pipe(d,[(x+9,76-h),(x+21,62-h),(x+31,62-h),(x+40,52-h),(x+52,49-h)],4,IRON)
        riv(d,x+51,49-h,3)
    for x in (499,624):
        beam(d,[(x,74),(x,240),(x-8,362)],8,IRON)
        for y in (149,181,246):riv(d,x,y,2)
    deck(d,[(497,151),(637,151)]);deck(d,[(459,247),(539,247)]);ladder(d,518,151,247)
    # Two old shoeprints of heavy oil in the service basin, at the end of a soldered feed.
    pipe(d,[(283,372),(285,395),(268,409),(268,443)],6,COP)
    poly(d,[(208,455),(241,453),(274,452),(298,454),(292,460),(217,462)],IRON[3]);ln(d,[(213,457),(233,455),(245,456),(267,454)],COP[7],2)
    ln(d,[(269,443),(268,451)],COP[6]);poly(d,[(270,455),(277,450),(285,450),(279,456),(282,463),(276,468),(274,461)],COP[5]);ln(d,[(278,451),(283,451)],COP[8])
    pipe(d,[(254,484),(258,490),(270,493)],6,IRON);gasket(d,261,490,2,4)
    # Shift tags: a few taken; two can still be removed by a gloved hand.
    rect(d,(113,434,143,458),IRON[4]);rect(d,(116,437,140,454),IRON[6])
    for x,y,occupied in [(120,440,1),(128,440,0),(136,440,1),(120,449,0),(128,449,1),(136,449,1)]:
        rect(d,(x-2,y-1,x+3,y+3),IRON[3])
        if occupied:poly(d,[(x-1,y-1),(x+2,y-1),(x+3,y+2),(x,y+5),(x-1,y+3)],COP[8]);d.point((x,y),fill=IRON[4])
    ln(d,cv((138,456),(137,470),(151,469),(148,458)),IRON[4],2)

def review_two(d):
    # Unequal damage: low rim is oily and the open gap has a sheared tapered seat.
    d.arc((184,154,401,349),17,104,fill=IRON[3],width=4)
    d.arc((189,159,396,344),215,263,fill=IRON[9],width=2)
    for x,y,k in [(237,174,1),(324,163,-1),(375,196,1),(228,327,-1)]:
        poly(d,[(x-4,y),(x+1,y-2),(x+5,y),(x+3,y+3),(x-1,y+2),(x-3,y+4)],IRON[4]);ln(d,[(x-1,y-2),(x+2,y-1)],IRON[8])
    poly(d,[(287,208),(290,204),(291,207),(295,203),(295,209),(292,214)],EN[7]);riv(d,289,219,2)
    for x,w in [(105,11),(138,18)]:
        rect(d,(x,270,x+w,292),COP[6])
        for j in range(1,w-1,4):ln(d,[(x+j,271),(x+j+4,289)],EN[8],2)
        ln(d,[(x+w-2,285),(x+w+2,296),(x+w,299)],EN[6])
    pipe(d,[(150,296),(151,305),(159,309)],4,COP);ln(d,[(158,300),(158,316),(150,321)],IRON[4],2)
    poly(d,[(145,318),(162,318),(159,326),(151,328),(147,324)],IRON[5]);ln(d,[(145,318),(156,317),(162,318)],IRON[8])
    # Load meters: lift sheave, park light, gate, by three short bar lengths.
    for x,y,r in [(572,121,7),(587,127,5),(611,132,4)]:
        el(d,x,y,r,r,IRON[2]);el(d,x+1,y-1,r-2,r-2,EN[9]);ln(d,[(x,y),(x+2,y-3)],COP[4])
    poly(d,[(536,133),(540,127),(551,129),(550,134)],IRON[3]);ln(d,cv((548,130),(550,140),(555,137),(557,140)),COP[6]);rect(d,(556,138,560,142),COP[8])
    # The last cable passes behind the top landing hatch; its protected opening remains fully legible.
    portal(d,595,72,48,53,IRON,1);deck(d,[(578,72),(624,72)]);ladder(d,595,72,151)
    # Broad cast lip and deep oil traces down the face. Pads bridge the feet to the load-bearing rock.
    ln(d,[(209,459),(223,462),(250,463),(285,460),(299,456)],IRON[7],2)
    for x,h in [(223,11),(241,18),(278,13),(290,7)]:
        poly(d,[(x-1,460),(x+4,460),(x+3,464),(x+1,460+h),(x-1,458+h)],IRON[3]);ln(d,[(x+2,461),(x+1,457+h)],COP[5])
    for x in (220,280):rect(d,(x-6,492,x+7,496),IRON[4]);riv(d,x+4,492,1)
    # Pipe snakes across the bottom of the ice wall and exits through the rock, bolted to a strut.
    pipe(d,[(345,421),(362,427),(381,426),(395,439),(452,439),(474,454),(516,454)],9,IRON)
    for x,y in [(349,422),(383,430),(412,438),(507,454)]:gasket(d,x,y,2,7)
    for x,y,w,h in [(350,494,30,14),(364,492,16,18),(382,501,27,13),(433,507,24,8)]:
        poly(d,[(x-w*.5,y),(x-w*.26,y-h*.7),(x+1,y-h),(x+w*.4,y-h*.58),(x+w*.56,y)],ICE[5]);ln(d,[(x+1,y-h),(x+w*.37,y-h*.57),(x+w*.56,y-2)],ICE[8],2)

def main():
    im=blank('main');d=ImageDraw.Draw(im)
    rng=Random(1730)
    top=[(x,round(38+23*math.cos(x*.012)+8*math.cos(x*.034)+3*math.sin(x*.12))) for x in range(-3,726,4)]
    poly(d,[(0,0),(719,0)]+top[::-1],ICE[5]);ln(d,top,ICE[9],3)
    for x,y in top[4::17]:
        poly(d,[(x-7,y-2),(x+6,y-2),(x+5,y+7),(x+1,y+19),(x-2,y+6)],ICE[8]);ln(d,[(x+5,y),(x+3,y+9),(x+1,y+16)],ICE[10],2)
    # Broken left abutment holds the maintenance walk in the excavated ice, leaving an open cave behind the wheel.
    poly(d,[(0,81),(18,76),(36,99),(28,135),(47,162),(26,203),(48,242),(34,287),(41,368),(0,386)],ICE[5])
    poly(d,[(719,47),(699,44),(669,63),(678,116),(661,153),(688,191),(667,242),(694,277),(679,349),(687,380),(719,380)],ICE[6])
    pts=cv((-2,62),(154,112),(382,117),(549,70));ln(d,pts,IRON[4],3)
    for j in [2,5,7]:ln(d,[(q,r+j*2) for q,r in pts],IRON[5])
    # Ground-level helical intake and its service gauge.
    pipe(d,[(75,368),(75,309),(91,284),(182,281),(216,257)],29,COP)
    for x in (103,120,164):gasket(d,x,282,3,18,COP)
    turbine(d,293,252)
    portal(d,47,366,61,68,IRON);portal(d,675,366,62,69,IRON);tag(d,675,289,'waste')
    # Current bus and three porcelain bushings; their conductor hooks point into the real overhead lines.
    poly(d,[(506,146),(506,89),(521,68),(615,69),(626,90),(624,147)],IRON[4])
    rect(d,(514,91,618,142),IRON[5]);ln(d,[(516,89),(521,74),(612,74),(620,90)],IRON[8],2)
    for x,h in [(533,29),(560,41),(585,34)]:
        rect(d,(x-2,92-h,x+3,107),IRON[4])
        for j in range(4):el(d,x,91-j*(h/4),7-j*.65,3,EN[9]);ln(d,[(x-4,91-j*h/4+2),(x+4,91-j*h/4+2)],EN[6])
        pipe(d,[(x,91-h),(x+4,80-h),(x+9,76-h)],4)
    # Lever takes most of the cabinet, angled like a guillotine.
    poly(d,[(524,130),(530,118),(536,118),(563,91),(571,96),(543,128),(537,134)],COP[7]);ln(d,[(533,122),(561,93)],COP[10],3)
    el(d,533,127,6,6,IRON[2]);el(d,534,126,4,4,IRON[6]);beam(d,[(564,87),(576,96)],7)
    lamp(d,602,115);portal(d,595,72,48,53,IRON,1);tag(d,627,61,'heat')
    for a,b in [((463,293),(507,248)),((478,284),(518,247)),((502,192),(555,151)),((584,202),(612,151)),((560,112),(588,73))]:beam(d,[a,b],6)
    deck(d,[(0,366),(718,366)]);deck(d,[(460,247),(539,247)]);deck(d,[(497,151),(637,151)]);deck(d,[(578,72),(624,72)])
    deck(d,[(348,367),(459,245)])
    for j in range(18):
        x=355+j*6;y=366-j*6.8;poly(d,[(x,y),(x+9,y),(x+9,y+3),(x,y+4)],IRON[6]);ln(d,[(x+4,y),(x+8,y)],IRON[9])
    for x,ya,yb in [(518,151,247),(595,72,151),(178,366,496)]:ladder(d,x,ya,yb)
    # Compression struts behind the lower maintenance sump.
    for x in (24,127,345,607,696):
        beam(d,[(x,373),(x-15,493)],10);beam(d,[(x,416),(x+45,372)],6);riv(d,x+1,411,2)
    ps=[(0,498),(78,495),(161,496),(250,496),(311,496),(358,489),(387,503),(462,507),(554,498),(628,486),(719,479)]
    poly(d,ps+[(719,539),(0,539)],IRON[3]);ln(d,ps,ICE[8],3)
    # Suspended oil tray and rail clamp, with wick and a shut-off on the drain.
    poly(d,[(207,457),(301,455),(293,475),(271,483),(233,483),(215,475)],IRON[4]);ln(d,[(207,457),(242,457),(300,455)],IRON[8],3)
    for x in (225,285):beam(d,[(x,475),(x-5,493)],5)
    pipe(d,[(254,483),(254,490),(274,497),(274,520)],8,COP)
    portal(d,96,496,46,46,IRON,1);tag(d,96,445,'mine')
    review_one(d);review_two(d)
    return im
def front():
    im=blank('front');d=ImageDraw.Draw(im);w,h=im.size
    for x,sgn,y in [(0,1,81),(w-1,-1,170),(w-1,-1,412),(0,1,507)]:
        poly(d,[(x,y-46),(x+sgn*15,y-33),(x+sgn*9,y-12),(x+sgn*23,y+17),(x+sgn*12,y+61),(x,y+73)],IRON[2])
    poly(d,[(0,h-13),(52,h-20),(93,h-8),(136,h-13),(195,h-11),(242,h-19),(275,h-5),(312,h-10),(353,h-9),(427,h-12),(493,h-4),(590,h-19),(650,h-12),(w,h-23),(w,h),(0,h)],IRON[2])
    return im
if __name__=='__main__':run()
