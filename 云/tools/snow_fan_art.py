"""《云》冰脉城 · 通风井。冰盖右上的冷丁香天光经百叶落在冻住的圆筒和旧叶片上。背景/主井/近景三层。
以 AI Oscar python -B tools/snow_fan_art.py --design / --thumbs / --preview / --check 生成，自选很亮，理由见 thumbs。
"""
from pathlib import Path
from PIL import Image,ImageDraw
import argparse,math,random,sys,json
from functools import lru_cache
import numpy as np
sys.path.insert(0,'/Users/jiamulin/Desktop/程序programs/AI Oscar')
import oscarkit
from oscarkit.palette import from_lch
ROOT=Path(__file__).resolve().parents[1]
def q(pts):return [(round(x),round(y)) for x,y in pts]
def poly(d,p,c):d.polygon(q(p),fill=c)
def line(d,p,c,w=1):d.line(q(p),fill=c,width=w)
def oval(d,x,y,rx,ry,c):d.ellipse((round(x-rx),round(y-ry),round(x+rx),round(y+ry)),fill=c)
def box(d,x,y,w,h,c):d.rectangle((round(x),round(y),round(x+w-1),round(y+h-1)),fill=c)
def curve(a,b,c,e,n=28):
 return [tuple((1-t)**3*a[k]+3*(1-t)**2*t*b[k]+3*(1-t)*t*t*c[k]+t**3*e[k] for k in [0,1]) for t in np.linspace(0,1,n)]
def arc(x,y,rx,ry,a,b,n=48):
 return [(x+rx*math.cos(t),y+ry*math.sin(t)) for t in np.linspace(a*math.pi/180,b*math.pi/180,n)]
def rgb(l,c,h):return tuple(map(int,from_lch(l,c,h)))
def ramp(vals,c,h0,h1):return [rgb(l,c*(.76+.24*math.sin(l*math.pi)),h0+(h1-h0)*i/(len(vals)-1)) for i,l in enumerate(vals)]
ice=ramp([.28,.38,.49,.58,.66,.73,.79,.85,.89,.94],.040,274,326)
steel=ramp([.20,.265,.335,.405,.475,.54,.61,.68,.75,.82],.039,282,316)
warm=ramp([.32,.42,.52,.63,.73,.82,.90],.083,25,83)
def save(im,p):p.parent.mkdir(parents=True,exist_ok=True);im.save(p)
def rooms(name):
 a=ROOT/'art'/name; pr=a/'_preview'; ds=a/'_design'
 for d in [a,pr,ds,pr/'thumbs',pr/'selfcheck']:d.mkdir(parents=True,exist_ok=True)
 for d in (ds,pr):(d/'.gdignore').touch()
 return a,pr,ds
def route(nodes,*es):
 return [dict(a=a,b=b,kind=k,points=[nodes[a],*extras,nodes[b]]) for a,b,k,*extras in es]
def wire(data,name):
 a,pr,ds=rooms(name);(a/'walk.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def draw_walk(d,paths,col,width=2):
 for p in paths:line(d,p['points'],col,width)
def ref_frame():return Image.open(ROOT/'art/characters/chen/chen_oscar.png').convert('RGBA').crop((7*68,0,8*68,60))
def layersize(info,sp):
 return tuple(max(v,math.ceil(v+(w-v)*s)) for w,s,v in zip(info['size'],sp,[480,270]))
def painting(name,data,maker,shots,main_extra=None):
 a,pr,ds=rooms(name);layers=maker()
 for k,i in layers.items():save(i,a/(k+'.png'))
 overlay=layers['main'].copy();dr=ImageDraw.Draw(overlay);draw_walk(dr,data['paths'],rgb(.86,.135,85),3)
 save(overlay.resize(tuple(max(1,round(z*.8)) for z in overlay.size),Image.Resampling.NEAREST),pr/'路线.png')
 frame=ref_frame()
 for label,(cx,cy,x,y) in shots.items():
  target=Image.new('RGBA',(480,270))
  for s in data['layers']:
   name1=s['name'];kx,ky=s['speed'];xx,yy=round(cx*kx),round(cy*ky)
   target.alpha_composite(layers[name1].crop((xx,yy,xx+480,yy+270)))
   if name1=='main':
    if main_extra:main_extra(target,(cx,cy))
    target.alpha_composite(frame,(round(x-cx-28),round(y-cy-56)))
  target=target.convert('RGB');save(target,pr/('current_'+label+'.png'));save(target.resize((1920,1080),Image.Resampling.NEAREST),pr/('current_'+label+'_4x.png'))
def frozen_wall(wh,seed,deep=False):
 w,h=wh; r=random.Random(seed); i=Image.new('RGBA',wh,ice[5 if not deep else 4]);d=ImageDraw.Draw(i)
 # Broad sediment in translucent compressed ice; bands taper and change with depth.
 for j in range(15):
  y=j*h/12-30; phase=r.random()*6
  pts=[(x,y+math.sin(x/93+phase)*11+math.sin(x/42+1)*3+math.cos(x/156)*23) for x in range(-5,w+12,9)]
  poly(d,pts+[(x,y2+r.uniform(4,10)+4*math.sin(x/90+phase)) for x,y2 in reversed(pts)],ice[min(8,max(3,r.choice([4,5,6,7])-(1 if deep else 0)))])
 for j in range(w//25):
  x=r.randint(0,w);y=r.randrange(h);ln=r.randint(17,79);sl=r.uniform(-.8,.3)
  pts=[(x,y),(x+sl*ln*.3+3,y+ln*.25),(x+sl*ln*.72-3,y+ln*.64),(x+sl*ln,y+ln)]
  line(d,pts,ice[r.randrange(4,6)]);line(d,[(x+1,y) for x,y in pts[1:3]],ice[7])
 return i
def pipe(d,p,w,c=steel):
 line(d,p,c[1],w+2);line(d,p,c[3],w)
 line(d,[(x-1,y-w*.15) for x,y in p],c[5],max(2,int(w*.36)));line(d,[(x-1,y-w*.30) for x,y in p],c[6],max(1,int(w*.13)))
def platform(d,x1,x2,y,depth=9):
 poly(d,[(x1,y),(x2,y),(x2-3,y+depth),(x1+3,y+depth+1)],steel[2]);line(d,[(x1,y),(x1+(x2-x1)*.42,y),(x2,y)],ice[6],2)
 for a,b in [(x1+3,x1+14),(x2-20,x2-8)]:line(d,[(a,y+3),(b,y+2)],steel[5])
def ladder(d,x,y1,y2):
 for xx in [x-8,x+8]:line(d,[(xx,y1-3),(xx,y2)],steel[2],4);line(d,[(xx+1,y1-2),(xx+1,y2-1)],steel[6])
 for j,y in enumerate(range(y1+6,y2,11)):
  line(d,[(x-7,y),(x+7,y)],steel[4],3);line(d,[(x-6,y-1),(x+5-(j%3),y-1)],ice[6])
def door(d,x,y,w,h):
 poly(d,[(x-w/2,y),(x-w/2,y-h+11),(x-w/2+8,y-h+1),(x+w/2-5,y-h),(x+w/2,y-h+9),(x+w/2,y)],steel[2])
 poly(d,[(x-w/2+5,y),(x-w/2+5,y-h+13),(x-w/2+11,y-h+7),(x+w/2-8,y-h+6),(x+w/2-5,y-h+12),(x+w/2-5,y)],steel[0]);line(d,[(x+w/2-4,y-3),(x+w/2-4,y-h+11),(x+w/2-8,y-h+5)],ice[6],2)
def lamp(d,x,y):
 poly(d,[(x-7,y-3),(x-4,y-7),(x+4,y-7),(x+7,y-3)],steel[2]);box(d,x-4,y-2,9,5,warm[4]);box(d,x-2,y-2,6,2,warm[6])
def logo(d,x,y,c):
 poly(d,[(x,y-5),(x+3,y-1),(x+6,y-5),(x+8,y-2),(x+3,y+5),(x-3,y-2)],c)
NAME='snow_fan'
ns=dict(outside=(398,75),lip=(102,75),switch=(102,153),rim=(139,153),bridge=(139,277),wheel=(242,277),back=(371,277),landing=(371,383),toe=(182,383),lower=(182,487),city=(81,487),cache=(281,487))
ps=route(ns,('outside','lip','walk'),('lip','switch','ladder'),('switch','rim','platform'),('rim','bridge','ladder'),('bridge','wheel','platform'),('wheel','back','platform'),('back','landing','ladder'),('landing','toe','platform'),('toe','lower','ladder'),('lower','city','walk'),('lower','cache','walk'))
ps[4]['requires']='fanoff';ps[5]['requires']='fanoff'
info=dict(size=[480,540],spawn='outside',nodes=ns,paths=ps,doors=[dict(at='outside',to='snow_spindle',entry='vent'),dict(at='city',to='snow_spindle',entry='cold')],actions=[dict(at='switch',flag='fanoff')],layers=[dict(name=k,speed=[s,s]) for k,s in [('back',.44),('main',1.),('front',1.18)]],effects=[dict(kind='fan_sprite',p=[247,240],sprite='rotor',guard='guard'),dict(kind='fog',p=[54,470])])
shots={'top':(0,0,198,75),'middle':(0,123,202,277),'bottom':(0,270,198,487)}
def draft(bright=None):
 design=bright is None;w,h=480,540
 i=Image.new('RGB',(w,h),ice[6 if bright else 4]);d=ImageDraw.Draw(i)
 for x in [0,415]:box(d,x,28,64,490,ice[3])
 oval(d,247,240,155,153,steel[4]);oval(d,247,240,125,122,steel[2])
 for j in range(6):
  a=j*math.pi/3;u,v=math.cos(a),math.sin(a)
  poly(d,[(247+15*u,240+15*v),(247+107*u,240+107*v),(247+107*u-35*v,240+107*v+35*u),(247+20*u-9*v,240+20*v+9*u)],ice[6 if bright else 5])
 oval(d,247,240,22,22,steel[4]);door(d,398,75,45,56);door(d,81,487,55,61)
 draw_walk(d,ps,rgb(.83,.12,75) if design else steel[5],4)
 return i if design else i.crop((0,116,480,386))
if __name__=='__main__':
 a,pr,ds=rooms(NAME)
 if '--design' in sys.argv:wire(info,NAME);save(draft(),ds/'布局.png');sys.exit()
 if '--thumbs' in sys.argv:
  for k,b in [('mid',False),('bright',True)]:save(draft(b),pr/'thumbs'/('thumb_'+k+'.png'))
  sys.exit()


def bolt(d,x,y,r=3):
 poly(d,[(x-r,y-1),(x-r+1,y-r),(x+1,y-r),(x+r,y-1),(x+r-1,y+r),(x-1,y+r)],steel[2]);line(d,[(x-1,y-r),(x+1,y-r),(x+r,y-1)],steel[7]);d.point((x,y),fill=steel[4])
def slab(d,x,y,w,seed,up=True):
 rr=random.Random(seed); n=max(5,int(w/10));top=[(x+j*w/n,y+rr.randint(-2,1)+math.sin(j/2)*2) for j in range(n+1)]
 bot=[(xx,yy+rr.uniform(4,11)*(1 if up else -1)) for xx,yy in top]
 poly(d,top+bot[::-1],ice[5]);line(d,top,ice[8],2)
 for j in range(2,n,4):
  xx,yy=top[j];h=rr.randint(7,24);poly(d,[(xx-3,yy+5),(xx+3,yy+4),(xx+2,yy+h*.75),(xx,yy+h),(xx-1,yy+h*.7)],ice[6]);line(d,[(xx+2,yy+5),(xx,yy+h-2)],ice[8])
def motor_door(d,x,y):
 door(d,x,y,66,66)
 for j in range(4):
  xx=x-24+j*11;dy=[6,3,8,1][j]
  poly(d,[(xx,y-53),(xx+10,y-54),(xx+12,y-dy-2),(xx+5,y-dy),(xx+2,y-dy-4)],steel[3+j%2]);line(d,[(xx+8,y-49),(xx+9,y-17)],steel[5])
 poly(d,[(x-23,y-21),(x-12,y-24),(x+8,y-12),(x+17,y-13),(x+9,y-8),(x-3,y-13)],ice[5])
def rotor():
 im=Image.new('RGBA',(253,253));d=ImageDraw.Draw(im);cx=cy=126
 # Six swept steel paddles, with a rolled leading edge, an overlap and a draining notch.
 for j in range(6):
  a=math.tau*j/6-.40
  def local(u,v):return (cx+u*math.cos(a)-v*math.sin(a),cy+u*math.sin(a)+v*math.cos(a))
  edges=curve((14,-5),(44,-11),(88,-22),(102,-32))+[(116,-23),(119,-17),(117,-13),(121,-8)]+curve((121,-8),(119,13),(101,32),(86,49))+curve((86,49),(57,41),(31,26),(14,11))
  color=[4,3,4,5,6,6][j]; poly(d,[local(u,v) for u,v in edges],steel[color])
  face=curve((21,-4),(64,-10),(98,-25),(110,-24))+[(119,-16),(114,-3)]+curve((114,-3),(84,6),(54,5),(21,7))
  poly(d,[local(u,v) for u,v in face],steel[min(8,color+2)])
  poly(d,[local(u,v) for u,v in [(45,16),(111,-3),(106,10),(87,25),(66,26)]],steel[color+1])
  lnpts=curve((37,22),(59,33),(78,40),(86,46));line(d,[local(u,v) for u,v in lnpts],steel[max(1,color-1)],2)
  for u,v,w in [(93,-11,16),(83,18,9),(98,-1,8)][:2+j%2]:
   poly(d,[local(u,v),local(u+w,v-5),local(u+w-3,v-2),local(u+2,v+2)],steel[min(8,color+2)])
  if j in (1,4):
   poly(d,[local(u,v) for u,v in [(71,8),(87,5),(91,13),(80,21),(74,17)]],steel[max(1,color-1)])
  for xx,yy in [(57,7),(93,-4)]:bx,by=local(xx,yy);bolt(d,round(bx),round(by),2)
 oval(d,cx,cy,23,23,steel[1]);oval(d,cx+1,cy-2,21,20,steel[5]);oval(d,cx+4,cy-5,15,13,steel[7]);oval(d,cx,cy,10,10,steel[3]);bolt(d,cx,cy,6)
 return im
def snowfan_layers():
 back=frozen_wall(layersize(info,(.44,.44)),351);d=ImageDraw.Draw(back);bw,bh=back.size
 # Behind the intake: the air descends through two older galleries.
 for x,y,w in [(13,105,76),(329,175,124),(182,248,80)]:
  poly(d,[(x,y+45),(x+4,y+21),(x+19,y+4),(x+w-19,y),(x+w-6,y+16),(x+w,y+65),(x,y+69)],ice[3]);poly(d,[(x+7,y+49),(x+16,y+27),(x+27,y+18),(x+w-24,y+15),(x+w-12,y+34),(x+w-6,y+60),(x+8,y+63)],ice[2])
  pipe(d,[(x+4,y+53),(x+w-14,y+53),(x+w,y+42)],5,ice)
 main=Image.new('RGBA',info['size']);d=ImageDraw.Draw(main)
 # Rough vertical split in glacier. Open spaces show parallax galleries.
 for left in (True,False):
  rr=random.Random(77 if left else 83)
  pts=[((43 if left else 443)+math.sin(y/48)*14+rr.randrange(-5,5),y) for y in range(-8,555,8)]
  outer=0 if left else WID_FAN
  poly(d,[(outer,-8),*pts,(outer,554)],ice[4 if left else 6])
  inner=[(x+(10 if left else -13)+4*math.sin(y*.023),y) for x,y in pts];poly(d,pts+inner[::-1],ice[3 if left else 7])
  for j in range(3,59,7):
   xx,yy=pts[j];line(d,[(xx,yy),(xx+(-11 if left else 8),yy+8),(xx+(-14 if left else 13),yy+20)],ice[5])
 # Anchor slabs, wind-duct scroll and support shoes.
 for x in (85,355):
  poly(d,[(x,327),(x+39,313),(x+62,461),(x+45,491),(x+19,486)],steel[2]);poly(d,[(x+10,328),(x+26,323),(x+46,457),(x+35,457)],steel[4])
 pipe(d,[(253,402),(253,437),(238,452),(88,452),(63,478)],53)
 for x in [131,201]:
  box(d,x,425,7,53,steel[2]);box(d,x+2,426,3,47,steel[6])
 cx,cy=247,240
 oval(d,cx,cy,156,154,steel[1]);oval(d,cx,cy-3,152,149,steel[4]);oval(d,cx+2,cy-6,139,135,steel[6]);oval(d,cx,cy,132,131,steel[1]);oval(d,cx+4,cy+5,119,118,steel[2])
 for a0,a1,k in [(188,250,5),(244,313,7),(310,349,8),(0,49,4),(50,112,3),(116,167,5)]:
  poly(d,arc(cx,cy,152,149,a0,a1)+arc(cx,cy,143,141,a1,a0),steel[k])
 for theta in [-160,-119,-70,-35,7,47,83,114,160]:
  x,y=arc(cx,cy,146,144,theta,theta,1)[0];bolt(d,round(x),round(y),3)
 for angle in [-136,-102,-39,8,44,128]:
  line(d,arc(cx,cy,125,122,angle,angle+15),steel[4],2)
 # Entry gallery, walkable bridge and ladder flights.
 for l,r,y in [(57,450,75),(57,163,153),(101,405,277),(155,442,383),(33,316,487)]:platform(d,l,r,y)
 for xx,yy,w in [(30,75,99),(316,75,135),(48,153,42),(326,383,72),(31,487,55)]:slab(d,xx,yy,w,xx+yy)
 for x,y1,y2 in [(102,75,153),(139,153,277),(371,277,383),(182,383,487)]:ladder(d,x,y1,y2)
 for l,r,y in [(176,236,75),(290,360,75),(282,342,383)]:
  line(d,[(l,y-1),(l,y-20),(r,y-20),(r,y-1)],steel[3],2)
 # Ice overhang & suspended motor isolators.
 top=[(x,16+7*math.sin(x/37)+5*math.cos(x/19)) for x in range(-3,485,5)]
 poly(d,[(0,0),(480,0),*reversed(top)],ice[7]);slab(d,193,12,115,984)
 for x in (156,318):
  line(d,[(x,13),(x,65),(x+7,83),(x+19,98)],steel[3],5);bolt(d,x+19,98)
 door(d,398,75,55,57);motor_door(d,81,487)
 box(d,53,101,37,49,steel[2]);box(d,56,104,31,38,steel[5]);box(d,59,109,11,21,steel[2]);line(d,[(66,125),(74,118)],warm[5],3);logo(d,79,112,steel[7]);lamp(d,57,96)
 pipe(d,[(49,115),(33,104),(33,70),(17,61)],7)
 # Frozen louvers above the bridge; a deep reveal at the entry and a clear town-side hatch.
 poly(d,[(185,30),(287,27),(297,34),(288,53),(184,55),(178,48)],steel[2]);poly(d,[(185,34),(287,30),(291,33),(282,49),(183,51)],steel[1])
 for j in range(5):
  x=199+j*18;y=38+round(2*math.sin(j))
  poly(d,[(x,y),(x+12,y-4),(x+14,y-1),(x+1,y+12),(x-5,y+13)],steel[5]);line(d,[(x+1,y),(x+12,y-4)],ice[8])
 # Reconnect engine suspension and carry its weight into a pocket of live ice.
 for xx,yy,tx,ty in [(175,98,179,109),(337,98,329,117)]:
  poly(d,[(xx-6,yy-3),(xx+3,yy-6),(tx+6,ty+2),(tx-6,ty+6)],steel[4]);bolt(d,xx,yy);bolt(d,tx,ty,4)
 poly(d,[(367,466),(399,470),(427,459),(453,455),(480,458),(480,509),(395,502),(367,491)],ice[3])
 slab(d,369,473,105,549);poly(d,[(365,470),(394,470),(397,475),(367,477)],steel[2])
 # Exterior is snow and a spruce behind the top door, far from the torn lower curtain.
 poly(d,[(379,69),(379,40),(385,28),(408,27),(415,34),(415,70)],ice[7]);poly(d,[(379,66),(390,60),(399,62),(414,54),(414,72),(379,72)],ice[9])
 for j in range(5):
  yy=31+j*6;xx=403+int(j*.3)
  poly(d,[(403,yy-6),(xx-2,yy+1),(xx-5-j,yy+5),(xx-2,yy+4),(xx+2,yy+2),(xx+6+j,yy+4),(xx+2,yy)],ice[3]);line(d,[(xx-2,yy),(xx-4-j,yy+3)],ice[7])
 pipe(d,[(45,112),(52,118),(57,118)],6);box(d,54,114,4,9,steel[2]);box(d,59,133,16,6,steel[3]);line(d,[(62,136),(70,136)],ice[7])
 for xx,yy in [(57,106),(86,138)]:bolt(d,xx,yy,2)
 line(d,[(64,125),(72,118)],warm[3],5);line(d,[(66,124),(74,117)],warm[5],2)
 # Elbow stamped as continuous iron, covering the rectangular joins of the old duct.
 elbow=arc(215,414,40,38,0,90)
 for j,col in enumerate([steel[2],steel[4],steel[5]]):
  rad=52-j*8
  poly(d,arc(215,414,rad,rad,0,90)+arc(215,414,rad-(10 if j<2 else 9),rad-(10 if j<2 else 9),90,0),col)
 line(d,arc(215,414,52,52,44,80),steel[6],2)
 # Rag curtain and a single thread of warm worklight behind it.
 poly(d,[(58,443),(65,437),(73,438),(72,455),(67,463),(64,450),(60,455)],ice[5]);line(d,[(62,444),(68,447),(69,452)],ice[7])
 poly(d,[(84,442),(90,446),(87,471),(81,482),(82,466)],steel[2]);line(d,[(86,449),(83,469)],warm[3])
 # Removable air filter box with a rag-wrapped spare. Its two feet meet the platform.
 box(d,259,464,43,23,steel[2]);poly(d,[(259,464),(268,458),(300,458),(303,464)],steel[5]);box(d,264,466,32,14,steel[3])
 for j in range(5):line(d,[(267+j*5,467),(273+j*5,477)],ice[5],2)
 line(d,[(303,458),(309,468),(310,480),(306,483),(303,474)],ice[6],3)
 front=Image.new('RGBA',layersize(info,(1.18,1.18)));f=ImageDraw.Draw(front);ww,hh=front.size
 for x in (0,ww-15):
  poly(f,[(x,0),(x+15,0),(x+13,85),(x+5,111),(x,72)],steel[2])
 poly(f,[(0,hh),(0,hh-42),(32,hh-30),(51,hh-15),(124,hh-7),(217,hh),(ww,hh),(ww,hh-23),(ww-42,hh-12),(ww-84,hh)],steel[2])
 return dict(back=back,main=main,front=front)
WID_FAN=480
def fan_preview():
 a,pr,ds=rooms(NAME);r=rotor();save(r,a/'rotor.png')
 g=Image.new('RGBA',(480,540));d=ImageDraw.Draw(g)
 platform(d,101,405,277);ladder(d,139,153,277);ladder(d,371,277,383)
 for x in (122,188,321,382):
  poly(d,[(x,279),(x+17,279),(x+7,288)],steel[3])
 for xx,ww in [(149,27),(218,47),(282,12),(341,17)]:
  poly(d,[(xx,276),(xx+ww,276),(xx+ww-2,278),(xx+4,279)],steel[5])
 for xx in [171,264,311]:line(d,[(xx,277),(xx-2,282)],steel[2])
 save(g,a/'guard.png')
 def moving(im,cam):
  im.alpha_composite(r,(247-126-cam[0],240-126-cam[1]));im.alpha_composite(g.crop((cam[0],cam[1],cam[0]+480,cam[1]+270)))
 painting(NAME,info,snowfan_layers,shots,moving)
if __name__=='__main__' and '--preview' in sys.argv: fan_preview()


def finals(name,labels,first):
 a,pr,_=rooms(name)
 for label in labels:save(Image.open(pr/('current_'+label+'.png')),pr/('final_'+label+'.png'))
 save(Image.open(pr/('current_'+first+'.png')),pr/'final.png')
 save(Image.open(pr/('current_'+first+'_4x.png')),pr/'final_1920.png')
def inspect_room(name,labels,mechanical=False):
 from snowfield_art import components
 import subprocess
 a,pr,_=rooms(name)
 for lay in ['main','front']+(['guard','rotor'] if mechanical else []):
  pix=np.array(Image.open(a/(lay+'.png')));m=pix[:,:,3]>0
  assert set(np.unique(pix[:,:,3]))<={0,255}
  lab,num=components(m,wrap=False)
  for k in range(1,num+1):
   if lay=='rotor':assert lab[126,126]==k; continue
   if lay=='guard':assert np.any((lab==k)&(np.array(Image.open(a/'main.png'))[:,:,3]>0));continue
   yy,xx=np.nonzero(lab==k)
   assert xx.min()==0 or yy.min()==0 or xx.max()==m.shape[1]-1 or yy.max()==m.shape[0]-1,(name,lay,k)
 for label in labels:
  res=subprocess.run([sys.executable,'-B','-m','oscarkit.checks',str(pr/('final_'+label+'.png')),'--school','block_room'],cwd='/Users/jiamulin/Desktop/程序programs/AI Oscar',text=True,capture_output=True)
  print(res.stdout);assert '0 FAIL' in res.stdout
if __name__=='__main__':
 if '--preview' in sys.argv:finals(NAME,shots,'bottom')
 if '--check' in sys.argv:inspect_room(NAME,shots,True)

