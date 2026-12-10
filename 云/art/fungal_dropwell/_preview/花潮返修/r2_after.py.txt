"""《云》真菌星 · 分拣井。原生 480×540 三层竖井。左上方花潮漫光。
远处潮湿衬壁 / 中层生锈的双斗链、菌裙与走道 / 前面残破的井圈和绳根。
自选很亮档，反光来自井外。色阶使用 oscarkit 的 OKLCh。--design 布局，--thumbs 颜色草稿，其余参数见 --help。
"""
from pathlib import Path
from functools import lru_cache
import sys,math,random,json,argparse
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,'/Users/jiamulin/Desktop/程序programs/AI Oscar')
import oscarkit
from oscarkit.palette import from_lch,to_lab,oklab_to_srgb
from oscarkit.checks import check_image,report
import fungal_codex_art as F
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'art/fungal_dropwell'; DES=OUT/'_design'; PRE=OUT/'_preview'
W,H=480,540
N={'bottom':[198,497],'foot':[108,497],'cache':[56,497],'sump':[410,497],'low':[108,368],'turn':[314,368],'mid':[314,286],'office':[423,286],'hinge':[230,286],'upper':[230,165],'rise':[130,165],'cap':[130,78],'lip':[65,78]}
E=[('cache','foot','walk'),('foot','bottom','walk'),('bottom','sump','walk'),('foot','low','ladder'),('low','turn','platform'),('turn','mid','ladder'),('mid','office','walk'),('mid','hinge','platform'),('hinge','upper','ladder'),('upper','rise','platform'),('rise','cap','ladder'),('cap','lip','walk')]
S={'back':(.42,.42),'main':(1,1),'front':(1.15,1.18)}
def world():
 return {'size':[W,H],'spawn':'bottom','nodes':N,'paths':[dict(a=a,b=b,kind=k,points=[N[a],N[b]]) for a,b,k in E], 'doors':[{'at':'lip','to':'fungal_bellworks','entry':'throat'},{'at':'office','to':'fungal_weighhouse','entry':'hatch'}],'layers':[{'name':n,'speed':v} for n,v in S.items()]}
def line(d,pts,col,w=1): d.line([(round(x),round(y)) for x,y in pts],fill=col,width=w,joint='curve')
def poly(d,pts,col): d.polygon([(round(x),round(y)) for x,y in pts],fill=col)
def rect(d,x,y,r,b,c): d.rectangle((int(x),int(y),int(r),int(b)),fill=c)
def design():
 im=Image.new('RGB',(W,H),'#b1a7a4'); d=ImageDraw.Draw(im)
 for x,y,w,h,c in [(20,0,32,530,'#544e59'),(419,0,60,530,'#544e59'),(28,495,440,45,'#53546c'),(251,0,109,445,'#796880'),(10,411,133,86,'#b85083'),(385,212,76,74,'#715f65'),(38,467,42,30,'#646871')]:rect(d,x,y,x+w,y+h,c)
 for a,b,k in E:line(d,[N[a],N[b]],'#5b666e' if k!='ladder' else '#5c705d',10 if k!='ladder' else 5);line(d,[N[a],N[b]],'#ffdc82',2)
 for n in ('office','lip','bottom'):x,y=N[n];d.ellipse((x-3,y-6,x+3,y),fill='#f6f2de')
 im.save(DES/'布局.png');(OUT/'walk.json').write_text(json.dumps(world(),ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__' and '--design' in sys.argv: design();sys.exit()
@lru_cache(None)
def C(l,c,h):return tuple(int(z) for z in from_lch(l,c,h))
def mix(a,b,t):
 la,lb=to_lab(a),to_lab(b)
 return tuple(int(v) for v in oklab_to_srgb((la+(lb-la)*t)[None])[0])
def oval(d,x,y,w,h,c):d.ellipse((round(x-w),round(y-h),round(x+w),round(y+h)),fill=c)
def thumbs():
 for n,t in [('mid',-.10),('bright',.045)]:
  im=Image.new('RGB',(480,270),C(.69+t,.044,293));d=ImageDraw.Draw(im)
  poly(d,[(0,0),(230,0),(142,130),(48,222),(0,239)],C(.79+t,.052,38))
  for x,w in [(25,15),(347,12),(426,24)]:rect(d,x,0,x+w,270,C(.58+t,.04,285))
  rect(d,269,0,280,225,C(.31,.038,249));rect(d,329,0,337,225,C(.35,.041,216))
  for x,y in [(267,-8),(264,111),(278,228)]:
   poly(d,[(x-26,y),(x+64,y+15),(x+56,y+48),(x+7,y+43)],C(.48+t/2,.052,232))
   poly(d,[(x-26,y),(x+47,y+3),(x+64,y+15),(x+11,y+16)],C(.59+t/2,.058,321))
  for a,b,k in E:
   aa,bb=N[a],N[b];line(d,[(aa[0],aa[1]-270),(bb[0],bb[1]-270)],C(.32,.042,233),9 if k!='ladder' else 5)
  poly(d,[(0,225),(87,220),(144,226),(311,226),(449,223),(479,220),(479,270),(0,270)],C(.24,.042,240))
  for x,y,r,tilt in [(54,155,59,2),(99,183,39,-12),(26,197,33,9),(391,207,18,-3)]:
   poly(d,[(x-7,224),(x-6,y),(x+1,y-4),(x+8,226)],C(.31,.061,183))
   poly(d,[(x-r,y+tilt),(x-r*.7,y-13),(x-r*.2,y-20),(x+r*.38,y-17),(x+r,y-tilt),(x+r*.3,y+8),(x-r*.3,y+9)],C(.62,.17,345))
  frame=F.chen_idle();im.paste(frame,(170,172),frame);im.save(PRE/'thumbs'/f'thumb_{n}.png')
if __name__=='__main__' and '--thumbs' in sys.argv:thumbs();sys.exit()
from math import sin,cos,pi
P=F.Palette('bright'); G=P.leaf; B=P.bark; M=P.petals
I=[C(.17+.048*j,.032+.011*sin(j*.29),263-4.5*j) for j in range(13)]
T=[C(.22+.049*j,.035+.02*sin(j*.3),290+5*j) for j in range(12)]
V=[C(.30+.045*j,.025+.014*sin(.4*j),281+5.7*j) for j in range(12)]
def blank(size):return Image.new('RGBA',size)
def slopes(d,ps,col):line(d,ps,col,1)
def curve(p0,p1,p2,p3,ns=21):
 out=[]
 for i in range(ns+1):
  t=i/ns;s=1-t;out.append((s*s*s*p0[0]+3*s*s*t*p1[0]+3*s*t*t*p2[0]+t*t*t*p3[0],s*s*s*p0[1]+3*s*s*t*p1[1]+3*s*t*t*p2[1]+t*t*t*p3[1]))
 return out
def beam(d,a,b,w,pal=I):
 x,y=a;u,v=b;le=math.hypot(u-x,v-y);nx=(v-y)/le*w/2;ny=(x-u)/le*w/2
 if ny>0 or (ny==0 and nx>0):nx=-nx;ny=-ny
 def side(k):return [(x+k*nx,y+k*ny),(u+k*nx,v+k*ny)]
 poly(d,side(1)+side(-1)[::-1],pal[3]);poly(d,side(.75)+side(-.52)[::-1],pal[5]);poly(d,side(.92)+side(.57)[::-1],pal[7])
def riv(d,x,y,s=2):
 oval(d,x,y,s+1,s+1,I[2]);oval(d,x,y-1,s,s,I[5]);line(d,[(x-s+1,y-1),(x,y-2)],I[8])
def cheek(d,x,y,r):
 for rr,j in [(r,2),(r-2,5),(r-5,4),(r*.65,3),(r*.5,6),(r*.26,3)]:oval(d,x,y,rr,rr,I[j])
 for a in (.4,2.49,4.6):
  xx=x+cos(a)*r*.77;yy=y+sin(a)*r*.77;oval(d,xx,yy,2,2,I[3])
def background():
 h=384;im=blank((480,h));d=ImageDraw.Draw(im);rng=random.Random(9302)
 y,x=np.mgrid[:h,:480]
 v=np.clip((.52+.34*np.exp(-((x-146+.12*y)/163)**2)+.13*np.cos((y+x*.08)*.009)-.19*x/480+.034*np.sin(y*.035+x*.016)),0,1.1)
 pal=[C(.40+j*.045,.031+.009*sin(j*.5),270+j*9) for j in range(12)]
 a=np.ones((h,480,4),np.uint8)*255;a[:,:,:3]=np.array(pal)[np.clip((v*10).astype(int),0,11)];im=Image.fromarray(a);d=ImageDraw.Draw(im)
 # Behind the shaft, several hollow bends in a faded, dismantled sorting lane.
 for x0,y0,w,hh in [(15,36,87,147),(158,4,98,133),(362,13,116,177),(21,216,105,123),(237,169,111,173)]:
  c=mix(V[7],pal[7],.57);edges=[(x0,y0+hh),(x0+2,y0+24),(x0+w*.27,y0+4),(x0+w*.72,y0),(x0+w-3,y0+14),(x0+w,y0+hh)]
  poly(d,edges,c);edges=[(x0+7,y0+hh),(x0+8,y0+29),(x0+w*.29,y0+11),(x0+w*.72,y0+8),(x0+w-9,y0+17),(x0+w-7,y0+hh)]
  poly(d,edges,mix(c,V[5],.57))
  for j in range(3):
   xx=x0+16+j*(w-28)/3;line(d,[(xx,y0+27),(xx-1,y0+hh-3)],mix(c,V[8],.22),3)
  poly(d,[(x0+6,y0+hh-3),(x0+w-5,y0+hh-3),(x0+w+4,y0+hh+2),(x0+2,y0+hh+4)],c)
 for x0,ww in [(0,30),(439,25)]:
  rect(d,x0,0,x0+ww,h,V[5]);rect(d,x0+3,0,x0+ww-6,h,V[7])
 for yy in (151,329):
  for j in range(3):
   pts=curve((-23,yy+2*j),(87,yy+61+j),(282,yy-18+j*10),(486,yy-26+j*8))
   line(d,pts,mix(V[7],pal[8],.36),2 if j==1 else 1)
 # Light falls through the broken left-hand chute. Stepped tonal panes preserve crisp pixels.
 a=np.array(im);dst=np.array(C(.89,.057,66));slope=x*.87+y
 lum=np.where((slope>81)&(slope<191),.23,np.where((slope>70)&(slope<223),.12,0))
 a[:,:,:3]=(a[:,:,:3]*(1-lum[:,:,None])+dst*lum[:,:,None]).astype('uint8')
 return Image.fromarray(a)
def plate(d,x,y,w,h,p,seed):
 r=random.Random(seed);p0=p[3];poly(d,[(x+3,y),(x+w-5,y+2),(x+w,y+6),(x+w-2,y+h-2),(x+4,y+h),(x,y+h-3),(x+1,y+9)],p0)
 poly(d,[(x+3,y+1),(x+w-5,y+3),(x+w-4,y+7),(x+w*.39,y+5),(x+2,y+8)],p[6])
 poly(d,[(x+4,y+9),(x+w*.72,y+7),(x+w*.66,y+h*.46),(x+w*.49,y+h*.54),(x+w*.47,y+h*.74),(x+3,y+h*.8)],p[4])
 for i in range(max(2,round(w/11))):
  a=x+r.randint(4,w-5);b=y+r.randint(7,h-4);ww=r.randint(2,9);line(d,[(a,b),(a+ww*.5,b-2),(a+ww,b-2)],p[5])
 for a in (x+6,x+w-6):riv(d,a,y+8,1)
def backing(d):
 rib_shoring(d)
 # A braced crosshead bolted into the right cheek supports the main chain wheel and steel scoops.
 beam(d,(345,46),(478,9),14);beam(d,(370,49),(465,63),10);beam(d,(452,11),(402,48),6)
 beam(d,(281,-5),(281,399),12);beam(d,(335,-5),(335,398),9)
 for x in (282,335):
  for y in range(63,395,32):
   oval(d,x,y,3,6,I[2]);oval(d,x-1,y-2,1,2,I[6])
 for x,y,r in [(307,38,37),(306,399,28)]:
  cheek(d,x,y,r);beam(d,(x-32,y),(x+37,y),7);riv(d,x,y,3)
def bucket(d,x,y,sc,angle,seed):
 # Rolled and pressed out of an oval sheet, the mouth and the three nested panels bow together.
 rng=random.Random(seed);dent={11:2.5,19:-3,23:5}[seed]
 def cv(p):return [(x+sc*(a*cos(angle)-b*sin(angle)),y+sc*(a*sin(angle)+b*cos(angle))) for a,b in p]
 def fill(q,c):poly(d,cv(profile(q)),c)
 def stroke(q,c,w):line(d,cv(profile(q)),c,w)
 rim=[(-62,-17),(-54,-14),(-38,-10),(-17,-8),(3,-9),(26,-11),(47,-14),(61,-17)]
 outer=[(-62,-17),(-56,-26),(-43,-30),(-15,-34),(15,-35),(44,-32),(57,-26),(62,-17),(56,3),(48,16),(35,24),(11,31),(-13,35+dent),(-32,31+dent),(-47,20),(-56,7),(-62,-17)]
 fill(outer,Cast[3])
 fill([(-58,-19),(-49,-27),(-22,-32),(13,-32),(47,-28),(58,-22),(58,-17),(42,-13),(16,-11),(-21,-8),(-51,-13),(-58,-19)],Cast[1])
 fill([(-59,-16),(-47,-13),(-36,-7),(-30,6),(-22,20),(-12,29+dent),(-19,33+dent),(-34,29+dent),(-47,18),(-55,2),(-59,-16)],Defects[3])
 fill([(-57,-14),(-51,-12),(-48,-5),(-41,9),(-39,16),(-42,17),(-49,10),(-53,1),(-57,-14)],Defects[5])
 fill([(-43,-11),(-18,-5),(9,-6),(45,-12),(60,-16),(54,1),(45,12),(29,18),(7,23),(-10,26+dent),(-25,23+dent),(-35,10),(-43,-11)],Cast[5])
 fill([(-35,-6),(-21,-6),(3,-7),(19,-8),(35,-9),(28,-5),(21,1),(15,10),(3,15),(-11,15),(-26,9),(-35,-6)],Cast[6])
 stroke([(-47,-13),(-39,-8),(-32,9),(-23,23+dent),(-13,29+dent)],Cast[4],3)
 stroke(rim,Cast[7],3);stroke(rim[1:4],Cast[9],1)
 # Drain slots stretch towards the bent side of the bowl. Only one edge catches a faint reflection.
 for ii in range(2):
  for j in range((4 if ii else 5)+(seed==23)):
   a=-21+j*11+ii*4;b=-2+ii*9-.064*a-.0011*(a+6)**2;le=rng.randrange(3,7)
   fill([(a-2,b+1),(a-1,b-1),(a+1,b-1),(a+2,b+1),(a+.2,b+le),(a-1,b+le-1),(a-2,b+1)],Cast[3])
   if not (ii+j)%2:stroke([(a-1,b+le),(a+1,b+le),(a+2,b+le-2)],Cast[7],1)
 for a,b in [(-49,-15),(41,-13),(-25,24+dent)]:
  xx,yy=cv([(a,b)])[0];riv(d,xx,yy,1)

def deck(d,x0,x1,y,support,seed):
 rng=random.Random(seed);band=8
 if support:
  for a,b in support:beam(d,a,b,5)
 poly(d,[(x0,y),(x1,y),(x1,y+6),(x1-5,y+8),(x0+6,y+10),(x0,y+7)],I[2])
 poly(d,[(x0,y),(x1,y),(x1-2,y+3),(x0+1,y+3)],I[6])
 x=x0+2
 while x<x1-4:
  le=rng.randint(15,39);u=min(x1-3,x+le);poly(d,[(x,y),(u,y),(u-1,y+2),(x+1,y+2)],I[rng.choice([6,7,8])]);x+=le+2
 for x in range(x0+8,x1-4,23):
  line(d,[(x,y+5),(x+8,y+5)],I[4])
def ladder(d,x,y0,y1):
 for u in (x-6,x+6):
  rect(d,u-1,y0-2,u+1,y1,I[2]);line(d,[(u-1,y0-2),(u-1,y1-4)],I[6])
 for yy in range(y0+5,y1-3,9):
  line(d,[(x-6,yy),(x+5,yy)],I[4],3);line(d,[(x-4,yy-1),(x+4,yy-1)],I[7])
def wallcap(im,x,y,rise,radius,lean,tilt,age,seed,h=0):
 sprite,pad=F.mushroom(P,(0,h or max(25,round(radius*1.5)),radius,rise,lean,tilt,age),0,seed)
 im.alpha_composite(sprite,(x-pad,y-sprite.height+1))
def shelf(d,x,y,r,s,seed):
 # A polypore is rooted directly into steel; gills converge at that contact.
 rng=random.Random(seed);tilt=rng.uniform(-.10,.10)
 p=[]
 for i in range(21):
  u=i/20;z=sin(u*pi*.99);p.append((x+s*r*u,y+r*(tilt*u-.19*z-.12*u)))
 q=[(a,b-r*(.18+.055*sin(i*.45))*sin(i*pi/20)**.62) for i,(a,b) in enumerate(p)]
 low=[(a,b+r*.16*sin(i*pi/20)) for i,(a,b) in enumerate(p)]
 poly(d,p+low[::-1],M[3]);poly(d,q+p[::-1],M[6])
 for i in range(3,20,2):
  a,b=p[i];poly(d,[(x+s*r*.12,y),(a,b),(a+s*r*.035,b+.6),(x+s*r*.36,y-.03*r)],M[4])
 for i in range(2):
  lo=3+i*5;hi=lo+rng.randint(3,7);poly(d,q[lo:hi+1]+[(a,b+2+i) for a,b in q[lo:hi+1]][::-1],M[8-i])
 line(d,p[6:15],M[7])
def portals(d):
 for x,y,w,h in [(16,78,66,58),(387,286,78,77)]:
  facing=1 if x<50 else -1
  beam(d,(x-5 if facing==1 else x+w+8,y+16),(x+w-3 if facing==1 else x+3,y+2),6)
  poly(d,[(x-2,y),(x,y-h+13),(x+13,y-h),(x+w-9,y-h),(x+w,y-h+8),(x+w-2,y)],I[3])
  poly(d,[(x+5,y),(x+6,y-h+16),(x+15,y-h+7),(x+w-10,y-h+6),(x+w-7,y-h+11),(x+w-7,y)],I[7])
  poly(d,[(x+11,y),(x+11,y-h+19),(x+19,y-h+13),(x+w-15,y-h+12),(x+w-12,y-h+16),(x+w-12,y)],I[1])
  poly(d,[(x+12,y-2),(x+12,y-h+20),(x+21,y-h+13),(x+23,y-h+13),(x+21,y-3)],T[5])
  for j in range(2):line(d,[(x+19,y-h+18+4*j),(x+w-14,y-h+18+4*j)],I[4])
  rect(d,x+w-16,y-29,x+w-12,y-21,T[5]);oval(d,x+w-15,y-27,1,1,T[8])
def front():
 im=blank((480,589));d=ImageDraw.Draw(im)
 # A few thick strands spiral round the old liner. Split tips droop from two knots only.
 for x,s,y,span,breadth,seed in [(0,1,8,121,10,55),(479,-1,79,186,14,64),(0,1,327,137,13,74),(479,-1,462,92,10,94)]:
  rng=random.Random(seed)
  def cv(ps):return [(x+s*dx,y+dy) for dx,dy in ps]
  p=profile(cv([(-6,-10),(1,4),(.67*breadth,.29*span),(breadth,.49*span),(.86*breadth,.57*span),(.49*breadth,.68*span),(2,span*.88),(-4,span+6)]))
  for j,(u,v) in enumerate(zip(p,p[1:])):
   f=j/len(p);ex=2.6+3.4*sin(f*pi)**2+1.8*cos(4*pi*f);n=int(round(ex));line(d,[u,v],G[1],max(2,n))
  line(d,[(a+s*1.7,b) for a,b in p[8:26]],G[2],2)
  rib=profile(cv([(-6,span*.61),(3,span*.58),(breadth*.87,span*.56),(breadth*1.1,span*.48),(breadth*.58,span*.28)]));line(d,rib,G[2],2)
  t=y+round(span*.63);fork=[(x-s*2,t-21),(x+s*6,t-8),(x+s*9,t-1),(x+s*7,t+7),(x+s*2,t+14),(x-s*3,t+18)]
  poly(d,profile(fork),G[1])
  if seed in (55,74,94):
   # Polypores are seen from beneath here. Their exposed ridges are deliberately darker than the main caps.
   radius={55:13,74:20,94:18}[seed];u=x+s*5
   outer=profile([(u,t),(u+s*radius*.33,t-7),(u+s*radius*.56,t-8),(u+s*radius,t-6),(u+s*radius*1.07,t-4),(u+s*radius*.61,t-3),(u+s*radius*.4,t+1),(u,t+1)])
   poly(d,outer,M[2]);line(d,outer[5:24],M[4],2);line(d,outer[12:17],M[5])
   if seed==74:shelf(d,x,t+8,13,s,91)
  if seed in (64,94):
   b=profile([(x+s*3,t-20),(x+s*10,t-8),(x+s*10,t+5),(x+s*14,t+12),(x+s*14,t+21)])
   line(d,b,G[1],3);line(d,b[-4:],G[2])
 return im

def floor(d):
 rng=random.Random(761)
 poly(d,[(0,489),(24,483),(47,489),(66,485),(85,492),(128,495),(168,496),(270,495),(333,497),(405,494),(453,488),(479,483),(479,540),(0,540)],G[1])
 poly(d,[(0,492),(43,488),(89,494),(144,496),(216,496),(304,495),(371,495),(446,492),(479,486),(479,500),(430,504),(340,508),(258,506),(134,510),(53,502),(0,507)],G[4])
 poly(d,[(23,497),(81,494),(120,496),(171,497),(258,496),(342,497),(374,495),(391,497),(322,500),(246,499),(152,502),(99,499)],G[7])
 for j in range(42):
  x=rng.randrange(480);y=rng.randrange(505,541);ww=rng.randrange(5,36);hh=rng.randrange(2,8)
  poly(d,[(x,y),(x+ww*.21,y-hh*.5),(x+ww*.75,y-hh),(x+ww,y-1),(x+ww*.6,y+hh*.32),(x+ww*.2,y+hh*.3)],G[rng.choice((1,2,2,3))])
def gear_floor(d):
 # A jammed sorting grate and the little punch-card tin, both lodged in the sump floor.
 poly(d,[(376,495),(388,477),(421,470),(452,475),(460,492),(425,498)],I[4])
 poly(d,[(381,491),(390,479),(422,473),(447,476),(428,485)],I[6])
 for n in range(6):
  u=393+6*n;y=479-n*.72;line(d,[(u,y),(u-4,y+5)],I[2],2)
 plate(d,36,470,44,24,I,434)
 poly(d,[(39,471),(44,462),(64,460),(78,466),(78,472)],T[4])
 rect(d,49,469,66,483,I[2]);poly(d,[(51,471),(62,470),(65,474),(62,480),(52,479)],T[8]);line(d,[(54,476),(60,475)],T[4])
def main():
 im=blank((W,H));d=ImageDraw.Draw(im);backing(d)
 for x,y,sc,rot,seed in [(295,116,.88,-.08,11),(308,247,.79,.1,19),(294,361,1.0,-.14,23)]:
  bucket(d,x,y,sc,rot,seed)
 portals(d)
 for x0,x1,y,sup in [(12,141,78,[((33,106),(99,80))]),(113,240,165,[((228,204),(163,169))]),(215,466,286,[((452,340),(360,290)),((336,310),(288,288))]),(42,329,368,[((41,411),(132,371)),((280,403),(313,371))])]:
  deck(d,x0,x1,y,sup,x0)
 for a,b,k in E:
  if k=='ladder':x=N[a][0];yy=sorted((N[a][1],N[b][1]));ladder(d,x,*yy)
 floor(d);gear_floor(d)
 for x,y,rise,r,lean,tilt,age,seed,h in [(42,496,21,51,-1,-6,2,571,94),(63,495,14,25,6,3,1,27,54),(15,495,16,35,-6,5,1,78,64),(410,496,8,19,-6,-3,3,990,37),(373,495,5,13,4,1,0,544,22),(22,496,5,10,3,-2,0,28,18)]:
  wallcap(im,x,y,rise,r,lean,tilt,age,seed,h)
 for x,y,r,s,seed in [(32,128,26,1,13),(35,132,15,1,35),(282,201,35,-1,40),(282,212,19,-1,23),(335,315,27,1,4),(335,322,19,1,11),(32,392,42,1,15),(32,400,24,1,19),(451,410,37,-1,344),(451,414,24,-1,345)]:shelf(d,x,y,r,s,seed)
 return im
def scrap(d,cx,cy,s,seed):
 # ship-canister collars, crumpled foil, radiator teeth; everything rests within the bowl's lip
 rng=random.Random(seed)
 def pts(a):return [(cx+x*s,cy+y*s) for x,y in a]
 for j in range(6):
  x=-33+j*11+rng.randrange(-2,2);y=rng.randrange(-4,4);w=rng.randrange(7,16);hh=rng.randrange(6,16)
  poly(d,pts([(x-4,y+3),(x-5,y-hh+4),(x+3,y-hh),(x+w-3,y-hh+2),(x+w,y-1),(x+4,y+6)]),[T[5],I[5],G[3]][j%3])
  poly(d,pts([(x-5,y-hh+4),(x+3,y-hh),(x+w-3,y-hh+2),(x+w-7,y-hh+5),(x+3,y-hh+3)]),[T[8],I[8],G[6]][j%3])
  if j%2==0:line(d,pts([(x+4,y-hh+4),(x+5,y-3),(x+10,y-4)]),I[2])
 if seed==11:
  for j in range(5):line(d,pts([(-24+j*3,-5),(-29+j*3,-14-j%2)]),I[8],2)
 elif seed==19:
  oval(d,cx+19*s,cy-5*s,10*s,6*s,T[6]);oval(d,cx+19*s,cy-6*s,6*s,3*s,T[3])
 else:
  poly(d,pts([(-31,0),(-18,-16),(-8,-17),(-4,-14),(-18,1)]),I[8]);line(d,pts([(-23,-4),(-16,-12),(-9,-13)]),I[4],2)
def r1back(im):
 d=ImageDraw.Draw(im);rng=random.Random(812)
 # exposed manifold pipe under the walkways, with flanged joints and a missing section.
 for x,y,w in [(19,35,75),(167,7,72),(370,15,81),(26,221,84),(241,176,91)]:
  col=V[7];e=mix(col,V[9],.23);sh=mix(col,V[4],.48)
  for j in range(4):
   a=x+8+j*16;top=y+33+j*3;end=top+43+j%2*14
   poly(d,[(a,top+4),(a+1,top),(a+6,top+1),(a+7,end),(a+3,end+4),(a,end+3)],sh)
   line(d,[(a+1,top+4),(a+2,end-2)],e,2)
   rect(d,a-2,end-14,a+8,end-9,sh);line(d,[(a-1,end-13),(a+7,end-13)],e)
  line(d,[(x+3,y+44),(x+22,y+31),(x+w,y+29)],sh,4);line(d,[(x+3,y+42),(x+22,y+29),(x+w,y+27)],e)
 # stains descend from the cracks, sharing the hue of the lit wall beneath each foot
 for j in range(48):
  xx,yy=rng.randrange(480),rng.randrange(384);c=im.getpixel((xx,yy))[:3]
  wd=rng.randint(2,12);ln=rng.randint(6,26);cc=mix(c,V[5],.12)
  poly(d,[(xx,yy),(xx+wd,yy-2),(xx+wd-1,yy+4),(xx+wd*.5,yy+3),(xx+wd*.45,yy+ln),(xx+1,yy+ln*.76)],cc)
def r1main(im):
 d=ImageDraw.Draw(im)
 poly(d,[(319,26),(348,30),(361,37),(358,49),(344,58),(320,55)],I[4]);beam(d,(310,40),(351,44),11);riv(d,347,43,4);riv(d,326,40,2)
 for x,y,s,seed in [(294,102,.78,11),(305,236,.66,19),(292,345,.90,23)]:scrap(d,x,y,s,seed)
 # The weighhouse glimpsed through the hatch: salmon enamel box with flywheel silhouette.
 poly(d,[(410,276),(410,234),(416,229),(450,229),(450,279)],T[3]);poly(d,[(417,234),(444,233),(444,269),(416,269)],T[6])
 rect(d,421,239,438,267,T[7]);line(d,[(422,259),(437,258)],T[4],2)
 rect(d,423,253,435,257,I[4]);line(d,[(426,251),(431,244),(433,244),(435,253)],I[4])
 for j in range(3):poly(d,[(412,277-j*3),(449,277-j*3),(445-j*2,279-j*3),(414,279-j*3)],I[4+j])
 # A full-sized short gate slatted up into daylight at the top, a very different silhouette.
 poly(d,[(40,74),(40,42),(48,36),(66,36),(66,74)],G[5]);poly(d,[(41,49),(66,40),(66,53),(49,62),(41,62)],G[7])
 for x in (47,61):rect(d,x,37,x+2,75,I[3])
 for y in (41,48):line(d,[(40,y),(68,y)],I[4],2)
 # Re-display the metal tag where the fungus has pushed the lid open, in front of the left stem.
 poly(d,[(36,493),(42,480),(56,478),(61,482),(58,492)],I[2]);poly(d,[(41,480),(48,467),(58,466),(62,470),(54,482)],T[8])
 poly(d,[(44,480),(52,470),(58,470),(53,480)],T[6]);oval(d,54,470,1,1,T[3]);line(d,[(48,478),(53,473)],T[9])
 for x,y,ww in [(123,502,75),(207,508,58),(282,500,46),(340,503,37)]:
  poly(d,[(x,y),(x+ww*.22,y-2),(x+ww*.68,y-2),(x+ww,y-4),(x+ww*.83,y),(x+ww*.46,y+1),(x+ww*.24,y),(x+4,y+2)],G[3])
  line(d,[(x+5,y),(x+ww*.3,y-1),(x+ww*.52,y-1)],G[6])
 for x,y in [(139,512),(264,507),(358,516)]:
  poly(d,[(x,y),(x+4,y-6),(x+9,y-7),(x+7,y-2),(x+20,y-2),(x+19,y),(x+3,y+1)],I[5]);line(d,[(x+4,y-3),(x+8,y-6)],I[8])

def vein(d,parts,thick,seed):
 rng=random.Random(seed);ps=[]
 for j,c in enumerate(parts):ps+=curve(*c,ns=14)[int(j>0):]
 line(d,ps,G[1],thick+3);line(d,ps,G[3],thick);line(d,[(x-1,y) for x,y in ps],G[5],max(1,thick//3))
 for j in range(4,len(ps)-1,7):
  x,y=ps[j];sgn=rng.choice((-1,1));le=rng.randint(7,20)
  p=curve((x,y),(x+sgn*7,y+4),(x+sgn*(le-4),y-8),(x+sgn*le,y-9));line(d,p,G[3],2)
def r2main(im):
 d=ImageDraw.Draw(im)
 # bracket physically crosses to the left wall, leaving the width above it clear to walk
 beam(d,(34,207),(122,166),7);beam(d,(35,188),(77,188),4)
 for x,y in [(37,205),(42,188),(120,167)]:riv(d,x,y,2)
 # Roots change scale and hue as the shafts dry toward daylight. They stay bonded to seam and chain.
 vein(d,[((340,407),(350,362),(314,345),(330,314)),((330,314),(341,287),(341,263),(323,248)),((323,248),(309,235),(340,222),(334,194)),((334,194),(328,178),(336,172),(335,161))],5,2321)
 vein(d,[((284,205),(293,185),(263,180),(278,150)),((278,150),(289,130),(270,123),(273,107)),((273,107),(281,85),(290,87),(280,65))],4,251)
 vein(d,[((41,492),(19,453),(44,434),(36,409)),((36,409),(26,396),(52,388),(36,364))],6,220)
 for x,y,r,s in [(277,153,23,-1),(283,168,16,1),(282,186,11,-1),(336,192,22,1),(329,317,36,1),(332,324,15,-1),(337,382,28,1),(336,390,18,1),(36,431,22,1)]:
  shelf(d,x,y,r,s,y+3)
 for a,b,c in [(302,111,1),(309,254,2),(299,358,3)]:
  for j in range(3):
   x=a+j*10;ln=(7+((7*c+j*11)%15))
   poly(d,[(x,b+j),(x+3,b+j),(x+1,b+ln),(x-1,b+ln+3)],I[3]);line(d,[(x+2,b+j+1),(x+1,b+ln-3)],I[5],1)
 # place front rungs back over the loaded lower spoon
 ladder(d,314,286,368);deck(d,298,326,368,None,69)
 # a partially released weighing-room swing door opens into a deep side gap, warm light at the foot
 poly(d,[(444,231),(449,229),(449,280),(439,277),(442,274)],I[1])
 line(d,[(444,231),(444,272),(440,277)],T[8],2);oval(d,442,260,1,2,T[8])
 poly(d,[(417,278),(440,276),(444,278),(433,280),(415,281),(407,282)],T[6])
 # A bent pail, a tinted skin of oil at the stem foot and a partly submerged spring clip.
 poly(d,[(264,507),(270,497),(277,498),(280,504),(287,504),(286,509),(273,512)],T[4]);poly(d,[(269,502),(270,498),(277,499),(278,503)],I[7])
 oval(d,272,500,4,2,I[3]);line(d,curve((355,515),(353,506),(368,501),(368,510)),I[6],2)
 for x,y,w in [(39,501,43),(68,507,36),(346,505,17),(398,502,28)]:
  poly(d,[(x,y),(x+w*.22,y-1),(x+w*.6,y-1),(x+w,y-3),(x+w*.72,y),(x+w*.32,y+1)],mix(G[3],M[4],.42))
 for x,y,r in [(426,488,3),(433,490,5),(451,488,4)]:shelf(d,x,y,r,1,y+x)

VIEWS={'bottom':((0,270),(198,497)),'middle':((0,135),(375,286)),'top':((0,0),(164,165))}
ENAMEL=[C(*v) for v in ((.29,.029,270),(.70,.059,15),(.81,.043,29),(.34,.039,201))]
def enamel_pan(d,x,y):
    """The same chipped enamel routing plate is bolted to both faces of the passage."""
    def ps(a):return [(x+i,y+j) for i,j in a]
    shadow,clay,lit,ink=ENAMEL
    shape=[(-10,-5),(-8,-7),(6,-7),(7,-5),(10,-4),(10,5),(8,7),(-9,7),(-10,5)]
    d.polygon(ps([(a+1,b+1) for a,b in shape]),fill=shadow)
    d.polygon(ps(shape),fill=clay)
    d.line(ps([(-9,-5),(-7,-6),(4,-6)]),fill=lit)
    # Old stamped line descends from a lifting eye to the two ends of a weighing dish.
    d.line(ps([(-5,1),(0,-4),(4,0)]),fill=ink)
    d.polygon(ps([(-7,1),(6,1),(4,4),(-3,4),(-6,3)]),fill=ink)
    d.point((x-8,y-3),fill=ink);d.point((x+8,y+5),fill=ink)

# The sorting chamber is carved through a slimy basalt lens. From one breach in the roof, the pink
# daylight catches a pool in the flooded gallery; the wet sill, cast-iron hoist and door piers share this light.
def blendr(stops,n):
 return [mix(stops[min(int(i*(len(stops)-1)/(n-1)),len(stops)-2)],stops[min(int(i*(len(stops)-1)/(n-1)),len(stops)-2)+1],i*(len(stops)-1)/(n-1)-min(int(i*(len(stops)-1)/(n-1)),len(stops)-2)) for i in range(n)]
Haze=blendr([C(.33,.036,260),C(.54,.044,255),C(.69,.049,315),C(.85,.05,24),C(.92,.045,62)],15)
Slag=blendr([C(.20,.035,252),C(.32,.045,248),C(.47,.046,216),C(.57,.039,269),C(.67,.045,322),C(.76,.042,22)],17)
Brine=blendr([C(.24,.037,252),C(.37,.043,216),C(.51,.06,186),C(.63,.044,185),C(.71,.045,331)],15)
Cast=blendr([C(.22,.03,263),C(.34,.043,253),C(.48,.041,238),C(.65,.034,240),C(.74,.045,316)],13)
Defects=blendr([C(.28,.035,284),C(.42,.072,330),C(.55,.080,348),C(.66,.060,14),C(.73,.052,40)],12)
def sfnoise(size,gr,seed):
 w,h=size;u,v=gr;a=np.random.default_rng(seed).integers(0,256,(max(2,v),max(2,u)),dtype=np.uint8)
 return np.asarray(Image.fromarray(a).resize(size,Image.Resampling.BICUBIC),dtype=float)/255-.5
def polymask(sz,ps):
 im=Image.new('L',sz);poly(ImageDraw.Draw(im),ps,255);return np.asarray(im)>0
def paint(im,mask,cols,field):
 if np.isscalar(field):fi=np.full(mask.shape,field)
 else:fi=field
 a=np.zeros(mask.shape+(4,),np.uint8);a[mask,:3]=np.asarray(cols)[np.clip(np.rint(fi[mask]).astype(int),0,len(cols)-1)];a[mask,3]=255;im.alpha_composite(Image.fromarray(a))
def shadowshape(im,mask,colors,seed,base,kind='rock'):
 # A side section through the shaft. Peatstone is laminated in shallow beds; its cleft faces
 # carry a long vertical wet run. The two distances have independent contour and light models.
 h,w=mask.shape;Y,X=np.mgrid[:h,:w];size=(w,h)
 t=sfnoise(size,(8,5),seed);u=sfnoise(size,(17,13),seed+1);mineral=sfnoise(size,(51,7),seed+5)
 side=X<w*.49;wallx=np.where(side,np.max(np.where(mask&side,X,-w),axis=1)[:,None],np.min(np.where(mask&~side,X,w*2),axis=1)[:,None])
 depth=np.abs(wallx-X);edge=np.zeros_like(depth,float)
 for n,weight in [(1,.55),(3,.55),(7,.37)]:edge[n:,n:]+=weight*~mask[:-n,:-n]
 if seed in (83,351):
  # Eroded bays open towards the light under the left breach. No all-over cloud or contour noise.
  close=seed==83
  if close:
   faces=np.clip(1-depth/56,0,1)
   z=4.8+.5*t+.5*u+faces*(2.9+1.0*np.cos((Y+17)/34))+np.where(side,-.60,.13)+edge
   # Brackets cast short ledge-shaped shadows onto the nearer wall.
   for x,y,span,tail in [(48,92,31,36),(42,201,33,44),(419,78,65,30),(441,302,46,79),(45,390,41,34)]:
    dY=Y-y-1.3*np.sin(X*.11)
    z-=np.clip((1-(X-x)**2/(span*span))*1.90,0,1.90)*np.where(dY>0,np.exp(-np.maximum(dY,0)/tail),0)
   # Only broad, exposed seams wick moisture. Sides turn to blue sulphate under the wet drip.
   exposes=np.abs(Y-135)<58;exposes|=(Y>330)&(Y<478);exposes&=(depth<42)
   z+=.7*mineral+.6*mineral*exposes
   z+=1.0*np.exp(-((Y-454)/28)**2)*np.exp(-depth/26)
   z-=np.clip((Y-463)/34,0,1)*1.5
  else:
   # Far wall is cooler and less contrasty than main; broad channels follow a shallow dipping bed.
   colors=blendr([C(.31,.032,250),C(.43,.035,248),C(.51,.039,251),C(.61,.041,291),C(.69,.044,317)],17)
   slope=(Y+.17*X+4*np.sin(X*.038)+2.4*t+1.7*u)
   z=7.2+.7*t+.4*mineral+2.6*np.exp(-depth/42)+1.4*np.exp(-((Y-142)/85)**2)+edge*.50
   for sy,th,sign in [(131,9,-1),(188,16,-1),(202,27,1),(231,10,-1),(316,18,-1),(359,14,1)]:
    ridge=(slope-sy-4.4*np.sin(X*.051+sy))/(th+3*np.sin(X*.031))
    z+=sign*.75*np.clip(1-abs(ridge),0,1)
   z+=np.exp(-((Y-319)/14)**2)*.56
 else:
  z=base+.68*t+.44*u+.28*mineral+edge*.6
  if seed in (898,899):
   # A deeper band along the roof's broken soffit, one step of light on the upper seam.
   yy=np.max(np.where(mask,Y,-540),axis=0)[None,:];dist=yy-Y
   z+=np.where(dist<5,-2.05,np.where(dist<13,-1.08,.03));z+=np.where((dist>17)&(dist<22),.45,0)
 paint(im,mask,colors,z)

def profile(points,ns=7):
 ps=[]
 # Smooth interpolation of hand-laid major masses, in profile only, no convergent walls.
 for j,(a,b) in enumerate(zip(points,points[1:])):
  p=np.array(points[max(0,j-1)]);q=np.array(a);r=np.array(b);s=np.array(points[min(len(points)-1,j+2)])
  for t in np.linspace(0,1,ns,endpoint=False):
   xy=.5*((2*q)+(-p+r)*t+(2*p-5*q+4*r-s)*t*t+(-p+3*q-3*r+s)*t*t*t);ps.append(tuple(xy))
 ps.append(points[-1]);return ps
def inlet_details(im):
 cut_under=np.asarray(im).copy()
 d=ImageDraw.Draw(im);w,h=im.size;Y,X=np.mgrid[:h,:w]
 # Behind the fracture two snapped collector pins and a tooth of the grate survive. The upper ribs
 # antedate the roof collapse: one end is still pocketed; the free broken end shows a lit cross section.
 pal=blendr([Slag[7],Slag[10],Haze[8],Haze[10]],9)
 for p in [
   [(73,0),(92,5),(119,10),(133,9),(139,11),(138,14),(123,14),(105,13),(89,10),(73,11)],
   [(207,0),(239,0),(239,36),(220,34),(201,29),(189,26),(174,25),(169,23),(168,20),(183,20),(203,21),(214,18)]]:
  poly(d,p,pal[3]);line(d,p[1:6],pal[5],2)
 for x,y,l in [(112,9,17),(119,11,11),(174,22,10),(184,23,19),(196,25,8)]:
  p=profile([(x,y),(x+2,y+6),(x+1,y+l-3),(x-1,y+l)]);line(d,p,pal[3],2);line(d,p[7:13],pal[6])
 soilnoise=sfnoise(im.size,(28,6),543)
 for x,y,h1,r in [(124,99,19,12),(132,101,27,15),(210,85,15,10),(214,84,20,9)]:
  y=round(87+19*sin(x*.014)+10*sin(x*.039)+4*soilnoise[93,x])+2
  base=(x,y+5);line(d,[(x,y+5),(x+1,y-h1*.43),(x-1,y-h1)],Haze[8],3)
  p=profile([(x-r-1,y-h1+1),(x-r*.5,y-h1-4),(x-1,y-h1-6),(x+r*.6,y-h1-4),(x+r,y-h1),(x+r*.6,y-h1+2),(x-r*.8,y-h1+2)])
  poly(d,p,Haze[9])
 # Recover the original skyline so the distant stems disappear into damp rock.
 gate=Y>87+19*np.sin(X*.014)+10*np.sin(X*.039)+4*soilnoise
 a=np.array(im);a[gate]=cut_under[gate];im.paste(Image.fromarray(a))
def tailrace(im,P):
 # A single open rock passage to the flooded washing yard. Both its horizontal bank and the sill at its foot
 # are in this image. No second oval, loose pipes, mystery doors, or stair silhouettes in the shaft behind Chen.
 w,h=im.size;Y,X=np.mgrid[:h,:w];d=ImageDraw.Draw(im)
 s=sfnoise(im.size,(10,8),625);u=sfnoise(im.size,(31,19),717)
 def shape(p):return polymask(im.size,profile(p))
 def rock(ps,base,pal=P):
  paint(im,shape(ps),pal,base);return ImageDraw.Draw(im)
 def path(ps,c,th=1):line(d,profile(ps),c,th)
 # The two banks are cut into the same basalt seam, roughest on the upstream side of the fall.
 B=blendr([C(.322,.035,261),C(.432,.041,251),C(.515,.042,258),C(.592,.04,285),C(.657,.048,325)],17)
 L=blendr([C(.442,.051,236),C(.52,.051,216),C(.601,.05,185),C(.68,.035,170),C(.745,.037,42)],14)
 Fg=blendr([C(.443,.055,271),C(.56,.047,314),C(.642,.058,351),C(.721,.051,35)],13)
 # The block on the right is doing work. A steep wet fracture under the crown comes down to the right abutment.
 d=rock([(57,218),(70,184),(84,170),(107,162),(137,133),(161,133),(176,120),(207,123),(225,135),(244,164),(250,197),(270,213),(283,252),(312,287),(374,308),(425,353),(50,355)],10+1.1*s+.55*u-2.4*np.clip((Y-155)/150,0,1)+.8*np.sin(.027*X+.012*Y),B)
 d=rock([(205,145),(221,157),(229,179),(226,193),(233,213),(228,239),(241,256),(260,264),(277,285),(271,303),(245,305),(207,291),(182,238),(173,171)],7.4+.8*s+.45*u,B)
 d=rock([(18,243),(63,184),(98,174),(115,157),(129,152),(145,145),(165,148),(182,143),(204,149),(222,174),(220,188),(217,211),(208,241),(199,263),(151,274),(68,288)],5.9+.64*s+.55*u+.68*np.sin(X*.079+.024*Y),B)
 # One glimpse of the yard. The shore continues behind both jambs. Pale, low-chroma coral overhead, green below.
 mouth=[(54,249),(93,221),(109,197),(128,187),(137,177),(149,169),(162,171),(177,164),(192,166),(204,175),(205,199),(203,219),(202,236),(192,248),(170,253),(138,252)]
 mm=shape(mouth)
 yard=blank(im.size);dd=ImageDraw.Draw(yard)
 paint(yard,mm,Fg,10.1+1.54*np.exp(-((X-163)/31)**2)-.04*(Y-166)+.7*s)
 # Distant caps against the pale break. A split stem and a lower, flatter neighbouring cap.
 def lowcap(x,y,r,ht,p,co):
  pts=profile([(x,y+ht),(x-1,y+ht*.72),(x+p-1,y+ht*.37),(x+p-1,y+1)])
  line(dd,pts,Fg[co-1],max(2,round(r*.24)))
  c=x+p
  brim=profile([(c-r-1,y+3),(c-r*.58,y-r*.15),(c+1,y-r*.48),(c+r*.55,y-r*.40),(c+r,y),(c+r*.54,y+1),(c+1,y+2),(c-r*.53,y+3)])
  poly(dd,brim,Fg[co]);line(dd,brim[6:19],Fg[co+1],1);line(dd,brim[32:44],Fg[co-1],2)
 for x,y,r,ht,p,c in [(115,213,14,17,5,5),(144,209,9,18,4,5),(164,211,7,18,-4,6),(175,181,16,43,2,5),(201,203,17,26,7,6)]:lowcap(x,y,r,ht,p,c)
 farbank=profile([(67,215),(105,211),(122,216),(136,219),(153,218),(161,221),(176,220),(185,214),(202,211),(218,200),(235,224)])
 poly(dd,farbank+[(211,249),(64,251)],L[5])
 paint(yard,mm&(Y>=224),L,8.4-.063*(Y-224)+.9*np.exp(-((X-145)/24)**2)+.38*np.cos(.39*Y+X*.02))
 for x,y,le,co in [(123,225,14,5),(140,228,17,10),(157,226,16,7),(166,233,14,9),(181,231,27,5),(126,236,19,9),(142,243,14,10),(153,238,11,9)]:
  line(dd,[(x,y),(x+le*.7,y),(x+le,y-1)],L[co])
 a=np.array(yard);a[~mm]=0;im.alpha_composite(Image.fromarray(a));d=ImageDraw.Draw(im)
 # Change in lip thickness at the two damp returns. The back face is in shadow, with a single band of bounced light.
 path([(104,200),(127,185),(137,175),(149,167),(161,168),(177,162),(192,164),(202,171)],B[5],5)
 path([(117,177),(129,171),(137,161),(148,159),(162,161),(177,154),(189,154)],B[8],3)
 path([(127,172),(139,161),(145,161)],B[10],1)
 for x,y,ln in [(126,185,12),(129,184,6),(151,167,9),(154,167,13),(187,163,7)]:
  path([(x,y-2),(x+1,y+ln*.49),(x-1,y+ln)],B[5],2)
 # Sill, tray and pool. The lip on the right is structural and collects the refuse.
 d=rock([(32,271),(71,250),(101,244),(124,241),(133,245),(146,246),(158,245),(180,239),(197,225),(213,226),(225,252),(258,274),(281,290),(350,313),(347,342),(63,342)],5.4+1.3*s+.87*u+.55*np.sin(.099*X+.018*Y),B)
 d=rock([(166,249),(179,237),(192,233),(200,211),(211,192),(218,191),(221,215),(216,237),(235,253),(260,279),(267,303),(235,315),(182,301),(162,284)],7.8+1.6*s+.65*u-.018*(Y-245),B)
 # Bent rack. Both ends of the crosshead are sunk into the companion shoulders; iron teeth meet the serving lip.
 iron=blendr([B[2],B[6],mix(B[8],L[6],.27),P[9]],10)
 path([(97,192),(136,192),(174,193),(192,191),(215,190)],iron[1],7)
 path([(99,190),(141,190),(171,191),(212,188)],iron[4],3)
 path([(113,189),(136,189),(148,190)],iron[6])
 for x,y,dx,ey,w0 in [(117,192,-2,245,5),(128,192,-4,246,4),(139,192,0,202,4),(149,193,2,199,4),(163,193,3,242,4),(173,192,5,244,4),(185,191,5,243,5),(197,190,5,230,5)]:
  path([(x,y+1),(x+dx*.26,y+(ey-y)*.54),(x+dx,ey)],iron[1],w0)
  path([(x-1,y+3),(x+dx*.39-1,y+(ey-y)*.7),(x+dx-1,ey-2)],iron[4],1)
  poly(d,[(x-3,y),(x+2,y-1),(x+3,y+3),(x+1,y+5),(x-2,y+4)],iron[3])
 path([(157,238),(170,236),(185,234),(204,229)],iron[2],4)
 path([(158,237),(175,234),(188,233)],iron[5])
 # The left crosshead lies in a pocket. Most of the strap is occluded by undisturbed stone.
 d=rock([(25,131),(54,153),(68,161),(88,166),(94,172),(104,179),(118,181),(124,185),(118,191),(108,197),(105,205),(86,214),(53,201),(25,181)],8.1+s+u,B)
 path([(58,161),(73,168),(85,170),(98,179),(109,181),(115,184)],B[10],2)
 path([(60,168),(79,174),(86,179),(105,187)],B[7],3)
 path([(96,185),(101,186),(105,189),(111,190)],B[5],2)
 path([(89,199),(106,195),(112,191),(118,191)],B[5],3)
 line(d,[(109,189),(120,188),(123,196),(115,201),(114,197)],iron[2],3)
 path([(114,188),(121,188),(123,193)],iron[6],1)
 # Overlap the right strap and collar in unequal lengths; the exposed pin appears only here.
 d=rock([(204,158),(214,162),(229,178),(226,201),(232,216),(225,226),(213,232),(206,221),(209,206),(220,195),(218,182),(211,177)],8.5+.7*s+u,B)
 poly(d,[(197,188),(205,181),(217,182),(220,185),(219,199),(209,203),(201,198)],iron[2])
 line(d,[(199,190),(205,183),(216,183)],iron[6],2)
 path([(216,187),(215,196),(211,201),(204,203)],iron[4],2)
 oval(d,207,191,4,4,iron[1]);oval(d,206,190,3,2,iron[5]);line(d,[(204,190),(207,189)],iron[7])
 # Bent half of a bar, sheared at the bottom left, carried sideways into the rack.
 poly(d,[(157,232),(158,228),(162,228),(172,231),(183,233),(191,231),(200,227),(202,231),(193,235),(179,237),(170,235),(158,230),(156,227)],iron[1])
 path([(158,229),(172,231),(183,233),(193,231)],iron[5],2)
 line(d,[(137,202),(139,201),(141,202)],iron[5],1)
 line(d,[(148,198),(150,199),(152,197)],iron[5],1)
 # A sheet of drowned scrap folds over the sill, wet rust at its creased edge. One small colony occupies the crease.
 for px,py,wh,ht,ic in [(199,240,23,10,6),(189,243,14,13,3),(173,246,14,6,5)]:
  q=profile([(px-wh,py),(px-.7*wh,py-ht*.3),(px-2,py-ht*.51),(px+wh*.46,py-ht),(px+wh,py-1),(px+wh*.4,py+6),(px-4,py+4)])
  poly(d,q,B[ic]);line(d,q[6:17],B[ic+3],2)
 q=profile([(189,232),(193,225),(202,221),(209,223),(213,232),(205,233),(193,237),(181,238),(179,235)])
 poly(d,q,Fg[2]);line(d,q[4:17],Fg[4],2)
 path([(211,228),(206,231),(201,230),(199,225),(204,223)],B[3],2)
 path([(201,230),(203,228),(206,228)],Fg[5],1)
 path([(178,237),(183,240),(193,238),(203,236)],L[2],3)
 for cx,cy,r,dr in [(199,226,8,-3),(208,225,6,3),(185,236,5,2)]:
  path([(cx,cy),(cx-2,cy-r*.42),(cx+dr,cy-r)],L[1],3)
  x=cx+dr;y=cy-r
  t=profile([(x-r,y+1),(x-r*.46,y-r*.42),(x,y-r*.53),(x+r*.62,y-r*.4),(x+r,y),(x+r*.5,y+1),(x,y+2)])
  poly(d,t,Fg[5]);line(d,t[4:16],Fg[7],1)
 # The block behind the trapped sheet shears towards the bank. Only broken ledges, no stair treads.
 d=rock([(225,217),(241,221),(245,234),(260,240),(263,250),(287,272),(307,279),(326,303),(331,317),(263,309),(246,299),(231,282),(218,277),(205,260),(214,252),(214,242)],6+.89*s+.78*u,B)
 path([(216,252),(229,251),(241,241),(249,240)],B[8],3)
 path([(227,249),(234,245),(237,244)],B[9])
 path([(182,250),(181,258),(179,267),(184,277)],B[5],3)
 path([(188,247),(187,258),(190,265)],B[6],2)
 # Soft, shallow currents in the deeper foreground pool.
 pool=Y>=309+1.1*np.sin(.056*X)
 R=blendr([Brine[4],mix(B[6],Brine[7],.63),mix(Brine[9],B[9],.35),mix(Brine[12],Fg[10],.39)],15)
 paint(im,pool,R,4.5+2.2*np.exp(-((X-154)/41)**2)+.82*s+.56*np.cos(.42*Y+X*.023)+.51*u)
 d=ImageDraw.Draw(im)
 # Two wet steps of the same stone lip send different amounts of water into the pool.
 # Keep the shadow between them; the right branch wipes out under the overhang.
 d=rock([(139,250),(146,251),(158,249),(173,244),(177,256),(172,269),(173,287),(185,308),(158,312),(139,307)],4.6+s+.65*u,B)
 path([(162,251),(161,263),(164,272),(170,279)],B[6],2)
 chute=[(119,242),(131,243),(143,244),(152,241),(162,242),(163,246),(155,249),(150,254),(148,265),(149,277),(145,290),(149,303),(151,308),(129,308),(131,292),(129,279),(131,267),(128,254)]
 spill=shape(chute)
 fall=5.25+.60*s+.42*u+.96*np.exp(-((X-135-.3*np.sin(Y*.14))/2.9)**2)+.62*np.cos(.28*X+.03*Y)+np.clip((260-Y)/11,0,1)
 paint(im,spill,L,fall)
 splinter=shape([(149,245),(159,242),(165,244),(161,249),(157,251),(154,260),(155,272),(152,286),(151,273),(152,263),(151,253),(147,250)])
 paint(im,splinter,L,5.3+.5*u+np.cos(.17*Y+.72*X))
 d=ImageDraw.Draw(im)
 for p,c,w0 in [([(124,243),(136,244),(149,244),(155,242)],10,2), ([(130,246),(135,251),(136,261),(135,267)],9,2), ([(155,245),(150,247),(147,254)],8,2), ([(141,253),(140,265),(142,273)],7,1), ([(133,277),(133,288),(132,294)],8,1), ([(141,282),(139,291),(140,296)],7,2), ([(126,245),(129,252),(129,259)],7,1), ([(157,257),(156,264),(156,271)],6,1), ([(150,288),(150,295),(147,301)],4,1)]:path(p,L[c],w0)
 path([(165,247),(170,245),(175,246),(184,243),(191,243)],B[4],3)
 path([(171,243),(176,243),(181,242)],B[8],1)
 # Broken water shadows lie directly under the fall. A short wave hits the far bank, never crosses Chen.
 for x,y,ww,co in [(130,308,12,7),(138,306,7,8),(145,308,10,8),(153,309,9,7),(128,310,12,8)]:
  q=profile([(x-ww,y),(x-ww*.62,y-2),(x-3,y-1),(x,y-3),(x+ww*.48,y-2),(x+ww,y),(x+ww*.54,y+1),(x-ww*.51,y+1)]);poly(d,q,L[co])
 for x,y,le,co in [(113,310,22,9),(124,311,21,12),(143,310,18,10),(140,314,34,9),(128,317,20,8),(151,316,25,7),(141,319,14,10),(124,322,16,8),(134,325,19,9),(118,329,9,6),(141,331,12,8),(131,335,14,7),(145,343,10,7)]:
  line(d,[(x,y),(x+le*.55,y),(x+le,y-1)],R[co])

 # The broken end lies at the waterline. Water creeps around the submerged end and back into the sill.
 poly(d,[(157,229),(160,227),(169,230),(180,233),(190,232),(183,238),(171,238),(166,234),(157,232)],iron[2])
 line(d,[(158,229),(163,229),(171,232),(182,234)],iron[5],1)
 line(d,[(154,232),(163,232),(165,233),(171,234)],L[6],2)
 line(d,[(154,232),(160,232),(165,233)],L[9],1)
 line(d,[(162,236),(168,235),(176,236)],L[4],2)
 # Waterlogged leaves and sheared straps are held down by the root pad. A cast shadow sits between root and sill.
 path([(171,243),(181,242),(191,239),(201,237),(208,234)],B[3],4)
 path([(178,240),(182,238),(188,239),(194,235),(200,236),(205,233)],L[2],3)
 path([(185,236),(189,235),(193,231),(197,230)],L[5],1)
 path([(195,225),(194,229),(190,232),(181,234)],L[2],2)
 path([(204,225),(201,230),(204,232),(201,236),(197,237)],L[3],2)
 path([(208,222),(209,226),(212,229),(211,233)],B[4],2)
 line(d,[(183,241),(185,242),(193,242),(197,240)],B[7],1)
 # Voids cut into the lower comb. A broken foot rail is still set into the eroded shelf.
 poly(d,[(99,232),(112,235),(121,237),(127,237),(129,241),(128,245),(119,246),(116,250),(106,247)],B[4])
 line(d,[(106,234),(116,236),(127,238),(128,240)],iron[6],2)
 path([(115,241),(119,243),(124,244),(131,244)],L[5],1)
 line(d,[(122,245),(132,245)],L[8])
 # Split wash in the shadow of the shelf. The smaller stream strikes a rock at the bottom of the seam.
 q=profile([(153,272),(163,268),(168,269),(167,275),(174,279),(175,282),(166,283),(164,289),(154,293),(150,289)])
 poly(d,q,B[5]);line(d,q[5:12],B[7],2)
 path([(151,281),(154,279),(159,279),(165,277)],B[3],3)
 path([(154,267),(154,272),(153,278)],L[6],2)
 path([(151,279),(155,278),(161,279)],L[7],1)
 path([(151,283),(154,284),(156,285),(154,290)],L[3],1)
 # The left bank undercuts the larger tongue; the wall becomes visible between sheets.
 q=profile([(111,248),(124,245),(127,249),(129,260),(128,266),(132,271),(128,278),(125,283),(127,289),(118,295),(110,287)])
 poly(d,q,B[4]);line(d,q[8:21],L[3],2)
 path([(118,249),(122,248),(124,249)],B[9],1)
 q=profile([(130,249),(135,252),(137,260),(138,271),(136,274),(134,271),(133,260)])
 poly(d,q,L[8])
 path([(131,249),(134,253),(135,259)],L[10],1)
 path([(140,255),(143,260),(143,268),(142,275)],L[5],3)
 path([(144,261),(144,270),(142,276)],L[8],1)
 path([(133,278),(133,289),(131,301)],L[7],2)
 path([(140,292),(140,298),(138,304)],L[8],2)
 path([(142,287),(145,277),(144,282)],L[6],1)
 # A low fan of large fragments, with the broadest one concealed under the shadow of the hoist.
 for pts,co in [
  ([(171,309),(172,306),(178,302),(186,301),(193,305),(201,309),(196,311),(180,311)],4),
  ([(206,309),(226,304),(241,302),(249,296),(270,296),(275,292),(287,298),(303,299),(314,294),(334,294),(359,306),(345,315),(286,315),(264,311),(242,314)],5),
  ([(263,311),(278,305),(284,305),(294,301),(308,304),(319,302),(334,306),(348,315),(324,318),(300,314),(271,315)],4)]:
  q=profile(pts);poly(d,q,B[co]);line(d,q[5:17],B[co+2],2)
 for x,y,w0,co in [(165,310,20,5),(172,311,15,7),(218,310,22,5),(234,313,12,6),(245,314,22,4),(268,314,18,6),(281,315,36,4),(301,317,15,6),(289,320,28,4),(256,317,13,5),(271,323,19,5)]:
  line(d,[(x,y),(x+w0*.37,y),(x+w0*.55,y-.8),(x+w0,y-.8)],R[co],1)

def rib_shoring(d):
 for x,sign,segments in [(0,1,[(0,112,20),(135,290,13),(310,476,25),(492,540,9)]),(479,-1,[(0,109,22),(121,230,14),(260,373,24),(395,540,12)])]:
  for k,(y0,y1,w) in enumerate(segments):
   rng=random.Random(300+x+k);u=x+sign*w
   p=[(x,y0),(x+sign*(w-4),y0-3),(u,y0+6),(u+sign*1.5,y0+36),(u-sign*3,y1-7),(u-sign*8,y1),(x,y1+2)]
   poly(d,p,Cast[2]);poly(d,[(x+sign*2,y0+4),(x+sign*w*.56,y0+2),(u-sign*4,y0+11),(u-sign*6,y1-12),(x+sign*w*.22,y1-5)],Cast[4])
   line(d,p[2:4],Cast[7],2);line(d,p[4:6],Cast[1],2)
   for v in (y0+12,y1-13):
    riv(d,x+sign*(w*.57),v,2)
    for j in range(2):
     xx=x+sign*(w*.57-.3+j*2);p=profile([(xx,v+3),(xx-1,v+7),(xx+1,v+15-j*5),(xx,v+23-j*7)]);line(d,p,Defects[3+j],1)
   line(d,[(x+sign*3,y1-7),(u-sign*7,y1-10),(u-sign*4,y1-15)],Cast[5],2)
def wheel_finish(d,x,y,r):
 # Dilated spokes neck into a casting and stop under the bolted centre. The daylight catches the upper left third.
 for angle in (-1.88,-.85,.39,1.44,2.41):
  def pr(rad,theta):return (x+rad*math.cos(theta),y+rad*math.sin(theta))
  p=[pr(r*.28,angle-.19),pr(r*.68,angle-.32),pr(r*.70,angle-.07),pr(r*.59,angle+.02),pr(r*.28,angle+.28)]
  poly(d,p,Cast[2]);line(d,p[:3],Cast[5],2)
 p=[(x+r*.89*math.cos(t),y+r*.89*math.sin(t)) for t in np.linspace(-2.8,-1.35,42)]
 line(d,p,Cast[7],2);line(d,p[11:27],Cast[9],1)
 beam(d,(x-r*.94,y+1),(x+r*.86,y+1),6);oval(d,x,y,7,7,Cast[2]);oval(d,x-1,y-1,5,5,Cast[6]);poly(d,[(x-4,y-3),(x-2,y-5),(x+2,y-5),(x+4,y-2),(x+1,y),(x-3,y)],Cast[8]);line(d,[(x,y),(x+2,y-2)],Cast[2])
def finish_shell(m):
 d=ImageDraw.Draw(m)
 # These desiccation seams follow the bare rock beside the collars. The oxidised runout is below
 # each bolt rather than distributed uniformly across the wall.
 for x,y,le,sn in [(53,112,53,1),(43,221,67,-1),(56,303,39,1),(429,82,78,-1),(398,173,42,-1),(404,304,74,1),(421,371,74,-1),(76,411,42,-1)]:
  pts=profile([(x,y),(x+sn*5,y+le*.11),(x+sn*4,y+le*.23),(x+sn*9,y+le*.36),(x+sn*8,y+le*.47),(x+sn*4,y+le*.56),(x+sn*6,y+le*.68),(x+sn*2,y+le*.81),(x+sn*4,y+le)])
  line(d,pts,Slag[4],2);line(d,[(a-1,b) for a,b in pts[12:28]],Slag[10],1)
  i=32;u,v=pts[i];ps=profile([(u,v),(u-sn*8,v+3),(u-sn*13,v+10),(u-sn*21,v+12)]);line(d,ps,Slag[5],1)
 for x,y,w in [(392,88,19),(423,166,25),(418,324,35),(399,414,11),(58,200,13),(50,449,19)]:
  rng=random.Random(x+y)
  for j in range(5):
   u=x+rng.randrange(-6,9);a=y+rng.randrange(2,6);le=rng.uniform(.4,1.5)*w
   p=profile([(u,a),(u+1,a+4),(u-1,a+le*.4),(u+.5,a+le*.7),(u-2,a+le)]);line(d,p,Brine[6+j%3],1 if j else 2)
def finish_hoist(m):
 d=ImageDraw.Draw(m)
 for x,y,r in [(307,38,37),(306,399,28)]:wheel_finish(d,x,y,r)
 # Grease shadows and two cast pads at the top pin spread the weight into the masonry underneath.
 for x,y,sz in [(448,19,1),(416,38,.7)]:
  p=[(x-6*sz,y-4),(x+7*sz,y-6),(x+11*sz,y+4),(x+6*sz,y+10),(x-7*sz,y+7)];poly(d,p,Cast[4]);line(d,p[:3],Cast[8],2);riv(d,x,y+1,2)
def water_margin(im):
 d=ImageDraw.Draw(im)
 # Near lip in front of the reflected strip; broken edges hide the side of the pool rather than cropping at a fixed x.
 for x0,y0,span,seed in [(-7,510,70,37),(384,532,110,73),(138,534,64,189)]:
  rng=random.Random(seed)
  for j in range(5):
   x=x0+rng.uniform(.02,.97)*span;y=y0+rng.uniform(-1.5,3.5);ww=rng.randrange(8,28);hh=rng.randrange(3,7)
   pts=profile([(x-ww*.45,y),(x-ww*.23,y-hh*.55),(x+ww*.05,y-hh),(x+ww*.40,y-hh*.75),(x+ww*.55,y),(x+ww*.25,y+2),(x-ww*.42,y+1)])
   poly(d,pts,Brine[2]);line(d,pts[4:17],Brine[5],1)
 for x,y,w in [(37,500,42),(74,501,25),(115,498,19),(286,498,26),(360,499,31),(437,497,17)]:
  line(d,[(x,y),(x+w*.38,y-1),(x+w*.60,y),(x+w,y-1)],Brine[6],1)

def broken_lining(im):
 w,h=im.size;Y,X=np.mgrid[:h,:w];rng=random.Random(795);d=ImageDraw.Draw(im)
 # The washing channel cut below the breach is seen through one short span of ironwork.
 crest=87+19*np.sin(X*.014)+10*np.sin(X*.039)+4*sfnoise((w,h),(28,6),543)
 km=Y>crest
 mistpal=blendr([C(.36,.029,257),C(.47,.038,246),C(.58,.044,272),C(.67,.044,318),C(.76,.044,14)],14)
 # Diffuse damp ashlar in the distance, its half-tones tall and quiet below the skylight.
 z=6.9+1.4*np.exp(-((X-171)/123)**2)-.0022*(Y-155)+.90*sfnoise((w,h),(9,6),245)+.45*sfnoise((w,h),(28,6),239)+.25*np.sin(Y*.073+X*.012)
 paint(im,km,mistpal,z)
 tailrace(im,mistpal)
def load_surface(im):
 d=ImageDraw.Draw(im)
 # Three bowls have different wear patterns. Each lip shows rolled sheet, a curved bowl, time-darkened rivets and leach spots.
 for x,y,sc,ang,sd in [(295,116,.88,-.08,11),(308,247,.79,.1,19),(294,361,1.,-.14,23)]:
  def q(ps):return [(x+sc*(a*cos(ang)-b*sin(ang)),y+sc*(a*sin(ang)+b*cos(ang))) for a,b in ps]
  rng=random.Random(sd+930)
  p=profile([(-61,-17),(-43,-12),(-22,-9),(1,-9),(27,-12),(46,-14),(60,-16)])
  line(d,q(p),Cast[6],3);line(d,q(p[2:17]),Cast[10],2)
  for j in range(2+sd%2):
   a=-24+rng.randrange(0,43);b=-7-max(0,a)*.12;ww=rng.randrange(3,9);ln=rng.randrange(5,14)
   stain=profile([(a,b),(a+ww,b-1),(a+ww-2,b+2),(a+3,b+3),(a+1,b+ln),(a-1,b+ln+1),(a-2,b+ln*.5),(a-1,b+2)])
   poly(d,q(stain),Defects[3+j%2])
  p=profile([(-45,-5),(-31,14),(-16,28),(-7,31),(11,26),(41,19),(50,15)])
  line(d,q(p[9:]),Cast[5],2);line(d,q(p[14:22]),Cast[8])
  for j in range(4):
   a=-34+j*15;b=12+j%2*5;line(d,q([(a,b),(a+4,b-.4),(a+6,b-1.4)]),Cast[7],1)
 # Inset threshold: sandstone lips overlap its metal case. A curved drain skirt and a hand-polished front edge.
 p=profile([(371,279),(375,267),(375,244),(379,222),(383,212),(400,204),(413,207),(424,204),(446,208),(456,216),(461,230)])
 line(d,p,Slag[5],10);line(d,[(x-2,y-2) for x,y in p[11:50]],Slag[9],3)
 for (x,y) in [(379,251),(385,219),(451,213)]:
  p=profile([(x,y),(x+4,y-3),(x+11,y-2),(x+15,y-4)]);line(d,p,Slag[10],2)
def liquid(im):
 # Mirror actual artwork at the near sill, compressed vertically. The surface is opaque, broken by capillary ripples.
 a=np.asarray(im).copy();old=a.copy();y0=497;Y,X=np.mgrid[:H,:W];rng=random.Random(756)
 edge=498+1.0*np.sin(X*.047)+.65*np.sin(X*.112)
 mask=(Y>edge+np.maximum(0,(35-X)*.07)+np.maximum(0,(X-441)*.11))
 # Include cap colour by compressing 96 pixels of mushroom into a shallow 24-pixel reflection.
 ysrc=np.clip(np.round(y0-(Y-edge)*4.5),0,H-1).astype(int);xsrc=np.clip(np.round(X+2.1*np.sin(Y*1.17)+1.1*np.sin(X*.087+Y*.37)),0,W-1).astype(int)
 src=old[ysrc,xsrc];light=np.clip(.8-(Y-y0)*.011,.14,.69);ref=src[:,:,3]>0
 base=np.asarray(Brine[2]);bgm=np.array(Brine[4]);z=np.clip((Y-y0)/48,0,1)
 water=(base[None,None,:]*(.61+z[:,:,None]*.20)+bgm[None,None,:]*(.39-z[:,:,None]*.20))
 # Dark reflection does not replace the plane's own water colour.
 light*=np.where((X>245)&(X<345),.48,1.0);rr=np.rint(water*(1-light[:,:,None])+src[:,:,:3]*light[:,:,None]).astype('uint8')
 # Keep water in three families, each in six hard steps: reflected petal, iron or green stem.
 fb=blendr([Brine[2],Brine[3],Brine[4]],6);fg=blendr([Brine[1],Brine[3],Brine[7]],7)
 fv=blendr([Brine[2],mix(Brine[3],M[4],.44),mix(Brine[4],M[8],.53)],8)
 fs=blendr([Brine[2],mix(Brine[4],Cast[4],.49),mix(Brine[6],Cast[7],.47)],7)
 pts=np.array(fb+fg+fv+fs,dtype=float)
 def qcol(v):
  unique,inv=np.unique(v.reshape(-1,3),axis=0,return_inverse=True);keys=np.argmin(np.sum((unique[:,None,:]-pts[None,:,:])**2,2),axis=1)
  return pts[keys[inv.ravel()]].astype('uint8').reshape(v.shape)
 a[mask,:3]=qcol(np.rint(water[mask]).astype('uint8'));a[mask&ref,:3]=qcol(rr[mask&ref])
 im.paste(Image.fromarray(a));d=ImageDraw.Draw(im)
 for j in range(64):
  x=rng.uniform(1,471);y=rng.uniform(500,539);w=rng.uniform(3,24);c=Brine[4 if j%3 else 5]
  if 17<x<90 and y<522:c=mix(c,M[5+j%4],.35)
  line(d,[(x,y),(x+w*.46,y),(x+w*.7,y-.8),(x+w,y-.8)],c,1)

def bg_new():
 w,h=480,384;Y,X=np.mgrid[:h,:w];s=sfnoise((w,h),(11,9),941);t=sfnoise((w,h),(24,18),952)
 sky=6.7+5.3*np.exp(-((X-144-.16*Y)/102)**2-(Y/111)**2)+1.4*(1-Y/h)+.85*s+.58*t
 im=blank((w,h));paint(im,np.ones((h,w),bool),Haze,sky);d=ImageDraw.Draw(im)
 # A patch of the flooded outside forest, distant enough that only three tones of the caps survive.
 for x,y,r,h0 in [(40,108,44,92),(90,142,34,61),(137,115,27,67),(205,152,34,85),(236,91,18,45),(292,135,43,61),(346,122,31,81),(410,150,45,95)]:
  st=[(x-3,y+7),(x-5,y+h0*.58),(x-13,y+h0),(x+10,y+h0),(x+6,y+h0*.55),(x+3,y+6)]
  poly(d,st,Haze[7]);q=profile([(x-r,y+4),(x-r*.78,y-4),(x-r*.3,y-r*.35),(x+r*.17,y-r*.4),(x+r*.64,y-r*.16),(x+r,y+1),(x+r*.68,y+6),(x+r*.35,y+6),(x+r*.06,y+9),(x-r*.54,y+5),(x-r,y+4)])
  poly(d,q,Haze[9]);line(d,q[2:21],Haze[10],2)
 # First flooded gallery and its broken transverse trestle: a gently rolling soft horizon, no random cave triangles.
 q=profile([(-10,179),(35,168),(74,171),(103,165),(147,179),(194,169),(221,163),(267,155),(302,151),(368,161),(413,151),(488,144)])
 poly(d,q+[(489,384),(-11,384)],Haze[6])
 broken_lining(im)
 inlet_details(im)
 return mid_new(im)
def mid_new(im):
 w,h=im.size;Y,X=np.mgrid[:h,:w];d=ImageDraw.Draw(im)
 # Scoured throat and overhang in the middle distance. Roof teeth and the small well of daylight share one long shape.
 l=profile([(-8,79),(17,87),(43,83),(61,66),(79,57),(99,46),(113,24),(124,16),(139,-6)])
 r=profile([(204,-6),(221,13),(253,23),(271,30),(293,30),(323,40),(343,51),(360,74),(384,83),(399,85),(414,100),(452,108),(482,107)])
 for ps,tail,sd in [(l,[(-8,-6)],898),(r,[(482,-7)],899)]:
  m=polymask((w,h),ps+tail);shadowshape(im,m,Slag,sd,9+np.clip((145-X)*.009,-1.2,1)-Y*.010)
 d=ImageDraw.Draw(im);rng=random.Random(820)
 for x,y0,z in [(48,81,14),(70,64,22),(235,19,16),(290,30,12),(366,72,19),(419,100,17),(450,106,25)]:
  for i in range(rng.randint(3,6)):
   u=x+i*3;le=rng.uniform(.27,1.2)*z;ps=profile([(u,y0-3),(u-1,y0+le*.3),(u+1,y0+le*.62),(u+rng.uniform(-2,4),y0+le)]);line(d,ps,Slag[7+i%2],2 if i==0 else 1)
 # The broader left abutment supports an abandoned transfer conveyor; salts run down its scalloped fracture.
 a=profile([(-8,61),(14,64),(43,99),(49,130),(59,146),(60,175),(82,181),(95,193),(101,222),(116,241),(110,257),(91,269),(104,276),(107,290),(125,307),(123,338),(160,385)])
 b=profile([(481,27),(462,30),(439,77),(427,93),(404,100),(400,116),(406,137),(391,157),(379,163),(367,183),(370,207),(353,221),(348,247),(335,259),(344,282),(329,305),(333,333),(300,386)])
 rock1=polymask((w,h),a+[(-9,386)]);rock2=polymask((w,h),b+[(488,386)]);base=7.6+1.75*np.exp(-((X-117-Y*.13)/141)**2)-Y*.002
 shadowshape(im,rock1|rock2,Slag,351,base)
 return im
def main_niche():
 w,h=W,H;Y,X=np.mgrid[:h,:w];im=blank((w,h));d=ImageDraw.Draw(im)
 # Two different excavated jambs, neither of them a tiled shaft liner. The hoist force is taken by the right buttress.
 left=profile([(-4,0),(77,-4),(83,13),(97,23),(102,40),(95,63),(94,76),(85,93),(61,102),(52,121),(58,155),(45,178),(51,204),(36,229),(42,248),(35,277),(48,297),(37,319),(44,353),(70,381),(62,407),(81,431),(68,454),(87,478),(95,491),(100,540)])
 right=profile([(480,-4),(400,-4),(391,14),(369,35),(375,56),(390,72),(409,78),(409,111),(397,134),(399,169),(380,188),(366,208),(372,226),(364,245),(377,269),(371,285),(385,314),(401,324),(398,356),(382,372),(392,405),(376,434),(386,460),(359,489),(350,540)])
 base=7.0+1.8*np.exp(-((X-98)/160)**2)-Y*.003+1.2*np.exp(-((Y-468)/55)**2)
 lm=polymask((w,h),left+[(0,540)]);rm=polymask((w,h),right+[(484,540)]);shadowshape(im,lm|rm,Slag,83,base)
 # Iron-shod ground sill and damp accumulations follow the form rather than framing the aperture.
 d=ImageDraw.Draw(im)
 for x,y,span,hh,sd in [(62,104,28,30,21),(39,226,21,52,35),(81,443,26,24,66),(405,178,31,43,52),(407,319,39,44,59),(404,402,34,71,76)]:
  rng=random.Random(sd)
  for j in range(9):
   k=rng.uniform(-span*.5,span*.5);u=x+k;v=y+7*sin(k*.16);le=hh*max(.14,1-abs(k)/span*1.36)*rng.uniform(.23,1);wid=rng.uniform(2,6)
   ps=profile([(u-wid,v),(u-2,v+3),(u-1,v+le*.65),(u-2,v+le),(u+1,v+le*.77),(u+wid*.5,v+4),(u+wid,v-1)])
   poly(d,ps,Slag[7+j%3])
 a=np.array(im);a[~(lm|rm)]=0;return Image.fromarray(a)
def machinery_set(im):
 # Wrap every walking landing into the rock with two ragged bosses and a triangular cast bed.
 d=ImageDraw.Draw(im)
 for x,y,sgn,le in [(36,80,1,34),(38,195,1,25),(447,304,-1,49),(39,392,1,52)]:
  pl=[(x-8,y-8),(x+8,y-9),(x+11,y+5),(x+7,y+15),(x-9,y+12)]
  poly(d,pl,Cast[3]);line(d,pl[:3],Cast[8],2);riv(d,x,y-3,2);riv(d,x+2,y+7,2)
  beam(d,(x,y),(x+le*sgn,y-7),5);beam(d,(x,y+14),(x+le*sgn,y-7),4)

def ladder_entry(im):
 # A worker has bent a narrow bronze-toned extension into the two original stringers.
 # Its real x/y centreline is the same descent as the walk; the faceted grab and the tread sockets face left daylight.
 d=ImageDraw.Draw(im);x,y=N['mid'];_,bottom=N['turn']
 hand=blendr([C(.28,.030,294),C(.39,.038,314),C(.53,.033,343),C(.66,.034,23)],8)
 notch=[(x-5,y+1),(x+5,y+1),(x+5,y+8),(x+2,y+10),(x-5,y+7)]
 poly(d,notch,I[1]);line(d,[(x-5,y),(x-1,y),(x+2,y)],I[5])
 for side,z in [(-1,13),(1,9)]:
  u=x+6*side
  # The short hoops sit on either side of the opening; neither projects across the walking lip.
  pts=profile([(u,y+3),(u,y-3),(u+side*.15,y-z+2),(u+side*1.5,y-z),(u+side*3.1,y-z),(u+side*4.0,y-z+3),(u+side*4.0,y-2)])
  line(d,pts,hand[1],3)
  line(d,pts[6:25],hand[5 if side<0 else 4],1);line(d,pts[18:27],hand[6 if side<0 else 5],1)
  # Narrow wear and patches of cold grey are uneven down the iron, leaving most of both rails dark.
  line(d,[(u,y+4),(u,y+38),(u,bottom-2)],hand[1],2)
  for a,b in [(y+3,y+11),(y+18,y+29),(y+43,y+55)]:
   line(d,[(u-1,a),(u-1,b)],hand[3 if side<0 else 2],1)
  poly(d,[(u-3,y-1),(u+2,y-1),(u+3,y+2),(u-2,y+3)],I[3])
  line(d,[(u-2,y-1),(u+1,y-1)],hand[5])
 for j,yy in enumerate(range(y+7,bottom-2,9)):
  u=x-6;v=x+6
  # Inlay on the middle of the tread stops at each side. A darker underside and small contact socket
  # survive where the belt runs directly behind it; only the first two treads carry a worn pink-grey lip.
  line(d,[(u,yy+1),(v,yy+1)],hand[0],2)
  poly(d,[(u,yy-1),(u+2,yy-2),(v-2,yy-2),(v,yy-1),(v,yy),(u+1,yy)],hand[4 if j<3 else 3])
  le=7 if j==0 else 5 if j==1 else 3 if j in (2,5,7) else 2
  line(d,[(u+2,yy-2),(u+le,yy-2)],hand[6 if j<2 else 4],1)

def gate_sightline(im):
 # A held-open green shutter looks out into the flowering inlet, with one bent stop left in its channel.
 d=ImageDraw.Draw(im);pal=blendr([C(.34,.045,217),C(.52,.051,194),C(.67,.052,184),C(.79,.052,14)],9)
 p=[(27,76),(27,42),(31,36),(39,32),(60,32),(67,33),(70,39),(70,68),(67,75)]
 poly(d,p,Cast[1]);inner=[(33,72),(32,46),(35,40),(42,36),(60,35),(66,39),(65,71)]
 poly(d,inner,pal[6])
 # Two visible pieces of petal behind the raised gate suffice to place the other side.
 q=profile([(33,54),(40,52),(43,49),(51,44),(59,46),(65,51),(57,51),(52,52),(44,55)])
 poly(d,q,mix(M[5],Haze[11],.43));line(d,profile([(53,50),(52,59),(54,67),(52,73)]),pal[2],4)
 poly(d,profile([(33,62),(40,57),(44,59),(52,65),(57,63),(62,58),(65,59),(65,73),(34,74)]),pal[3])
 for x,hl in [(37,12),(40,9),(58,6),(60,11)]:
  line(d,profile([(x,69),(x+1,69-hl*.53),(x-2,69-hl)]),pal[1],2)
 p=profile([(32,41),(39,36),(56,35),(66,36),(68,42),(62,44),(47,43),(39,45),(33,46)])
 poly(d,p,Cast[3]);line(d,p[8:20],Cast[6],1)
 for x in (35,63):beam(d,(x,43),(x-1,73),3)
 line(d,profile([(26,71),(31,73),(43,72),(50,74),(62,72),(66,72)]),Cast[5],2)
 # At the weigh hatch, one curved steel flitch is sunk beneath a broad broken stone shoulder.
 q=profile([(387,282),(387,253),(389,233),(396,220),(409,215),(423,215),(446,215),(455,221),(459,234),(459,255),(460,277)])
 line(d,q,Cast[3],9);line(d,[(x-2,y-2) for x,y in q[6:28]],Cast[6],3)
 line(d,[(x-1,y-2) for x,y in q[9:19]],Cast[8],1)
 collar=profile([(394,282),(395,259),(393,243),(397,231),(406,223),(419,222),(434,221),(448,224),(453,234)])
 line(d,collar,Cast[2],5);line(d,collar[5:21],Cast[5],2)
 # Left jamb is a thick, partial shutter lying inside the bevel; right leaf remains in shadow.
 pp=profile([(403,277),(401,246),(403,235),(409,231),(415,230),(414,243),(411,264),(412,272),(405,279)])
 poly(d,pp,T[3]);line(d,pp[10:21],T[6],2)
 line(d,profile([(408,239),(406,256),(407,267)]),T[4],2)
 q=profile([(398,285),(408,280),(418,278),(423,277),(437,277),(448,275),(454,278),(450,282),(439,282),(432,284),(414,283)])
 poly(d,q,Cast[3]);line(d,q[7:25],T[6],2);line(d,q[13:21],T[8],1)
 # Anchor the tread to two haunches. Do not change the walking lip at 286.
 knee=profile([(410,294),(416,296),(424,298),(434,304),(439,311),(447,314),(452,309),(452,294)])
 poly(d,knee,Cast[3]);line(d,knee[5:19],Cast[5],2);riv(d,443,305,2)
def wet_feet(im):
 d=ImageDraw.Draw(im)
 # The winch cord enters a fold with a narrowing tail; the bracket is still in front of it.
 p=profile([(340,396),(341,403),(338,409),(332,411),(327,419),(320,423),(315,425),(311,423)])
 line(d,p,G[1],6);line(d,p,G[3],3);line(d,[(x-1,y) for x,y in p[4:23]],G[5],1)
 line(d,p[19:35],G[2],3);line(d,profile([(330,413),(328,424),(323,428),(317,428)]),G[2],2)
 q=profile([(36,367),(35,362),(38,354),(45,348),(44,341),(42,337)])
 line(d,q[:16],G[2],6);line(d,q[12:24],G[3],4);line(d,q[22:],G[3],2)
 line(d,profile([(42,338),(39,335),(40,331),(45,328)]),G[3],1)
 line(d,profile([(36,362),(32,354),(26,350)]),G[3],2)
 # The footpath doubles as the front lip of a partly submerged grating, dented by fallen scrap.
 p=[(0,496),(23,494),(43,496),(78,497),(95,496),(125,497),(162,496),(191,497),(211,498),(229,497),(247,496),(286,498),(324,497),(344,496),(359,497),(398,495),(420,496),(453,493),(479,495)]
 poly(d,p+[(479,502),(432,502),(346,500),(283,501),(213,500),(127,500),(63,501),(0,500)],Brine[2])
 # Interrupted light on the worn tops, with a neutral landing exactly at the bottom of the ladder and beneath Chen.
 for x0,x1,h,idx in [(7,38,496,5),(41,74,495,4),(79,93,496,4),(98,116,497,7),(118,156,496,6),(162,211,497,7),(209,241,497,6),(249,267,496,5),(282,308,497,6),(313,331,496,4),(340,366,497,5),(372,399,496,4),(412,437,496,4),(451,476,494,5)]:
  u=x1-x0;poly(d,[(x0,h),(x0+u*.28,h-1),(x0+u*.64,h-1),(x1,h),(x1-3,h+1),(x0+u*.63,h),(x0+u*.2,h+1)],Brine[idx])
 # Reed feet and shell fragments break the water around the salvaged grate only at the two ends.
 for x,y,r,c in [(22,496,13,3),(37,497,12,4),(61,496,10,5),(80,498,10,3),(356,498,8,3),(379,495,15,4),(400,496,9,5),(425,495,18,3),(439,493,14,4),(461,494,15,5)]:
  q=profile([(x-r,y+2),(x-r*.64,y-1),(x-r*.22,y-r*.32),(x+r*.42,y-r*.28),(x+r,y),(x+r*.52,y+2),(x-r*.37,y+3)])
  poly(d,q,Brine[c]);line(d,q[7:18],Brine[min(c+2,10)])
 for x,y,w in [(16,500,13),(42,500,19),(76,499,16),(347,500,7),(376,500,12),(419,499,28),(444,498,26)]:
  line(d,[(x,y),(x+w*.5,y),(x+w,y-1)],Brine[6],1)
def foreground_bank(im):
 d=ImageDraw.Draw(im)
 # Only the two corners nearest the lens. The three-metre scissor ladder and the doors remain clear at every height.
 for x,sg,y,w,h,seed in [(0,1,562,44,19,86),(479,-1,559,35,29,98)]:
  def sr(u,v):return (x+sg*u,y+v)
  r=random.Random(seed)
  p=profile([sr(-4,-7),sr(w*.16,-5),sr(w*.42,-2),sr(w*.52,1),sr(w*.85,4),sr(w,10),sr(w*.98,17),sr(w*.68,31),sr(-4,34)])
  poly(d,p,G[1]);line(d,p[10:25],G[2],2)
  for k in range(8):
   u=r.uniform(2,w*.60);le=r.uniform(.34,1.14)*h;li=r.uniform(-.81,.74);b=sr(u,4);t=sr(u+le*li,5-le)
   pp=profile([b,sr(u+le*li*.22,3-le*.44),t,sr(u+le*li*.39+1,4-le*.52),sr(u+3,4)])
   poly(d,pp,G[1+k%2]);line(d,pp[11:15],G[3],1)

def frames(save=False):
 m=main_niche();geol=blank((W,H));finish_shell(geol)
 # Etches and sulphur fringes are part of the rock, masked by its contour and by every nearer object.
 a=np.asarray(geol).copy();a[:,:,3]=np.minimum(a[:,:,3],np.asarray(m)[:,:,3]);m.alpha_composite(Image.fromarray(a));m.alpha_composite(main());layers={'back':bg_new(),'main':m,'front':front()}
 r1main(m);load_surface(m);r2main(m);machinery_set(m);finish_hoist(m);ladder_entry(m);liquid(m);water_margin(m);gate_sightline(m);wet_feet(m);foreground_bank(layers['front']);enamel_pan(ImageDraw.Draw(layers['main']),429,251)
 if save:
  for k,im in layers.items():im.save(OUT/(k+'.png'))
 out={}
 for n,((x,y),(ax,ay)) in VIEWS.items():
  im=blank((480,270))
  for k,(sx,sy) in S.items():
   if k=='front':im.alpha_composite(F.chen_idle(),(ax-x-28,ay-y-56))
   u=round(x*sx);v=round(y*sy);im.alpha_composite(layers[k].crop((u,v,u+480,v+270)))
  out[n]=im
 return out
def checks():
 from snowfield_art import components
 for n in ('main','front'):
  im=Image.open(OUT/(n+'.png'));mask=np.array(im)[:,:,3]>0;lab,count=components(mask,False);permit=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])));isolated=[i for i in range(1,count+1) if i not in permit];print(n,'悬空',[(int((lab==i).sum()),int(np.nonzero(lab==i)[1].min()),int(np.nonzero(lab==i)[0].min())) for i in isolated]);assert not isolated
def publish(label):
 fs=frames(label=='final')
 for n,im in fs.items():
  if label=='final':
   im.save(PRE/(('final' if n=='bottom' else 'final_'+n)+'.png'))
   if n=='bottom':im.resize((1920,1080),Image.Resampling.NEAREST).save(PRE/'final_1920.png')
  else:
   dest=PRE/'质感精修';dest.mkdir(exist_ok=True);im.resize((1920,1080),Image.Resampling.NEAREST).save(dest/f'{label}_{n}.png')
   if label=='r1_before':im.save(dest/f'第一版_{n}.png')
 if label=='final':
  m=Image.new('RGBA',(W,H),V[7]);m.alpha_composite(Image.open(OUT/'main.png'));pd=ImageDraw.Draw(m)
  for a,b,k in E:line(pd,[N[a],N[b]],(247,213,129) if k!='ladder' else (252,240,181),2)
  for a in ('bottom','lip','office'):x,y=N[a];oval(pd,x,y,4,4,(244,154,97))
  m.resize((360,405),Image.Resampling.NEAREST).save(PRE/'路线.png')
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--stage',default='final');ap.add_argument('--check',action='store_true');args=ap.parse_args()
 if args.check:
  checks()
  for n,im in frames().items():
   rr=check_image(np.array(im),school='block_room');print(report(rr,n));assert not any(z['level']=='FAIL' for z in rr)
 else:publish(args.stage)
