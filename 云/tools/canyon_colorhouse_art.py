"""日光验色房 · 内景。接峡谷很亮档夕照，锈红至奶沙的薄层穿过岩棚，定色片从湿到干。
三层为窗外高原、凿在岩棚内的工序和道路、低处弃样。脚下无透视。
指定 AI Oscar Python 运行 --design / --thumbs / --review 名称 / --preview --check。很亮档由双稿自选。
"""
from pathlib import Path
from random import Random
import math,sys,json,argparse
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,'/Users/jiamulin/Desktop/程序programs/AI Oscar')
import oscarkit
from oscarkit.palette import from_lch,to_lab,oklab_to_srgb
from oscarkit.checks import check_image,report
from canyon_art import Pal
from snowfield_art import components,chen_frame
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/canyon_colorhouse';PRE=OUT/'_preview';DES=OUT/'_design'
W,H=960,270;S={'back':(.35,.35),'main':(1,1),'front':(1.16,1.1)}
N={'outside':[53,226],'vat':[201,226],'rail':[369,221],'turn':[423,221],'ledge':[491,172],'sample':[549,172],'low':[614,224],'ramp':[714,225],'shelf':[799,197],'kiln':[905,197]}
E=[('outside','vat','walk'),('vat','rail','walk'),('rail','turn','walk'),('turn','ledge','stairs'),('ledge','sample','platform'),('turn','low','walk'),('low','ramp','walk'),('ramp','shelf','stairs'),('shelf','kiln','walk')]
V={('vat','rail'):[[257,228],[323,226]],('turn','ledge'):[[454,198]],('turn','low'):[[514,224]],('ramp','shelf'):[[738,219],[763,209]]}
DB=dict(size=[W,H],spawn='outside',nodes=N,paths=[dict(a=a,b=b,kind=k,points=[N[a]]+V.get((a,b),[])+[N[b]]) for a,b,k in E],doors=[dict(at='outside',to='canyon_foldshore',entry='wash'),dict(at='kiln',to='canyon_windstairs',entry='vat')],layers=[dict(name=k,speed=v) for k,v in S.items()])
DB['effects']=[dict(kind='assay_water',p=[565,144],size=[23,3])]
CAM={'work':(0,201,226),'dry':(240,491,172),'seal':(480,799,197)}
def poly(d,pts,col):d.polygon([(round(x),round(y)) for x,y in pts],fill=col)
def ln(d,pts,col,w=1):d.line([(round(x),round(y)) for x,y in pts],fill=col,width=w,joint='curve')
def el(d,x,y,r,h,col):d.ellipse((round(x-r),round(y-h),round(x+r),round(y+h)),fill=col)
def rect(d,box,col):d.rectangle(tuple(round(x) for x in box),fill=col)
def xycurve(a,b,c,d,n=35):
 return [((1-t)**3*a[0]+3*(1-t)**2*t*b[0]+3*(1-t)*t*t*c[0]+t**3*d[0],(1-t)**3*a[1]+3*(1-t)**2*t*b[1]+3*(1-t)*t*t*c[1]+t**3*d[1]) for t in np.linspace(0,1,n)]
def size(k):return math.ceil(480+(W-480)*S[k][0]),H
def design():
 im=Image.new('RGB',(W,H),'#d7c5c2');d=ImageDraw.Draw(im)
 poly(d,[(0,226),(0,83),(68,45),(193,28),(335,17),(492,24),(654,39),(770,25),(930,49),(950,97),(950,216),(753,223),(436,240)],'#886b6e')
 poly(d,[(64,89),(103,73),(183,58),(281,41),(356,37),(431,49),(347,51),(249,63),(144,83)],'#efd7ad')
 rect(d,(425,72,607,170),'#ae8470');rect(d,(645,56,873,183),'#dcbfa3');rect(d,(68,151,174,220),'#896e78')
 for e in DB['paths']:ln(d,e['points'],'#efdca8',4)
 for a in N.values():el(d,*a,3,3,'#fa956d')
 im.save(DES/'布局.png');(OUT/'walk.json').write_text(json.dumps(DB,indent=2)+'\n')
def thumbs():
 for key in ('mid','bright'):
  q=Pal(key);fam=q.fam;im=Image.new('RGB',(240,135),q.haze);d=ImageDraw.Draw(im);isbr=key=='bright'
  poly(d,[(0,97),(9,45),(32,20),(78,14),(134,21),(187,11),(240,20),(240,114),(0,124)],fam['plum'][2])
  poly(d,[(0,73),(31,35),(75,28),(153,26),(173,19),(240,26),(240,101),(113,106),(64,115),(0,114)],fam['ochre'][2])
  poly(d,[(0,47),(27,37),(74,26),(100,25),(143,19),(148,22),(106,31),(73,33),(13,48)],q.haze)
  rect(d,(10,75,33,111),fam['plum'][0]);rect(d,(48,83,84,106),fam['rust'][0])
  x=168 if isbr else 141
  poly(d,[(x-34,72),(x-24,54),(x+1,46),(x+29,45),(x+30,55),(x+6,63),(x-16,71)],fam['cream'][3]);poly(d,[(x-31,89),(x-7,73),(x+28,68),(x+29,76),(x+5,82),(x-19,90)],fam['cream'][2]);ln(d,[(0,114),(78,115),(187,105),(240,106)],fam['plum'][0],5)
  im.resize((480,270),Image.Resampling.NEAREST).save(PRE/'thumbs'/('thumb_'+key+'.png'))
if __name__=='__main__' and '--design' in sys.argv:design();sys.exit()
if __name__=='__main__' and '--thumbs' in sys.argv:thumbs();sys.exit()
PAL=Pal('bright')
@lru_cache(None)
def mix(a,b,t):
 return tuple(map(int,oklab_to_srgb((to_lab(a)*(1-t)+to_lab(b)*t)[None])[0]))
@lru_cache(None)
def C(i):
    return tuple(map(int,from_lch(.17+i*.052,.036+.016*math.sin(i*.3),(307+i*3.8)%360)))
P={k:list(PAL.fam[k]) for k in PAL.fam}; R,O,K,U=(P[x] for x in ['rust','ochre','cream','plum'])
WEAVE=[mix(U[0],O[2],i/8) for i in range(9)]
GROUND=[(0,226),(201,226),(257,228),(323,226),(369,221),(423,221),(514,224),(614,224),(714,225),(738,219),(763,209),(799,197),(959,197)]
def ch():return Image.new('RGBA',(W,H))
def wallout(d):
 top=[(x,round(51-21*math.sin(x*.005)+7*math.sin(x*.011+.8)+5*math.cos(x*.029))) for x in range(0,959,2)]
 return [(0,0),(959,0),(959,243),(0,243)]
def geology():
    Y,X=np.mgrid[:H,:W];r=Random(3608)
    # Curved bedding beds under two eroded brows. The fine deposits bend with the coarse ones.
    bed=Y+24*np.sin(X*.0094)+9*np.sin(X*.024+Y*.004)-8*np.cos(X*.005+Y*.007)+3*np.sin(X*.055)
    fams=['rust','plum','ochre','cream','rust','ochre','plum','rust','cream','ochre','rust']*3
    ai=np.zeros((H,W,4),np.uint8);ai[...,3]=255
    z=-47
    for j,f in enumerate(fams):
        h=r.randint(14,29) if f in ('rust','ochre') else r.randint(6,13)
        q=bed-z;valid=(q>=0)&(q<h);phase=-.06*X-.038*Y+1.8*np.sin(X*.016)
        warm=1.45+1.1*np.cos(X*.018+Y*.004)+.55*np.sin(Y*.038-X*.007)
        shade=warm+(q/h>.65)*.40-(q<1.6)*.85+.55*np.maximum(0,np.sin(phase)*.9*np.sin(X*.11))+.31*np.sin(X*.013-Y*.035)
        arr=np.asarray(P[f]);ai[valid,:3]=arr[np.clip(np.round(shade[valid]),0,4).astype(int)]
        z+=h
        if z>340:break
    im=Image.fromarray(ai);mask=Image.new('L',(W,H));ImageDraw.Draw(mask).polygon(wallout(None),fill=255);im.putalpha(mask)
    return im
def bg():
    ww,hh=size('back');Y,X=np.mgrid[:hh,:ww];a=np.zeros((hh,ww,4),np.uint8);a[:,:,3]=255
    for y in range(hh):
        for x0 in range(0,ww,8):
            f=[.91,.9,.86,.82][min(3,y//69)];f+=.018*max(0,1-abs(x0-20)*.003)
            a[y,x0:x0+8,:3]=from_lch(round(f,2),.058+y*.000047,79-y*.12)
    im=Image.fromarray(a);d=ImageDraw.Draw(im)
    # Outside the narrow window, the bleached crest moves at a fraction of the room speed.
    ridge=[(-2,90),(32,86),(58,79),(74,81),(89,78),(95,73),(120,69),(130,68),(139,61),(150,57),(166,56),(176,50),(189,51),(204,50),(210,54),(223,54),(232,59),(264,61),(280,67),(309,68),(323,65),(344,64),(354,59),(363,53),(383,50),(391,45),(411,44),(421,47),(439,47),(448,53),(473,54),(491,63),(514,65),(550,71),(ww,77)]
    col=mix(K[2],O[4],.55);poly(d,ridge+[(ww,181),(0,181)],mix(col,PAL.haze,.43))
    for st,en in [(6,10),(13,16),(25,31)]:
        ln(d,[(xx,yy+3) for xx,yy in ridge[st:en]],mix(K[2],PAL.haze,.52),2)
    for i in range(3):
        ridge=[(x,round(160+i*24-12*math.sin(x*.012+i*.7)-25*abs(math.sin(x*.023-i))**6-6*math.sin(x*.053))) for x in range(-2,ww+3,2)]
        col=mix(U[3-i],PAL.haze,.70-i*.08);poly(d,ridge+[(ww-1,269),(0,269)],col)
        for x in range(27+i*31,ww-16,123):
            y=ridge[x//2][1];poly(d,[(x-7,y+14),(x,y+8),(x+6,y+2),(x+12,y),(x+8,y+5),(x+7,y+14)],mix(col,O[3],.19))
    return im
def arc(d,pts,w,color):ln(d,pts,color,w)
def inset(im):
    d=ImageDraw.Draw(im)
    # Sheltered processing niche follows the beds; the deep edge is cool, the heated lime wash is cream/rose.
    lip=xycurve((24,210),(24,151),(42,94),(87,82))+xycurve((87,82),(165,67),(228,85),(304,66))[1:]+xycurve((304,66),(395,35),(461,60),(548,72))[1:]+xycurve((548,72),(610,80),(671,52),(730,58))[1:]+xycurve((730,58),(800,55),(876,73),(904,111))[1:]+[(917,182),(922,212),(785,219),(635,237),(318,231),(48,232)]
    poly(d,lip,U[1]);mask=Image.new('L',(W,H));ImageDraw.Draw(mask).polygon([(x+2,y+5) for x,y in lip],fill=255)
    a=np.array(im);mask=np.asarray(mask)>0;Y,X=np.mgrid[:H,:W]
    # Sunlight crosses the plaster as a long, shallow wedge from the left. Shadowed walls stay cool behind Chen.
    field=4+1.38*np.sin(X*.014+.23)+.44*np.cos(Y*.042+X*.012)+1.1*(Y<112+X*.084)-1*(Y>175+X*.013)
    pl=[mix(U[0],K[2],v) for v in (.07,.17,.25,.31,.38,.44,.49,.55,.6,.67)];ix=np.clip(field.astype(int),0,9)
    a[mask,:3]=np.asarray(pl)[ix[mask]];a[mask,3]=255
    # Shallow sun through the clerestory, picked up by matte lime plaster. Worn pockets step the lower edge.
    u=Y-.255*X;inside=(u>3)&(u<48)&(X>60);inside &= (X<563+5*np.sin(Y*.081))
    band=np.clip(np.floor((u-4)/12+0.3*np.sin(X*.03)).astype(int),0,3)
    gl=[mix(K[1],O[3],t) for t in (.32,.58,.74,.47)]
    select=mask&inside;a[select,:3]=np.array(gl)[band[select]]
    small=mask&(u>52.5)&(u<52.5+np.clip((X-165)*.024,0,2.5))&(X>165)&(X<504)
    a[small,:3]=mix(K[1],O[2],.58)
    im.paste(Image.fromarray(a));d=ImageDraw.Draw(im)
    slit=xycurve((48,92),(130,62),(223,51),(282,43))+xycurve((282,43),(338,34),(394,33),(431,45))[1:]+xycurve((431,45),(378,45),(318,51),(292,56))[1:]+xycurve((292,56),(221,67),(113,79),(63,96))[1:]+[(48,92)]
    poly(d,slit,(0,0,0,0));ln(d,slit[69:130],K[2],3)
    # Clay ribs were cut in situ; in the lower walls small shoulders of uncut geology show through.
    for x,y,w,h in [(89,154,44,13),(214,192,51,10),(596,105,40,12),(640,182,53,17),(897,129,45,15)]:
        ps=xycurve((x-w,y),(x-w*.3,y-h),(x+w*.75,y+h),(x+w,y-h*.3))
        ln(d,ps,U[2],3);ln(d,[(xx,yy+2) for xx,yy in ps[5:25]],O[1])
def kiln(d):
    # Glazed drying bench baked into two scrolled members. The cut-back arch is a place for trays, not a doorway.
    b=xycurve((398,221),(414,198),(416,139),(450,103))+xycurve((450,103),(486,80),(529,92),(551,67))[1:]+xycurve((551,67),(570,70),(572,99),(589,97))[1:]+[(623,89),(629,97),(620,112),(597,120),(595,172),(603,223)]
    poly(d,b+[(395,227)],U[1]);ln(d,b[:67],O[2],5)
    pp=xycurve((446,178),(452,145),(476,113),(506,108))+xycurve((506,108),(528,104),(545,114),(562,100))[1:]+[(566,119),(551,133),(546,163),(550,176)]
    poly(d,pp,U[0]);ln(d,pp[:48],R[2],4)
    for x,y,w in [(448,157,101),(461,140,89),(482,122,69)]:
        shelf=xycurve((x,y),(x+w*.37,y-4),(x+w*.62,y+1),(x+w,y-7))
        ln(d,shelf,U[0],7);ln(d,[(i,j-1) for i,j in shelf],O[2],3)
        for j in range(3):
            dx=4+j*(w-12)/3;xx=x+dx;yy=y-2-round(math.sin(j*1.5)*1.8)-round(dx/w*3)
            ww=(12,23,17)[(j+y)%3];h=(4,7,5)[(j+y)%3]
            col=(R[3],O[3],mix(R[2],O[4],.5))[(j+y)%3]
            poly(d,[(xx,yy),(xx+1,yy-h+2),(xx+4,yy-h),(xx+ww*.47,yy-h-1),(xx+ww*.59,yy-h+1),(xx+ww-2,yy-h),(xx+ww,yy-1),(xx+ww-1,yy)],col)
            ln(d,[(xx+2,yy),(xx+ww-2,yy)],R[1],2)
            if j!=1:ln(d,[(xx+4,yy-h+1),(xx+ww*.42,yy-h)],O[4])
    for x,y in [(435,181),(550,99),(591,140)]:
        ps=xycurve((x-8,y+21),(x+5,y+10),(x-2,y+6),(x+8,y-4));ln(d,ps,R[1],2);ln(d,ps[:16],O[1])
def door(d,x,y,w,h,right=False):
    p=xycurve((x-w*.55,y),(x-w*.7,y-h*.57),(x-w*.36,y-h*.93),(x+w*.11,y-h))+xycurve((x+w*.11,y-h),(x+w*.56,y-h+4),(x+w*.52,y-h*.5),(x+w*.5,y-1))[1:]
    poly(d,p,U[0]);ln(d,p[:50],O[2],4);ln(d,[(a,b+3) for a,b in p[10:33]],K[2],2)
    if right:
        poly(d,[(x-10,y-2),(x-10,y-h+7),(x+11,y-h+9),(x+11,y-2)],WEAVE[4]);ln(d,[(x-7,y-h+11),(x-5,y-5)],WEAVE[6],2);ln(d,[(x+2,y-20),(x+7,y-20)],K[2],2)
    else:
        poly(d,[(x-15,y-2),(x-16,y-h+17),(x-8,y-h+10),(x+1,y-h+9),(x-3,y-2)],WEAVE[2]);ln(d,[(x-14,y-h+19),(x-7,y-h+12)],WEAVE[6],2)
def tiles(d):
    # Individual fired standards. Separate profiles distinguish the pinned blanks, leaners and enamelled trial faces.
    palette=[K[4],O[3],O[2],R[3],R[1],U[2]]
    for row,(y,count,off) in enumerate([(88,7,3),(120,8,-5),(154,6,10)]):
        x0=647+off;sw=202//count
        lip=xycurve((x0-10,y),(x0+53,y-4),(x0+139,y+4),(x0+207,y-5))
        ln(d,lip,U[0],7);ln(d,[(x,j-2) for x,j in lip],O[2],4)
        for i in range(count):
            x=x0+i*sw;r=Random(row*911+i*31);hh=r.randint(15,24);ww=sw-r.randint(5,10);yy=round(y-3-1.1*math.sin(i*.8)-.4*i)
            if (i,row) in [(3,0),(1,2)]:
                ln(d,[(x+8,yy-17),(x+8,yy-13),(x+11,yy-14)],U[0],2)
                ln(d,[(x+3,yy-1),(x+ww-2,yy-2)],mix(U[2],O[1],.6),2)
                continue
            if (i,row)==(4,0):
                # One royal folded plaque, deep red seal and cream ruled edges framed in two glazed leaves.
                cx=x+ww//2;poly(d,[(cx-16,yy-2),(cx-16,yy-19),(cx-11,yy-22),(cx-9,yy-19),(cx-1,yy-24),(cx+8,yy-22),(cx+15,yy-17),(cx+16,yy-5),(cx+8,yy-1)],U[0])
                poly(d,[(cx-12,yy-3),(cx-13,yy-17),(cx-8,yy-15),(cx-5,yy-2)],K[2]);ln(d,[(cx-12,yy-16),(cx-8,yy-13)],K[4])
                poly(d,[(cx-5,yy-2),(cx-7,yy-18),(cx,yy-23),(cx+9,yy-20),(cx+13,yy-15),(cx+12,yy-4),(cx+6,yy-2)],K[4])
                poly(d,[(cx-3,yy-5),(cx-4,yy-16),(cx+1,yy-20),(cx+7,yy-17),(cx+11,yy-14),(cx+9,yy-6)],R[1])
                fiscal_seal(d,cx+3,yy-11,5);ln(d,[(cx-10,yy),(cx+12,yy-1)],O[4],2);continue
            form=(i+row*2)%5
            tilt=[0,-4,2,5,-1][form];u=x+tilt;v=yy-hh
            if form==0: face=[(x+1,yy),(u+1,v+6),(u+6,v),(u+ww-4,v-1),(u+ww,v+4),(x+ww-1,yy)]
            elif form==1: face=[(x+2,yy),(u,v+2),(u+ww*.55,v+1),(u+ww*.52,v+5),(u+ww*.72,v+4),(u+ww*.8,v+2),(u+ww,v+3),(x+ww-1,yy-1)]
            elif form==2:face=[(x,yy-1),(u,v+5),(u+ww*.29,v+1),(u+ww*.65,v-1),(u+ww,v+5),(x+ww*.88,yy-2),(x+ww*.7,yy)]
            elif form==3:face=[(x+2,yy),(u,v),(u+ww-4,v-2),(u+ww,v+2),(x+ww,yy-2)]
            else:face=[(x,yy-1),(u,v+4),(u+3,v+1),(u+ww-4,v+1),(u+ww,v+5),(x+ww-2,yy-2),(x+ww-5,yy)]
            col=palette[(i+row)%6];poly(d,[(a+2,b+1) for a,b in face],U[1]);poly(d,face,K[3]);ln(d,face[1:3],K[4])
            wrap=[(x+2,yy-2),(u+2+(-tilt)*.48,yy-hh*.56),(x+ww*.35,yy-hh*.48),(x+ww*.57,yy-hh*.6),(x+ww-2+tilt*.4,yy-hh*.63),(x+ww-3,yy-3)]
            poly(d,wrap,col)
            if form in (2,3,4):
                ln(d,[(x+3,yy-5),(x+ww*.4,yy-6),(x+ww*.68,yy-6),(x+ww-3,yy-8)],mix(col,R[1],.48),2)
                ln(d,[(x+5,yy-hh*.61),(x+ww*.42,yy-hh*.57)],mix(K[4],O[4],.22),2)
            elif form==0:
                el(d,u+ww*.5,v+3,1,1,U[2]);ln(d,[(x+3,yy-3),(x+ww-3,yy-3)],mix(col,O[2],.4))
            if form==1:ln(d,[(u+ww*.5,v+4),(u+ww*.6,v+7),(u+ww*.45,v+9)],O[1])
    for xx in [646,745,847]:
        poly(d,[(xx,156),(xx+10,155),(xx+7,172),(xx+2,177)],U[2]);ln(d,[(xx+2,157),(xx+3,169)],O[1])
def gloves(d):
    # A single rail pin carries each cuff; one palm faces us, the other hangs on its side.
    a=[(91,122),(100,123),(101,130),(105,133),(107,138),(105,140),(101,136),(101,142),(99,148),(97,148),(97,141),(95,147),(93,146),(94,139),(91,143),(90,141),(91,135),(89,139),(88,136),(91,130)]
    poly(d,a,U[0]);poly(d,[(92,122),(100,123),(100,129),(97,134),(93,136),(91,133)],O[1]);ln(d,[(92,123),(99,124)],K[2],2)
    ln(d,[(93,132),(97,135),(95,139)],R[3],2);ln(d,[(99,140),(98,144)],O[3],2)
    b=[(111,124),(120,122),(120,128),(124,133),(126,138),(124,142),(122,144),(120,142),(121,138),(118,142),(116,142),(115,137),(112,136),(109,137),(107,135),(109,132),(114,131)]
    poly(d,b,U[0]);poly(d,[(111,124),(119,123),(119,128),(116,131),(112,130)],R[2]);ln(d,[(112,124),(119,123)],K[2],2)
    poly(d,[(115,133),(119,131),(122,134),(122,137),(119,140),(117,137)],O[1]);ln(d,[(119,136),(121,133)],O[3])
    # Drooped ration stubs; each side of the debt rail carries a distinct amount.
    for x,y,h,t in [(177,153,12,-2),(185,156,11,2),(195,152,8,1)]:
        ln(d,[(x,y-5),(x+t,y+3)],U[0]);poly(d,[(x-4+t,y+1),(x+3+t,y),(x+4+t,y+h-3),(x+t,y+h),(x-4+t,y+h-2)],(K[2],K[3],O[2])[(x//6)%3])
        ln(d,[(x-2+t,y+5),(x+1+t,y+4)],R[1])
    for g in range(3):
        x=174+g*4;ln(d,[(x,148),(x-1,151)],U[0])
    ln(d,[(172,150),(184,148)],R[1])
def fiscal_seal(d,x,y,s):
    poly(d,[(x-s,y),(x-s*.45,y-s*.9),(x+s*.48,y-s*.8),(x+s,y),(x+s*.35,y+s*.8),(x-s*.65,y+s*.55)],O[4])
    ln(d,[(x-s*.55,y+s*.25),(x,y-s*.45),(x+s*.5,y+s*.21)],R[1],1 if s<4 else 2)

def work(d):
    # Stone quern sits in the wet end, with an off-centre agitator and tools hanging from a narrow wood strip.
    for x,y,ww in [(127,209,45),(162,198,20)]:
        poly(d,[(x-ww,y-19),(x+ww,y-18),(x+ww-6,y+1),(x+ww*.5,y+11),(x-ww*.55,y+11),(x-ww+5,y+1)],U[2]);el(d,x,y-19,ww,7,O[2]);el(d,x+1,y-20,ww-5,4,R[1])
        ln(d,[(x-ww+6,y-14),(x-ww+9,y-2),(x-ww+19,y+3)],R[2],3)
    ln(d,[(121,189),(139,175),(147,162)],WEAVE[2],6);ln(d,[(123,186),(144,166)],WEAVE[6],2)
    l=xycurve((65,114),(91,123),(133,130),(160,110));ln(d,l,U[0],2)
    # The turned lip carries an irregular slurry crust. A trial blank leans into the cut of the stone plinth.
    ln(d,[(91,191),(97,193),(107,193),(111,194),(120,194)],O[3],2)
    poly(d,[(101,194),(115,194),(116,197),(112,197),(111,202),(109,203),(108,198),(103,197)],R[3])
    ln(d,[(103,199),(107,201),(109,205)],O[1],2)
    poly(d,[(149,218),(145,202),(149,199),(160,200),(164,214),(161,218)],K[2])
    poly(d,[(149,210),(153,211),(162,208),(163,214),(160,217),(151,217)],R[3])
    ln(d,[(147,203),(151,201),(155,201)],K[4]);el(d,151,204,1,1,U[2])
    ln(d,[(122,188),(125,185),(129,185)],K[2],2)
    # Water ration    # Water ration tally: no written slogan, a peg board with a separate chipped drop-shaped clay counter.
    rect(d,(171,128,204,156),WEAVE[2]);rect(d,(173,129,201,152),WEAVE[4]);ln(d,[(171,127),(203,127)],K[1],2)
    for i in range(4):
        xx=177+i*6;el(d,xx,136,1,2,U[0])
        if i in (0,2):poly(d,[(xx,137),(xx+3,141),(xx+2,144),(xx-1,145),(xx-2,142)],K[2])
    gloves(d)
def slab(d,pts):
    under=[(x,y+7) for x,y in reversed(pts)];poly(d,pts+under,U[1]);ln(d,pts,O[2],3)
def slurry(d):
    # Slurry feeds the wet mixing trough from the raised drying bench; warm ochre is visible at its split lip.
    pts=xycurve((187,205),(255,198),(288,184),(340,180))+xycurve((340,180),(372,176),(394,176),(418,163))[1:]
    below=[(x,y+5+1.2*math.cos(x*.07)) for x,y in reversed(pts)]
    poly(d,pts+below,U[1]);ln(d,[(x,y-2) for x,y in pts],O[1],3)
    ln(d,pts[11:49],mix(R[3],O[4],.30),2);ln(d,pts[49:59],R[2],2)
    for xx,yy,h in [(244,194,27),(340,180,37),(386,176,38)]:
        poly(d,[(xx-6,yy+6),(xx+4,yy+4),(xx+2,yy+7+h),(xx-2,yy+6+h)],mix(U[0],O[1],.45))
        ln(d,[(xx-5,yy+6),(xx+2,yy+6)],K[1],2)
    # Blocks live behind both lower rims.
    for x,y,w,yy in [(125,216,32,226),(161,203,15,224)]:
        poly(d,[(x-w,y),(x+w,y-2),(x+w-3,yy-2),(x+w+2,yy),(x-w-2,yy),(x-w+1,y+4)],mix(U[1],O[1],.6))
        ln(d,[(x-w+2,yy-2),(x-w+9,yy-4),(x-w+15,yy-4)],O[1],2)
def samplecase(d):
    # One locked export parcel with a broken-corner seal; it rests on the landing, off the walking lip.
    sx,sy=844,196
    poly(d,[(sx-19,sy-13),(sx-14,sy-21),(sx+12,sy-22),(sx+17,sy-16),(sx+17,sy),(sx-19,sy)],U[0])
    poly(d,[(sx-17,sy-14),(sx+16,sy-16),(sx+13,sy-19),(sx-13,sy-19)],K[2])
    rect(d,(sx-15,sy-12,sx+13,sy-2),WEAVE[4])
    for t in [-8,7]:ln(d,[(sx+t,sy-18),(sx+t+1,sy-2)],O[3],2)
    fiscal_seal(d,sx+1,sy-10,4)

def door_marks(d):
    # Pressed on the stone next to each entrance. The water drop loses a bite from the right,
    # identical to the broken glaze on the foldshore's sluice-side adobe. No signs over walking silhouettes.
    x,y=80,166
    pp=[(x,y-8),(x-6,y+3),(x-4,y+8),(x+4,y+7),(x+7,y),(x+4,y-3)]
    wood=mix(U[1],O[1],.34);poly(d,[(a+1,b+1) for a,b in pp],U[0]);poly(d,pp,(120,150,149))
    poly(d,[(x+3,y-2),(x+8,y-2),(x+8,y+2),(x+3,y+2)],wood)
    ln(d,[(x-4,y+3),(x-2,y-1),(x+1,y-5)],(174,184,166),2)
    x,y=932,144
    poly(d,[(x-9,y-2),(x-6,y-9),(x+3,y-9),(x+9,y-3),(x+8,y+4),(x+3,y+7),(x-7,y+6)],U[1])
    fiscal_seal(d,x,y,7)
def main():
    im=geology();inset(im);d=ImageDraw.Draw(im);door(d,53,226,45,69);door(d,905,197,52,61,True)
    slurry(d);work(d);kiln(d);tiles(d);samplecase(d);door_marks(d)
    # Tier and its rising foot-course follow the actual stone landings.
    stepface=[(420,222)]
    for t in range(10):
        xx=423+round(6.8*t);yy=221-round(4.9*t);stepface.extend([(xx,yy),(xx+7,yy)])
    poly(d,stepface+[(493,177),(484,187),(478,189),(476,196),(470,198),(465,204),(460,205),(453,212),(444,216),(439,222)],mix(U[0],O[1],.47))
    poly(d,[(418,219),(429,217),(435,220),(434,223),(416,225)],O[1])
    for j in range(10):
        x=423+round(6.8*j);y=221-round(4.9*j)
        poly(d,[(x,y),(x+8,y),(x+9,y+4),(x,y+6)],O[1]);ln(d,[(x+1,y),(x+6,y)],K[2])
    slab(d,[(489,172),(574,172)]);poly(d,[(560,171),(574,172),(569,190),(562,191)],U[1])
    # Small clean-water bowl near the comparison surface, drawn with a physical rim; state changes water only.
    poly(d,[(546,143),(583,143),(579,153),(571,160),(555,158),(549,153)],K[2]);el(d,565,143,19,4,K[3]);el(d,565,143,15,2,U[2]);ln(d,[(552,144),(560,142),(576,143)],K[4])
    # A fired elbow fixed to the wall. No static stream: the sluice can divert the supply outside.
    ln(d,[(590,124),(585,128),(585,135),(578,138)],U[0],5);ln(d,[(590,124),(586,127),(586,134),(579,137)],O[1],3)
    ln(d,[(582,136),(579,137)],K[3],2);ln(d,[(587,127),(590,126)],K[2],2)
    ln(d,[(551,159),(559,160),(576,159)],O[1],3)
    for x in (552,575):ln(d,[(x,160),(x,170)],WEAVE[3],3)
    # Floor strata reappear under stations, as a tight cut in the rock.
    poly(d,GROUND+[(959,269),(0,269)],U[0]);ln(d,GROUND,O[2],4)
    for f,yoff,w in [(R,7,4),(O,14,5),(U,22,7),(K,25,3)]:
        ps=[(x,round(np.interp(x,[z[0] for z in GROUND],[z[1] for z in GROUND])+yoff+2.4*math.sin(x*.018+yoff))) for x in range(W)]
        if yoff in (14,25):
            for st,en in [(0,95),(103,237),(246,419),(428,562),(582,677),(683,772),(794,891),(895,959)]:
                seg=ps[st:en+1];ln(d,seg,f[1],w)
                ln(d,[(xx,yy+min(3,(xx-st)//4)) for xx,yy in seg[:13]],f[2],max(1,w//3))
        else:ln(d,ps,f[1],w)
    # Fractures taper into bedding instead of continuing through the player's footing.
    for xx in [89,233,421,571,778,884]:
        yy=int(np.interp(xx,[a for a,b in GROUND],[b for a,b in GROUND]))
        poly(d,[(xx-12,yy+10),(xx-2,yy+12),(xx+1,yy+15),(xx+10,yy+17),(xx+4,yy+17),(xx-5,yy+14)],U[0])
        ln(d,[(xx+2,yy+21),(xx+11,yy+18),(xx+17,yy+19)],R[2],2)
    return im
def front():
    ww,hh=size('front');im=Image.new('RGBA',(ww,hh));d=ImageDraw.Draw(im)
    for x,wd,h in [(-12,81,23),(212,42,13),(318,33,9),(517,51,18),(806,32,16),(903,49,25),(1007,56,19)]:
        p=[(x-wd,270),(x-wd*.7,269-h*.4),(x-wd*.1,269-h),(x+wd*.25,269-h*.8),(x+wd*.32,269-h*.5),(x+wd,270)];poly(d,p,C(2));ln(d,p[1:4],U[0],2)
    return im
def frame(ll,cam):
    x,hx,hy=CAM[cam];out=Image.new('RGBA',(480,270))
    for k,(sp,_) in S.items():
        if k=='front':
            el(ImageDraw.Draw(out),hx-x,hy+1,10,2,U[0]);out.alpha_composite(Image.fromarray(chen_frame(7)),(hx-x-28,hy-56))
        u=round(x*sp);out.alpha_composite(ll[k].crop((u,0,u+480,270)))
        if k=='main':
            # Same integer surface as draw_effects() at time zero, with publicwater still false.
            xx,yy=554-x,143;d=ImageDraw.Draw(out)
            poly(d,[(xx+1,yy+1),(xx+20,yy),(xx+23,yy+1),(xx+20,yy+3),(xx+4,yy+3)],(136,158,150))
            ln(d,[(xx+5,yy+1),(xx+15,yy+1)],(211,199,162))
    return out
def output():
    a=argparse.ArgumentParser();a.add_argument('--review');a.add_argument('--preview',action='store_true');a.add_argument('--check',action='store_true');q=a.parse_args()
    ll={'back':bg(),'main':main(),'front':front()};fs={k:frame(ll,k) for k in CAM}
    if q.review:
        for k,v in fs.items():v.resize((1920,1080),Image.Resampling.NEAREST).save(PRE/'selfcheck'/f'{q.review}_{k}.png')
    if q.preview:
        for k,v in ll.items():v.save(OUT/(k+'.png'))
        for k,v in fs.items():v.save(PRE/('final.png' if k=='work' else 'final_'+k+'.png'))
        fs['work'].resize((1920,1080),Image.Resampling.NEAREST).save(PRE/'final_1920.png')
        im=Image.new('RGBA',(W,H),PAL.dust);im.alpha_composite(ll['main']);d=ImageDraw.Draw(im)
        for e in DB['paths']:ln(d,e['points'],K[4],2)
        for x,y in N.values():el(d,x,y,4,4,R[4])
        im.resize((720,203),Image.Resampling.NEAREST).save(PRE/'路线.png')
    if q.check:
        for k,v in ll.items():
            aa=np.asarray(v)[:,:,3];assert v.size==size(k) and set(np.unique(aa))<={0,255}
            if k=='back':assert aa.min()==255;continue
            lab,n=components(aa>0,False);ed=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]));bad=[i for i in range(1,n+1) if i not in ed];print(k,'悬空',[(int(np.count_nonzero(lab==i)),np.argwhere(lab==i)[0].tolist()) for i in bad]);assert not bad
        for k,v in fs.items():print(k,report(check_image(np.array(v),'block_room')))
if __name__=='__main__':output()
