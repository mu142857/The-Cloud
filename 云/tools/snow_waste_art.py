"""《云》雪原 · 回程废罐。右上冷丁香工作光照着弧形压机、废物滑槽和单向逃生罐，底部有油灰。
指定 Python -B tools/snow_waste_art.py --design / --thumbs / --preview。选很亮，理由见预览目录。"""
import sys;sys.path.insert(0,"/Users/jiamulin/Desktop/程序programs/AI Oscar")

import oscarkit
from snow_fan_art import *
NAME='snow_waste'
ns=dict(power=(55,211),intake=(157,211),chute=(206,269),bridge=(267,239),press=(345,239),fork=(476,257),upper=(556,190),rise=(556,132),vent=(634,132),pit=(545,297),can=(627,297))
ps=route(ns,('power','intake','walk'),('intake','chute','stairs',(164,214),(199,266)),('chute','bridge','stairs',(232,269)),('bridge','press','platform'),('press','fork','walk',(415,239)),('fork','upper','stairs',(492,254),(550,192)),('upper','rise','ladder'),('rise','vent','platform'),('fork','pit','stairs',(488,258),(532,296)),('pit','can','walk'))
info=dict(size=[720,350],spawn='power',nodes=ns,paths=ps,doors=[dict(at='power',to='snow_power',entry='waste'),dict(at='vent',to='snow_spindle',entry='launch',oneway=True),dict(at='can',to='fungal_bellworks',entry='start',oneway=True)],layers=[dict(name=k,speed=[s,s]) for k,s in [('back',.35),('main',1.),('front',1.18)]])
shots={'entry':(0,16,200,267),'press':(145,36,345,239),'can':(240,80,446,248)}
def draft(bright=None):
 i=Image.new('RGB',(720,350),ice[6 if bright else 4]);d=ImageDraw.Draw(i)
 for x in [143,222]:poly(d,[(x-28,0),(x+24,0),(x+20,100),(x-4,184),(x-17,188),(x+2,92)],steel[4])
 poly(d,[(277,210),(283,88),(311,51),(386,42),(440,63),(452,209),(421,213),(404,92),(348,78),(314,105),(307,210)],steel[3]);poly(d,[(320,73),(397,66),(407,105),(382,142),(369,155),(342,135)],steel[5])
 door(d,55,211,46,60);door(d,634,132,76,54);oval(d,627,261,54,33,steel[4])
 draw_walk(d,ps,rgb(.85,.12,76) if bright is None else steel[5],4)
 return i if bright is None else i.crop((145,36,625,306))
if __name__=='__main__':
 a,pr,ds=rooms(NAME)
 if '--design' in sys.argv:wire(info,NAME);save(draft(),ds/'布局.png');sys.exit()
 if '--thumbs' in sys.argv:
  for k,b in [('mid',False),('bright',True)]:save(draft(b),pr/'thumbs'/('thumb_'+k+'.png'))
  sys.exit()


def pathbed(d,pts):
 for j,(a,b) in enumerate(zip(pts,pts[1:])):
  x,y=a;X,Y=b
  if X==x:ladder(d,x,min(y,Y),max(y,Y));continue
  if abs(y-Y)>12:
   num=max(4,math.ceil(abs(Y-y)/4));seq=[(x,y)]
   for k in range(1,num+1):
    u=k/num;xx=x+(X-x)*u;yy=y+(Y-y)*u
    seq+=[(xx,seq[-1][1]),(xx,yy)]
   poly(d,seq+[(X,Y+8),(x,y+10)],steel[3]);line(d,seq,steel[6])
  else:
   poly(d,[a,b,(X,Y+8),(x,y+9)],steel[2]);line(d,[a,b],ice[6],2)
def chute(d,pts,width,shine):
 # Asymmetric taper at the spout; sleeves straddle each weld.
 left=[(xx-width*.5*(1-i*.1),yy) for i,(xx,yy) in enumerate(pts)];right=[(xx+width*.5*(1-i*.1),yy-1) for i,(xx,yy) in enumerate(pts)]
 poly(d,left+right[::-1],steel[2]);poly(d,[(x+4,y) for x,y in left]+[(x-8,y) for x,y in right[::-1]],steel[shine])
 for i in range(1,len(pts)-1):
  x,y=pts[i];w=width*(1-i*.1);poly(d,[(x-w*.54,y-3),(x+w*.54,y-5),(x+w*.51,y+2),(x-w*.53,y+5)],steel[3]);line(d,[(x-w*.45,y-3),(x+w*.39,y-5)],ice[6],2)
 line(d,right,ice[6],2)
def scrap(d,x,y,w,h,k,seed):
 rr=random.Random(seed);pts=[(x-w*.52,y),(x-w*.43,y-h*.57),(x-w*.2,y-h*.83),(x-w*.11,y-h*.56),(x+w*.17,y-h),(x+w*.25,y-h*.71),(x+w*.5,y-h*.76),(x+w*.48,y-1)]
 poly(d,pts,steel[k]);poly(d,[pts[1],pts[2],pts[3],(x+w*.03,y-2),(x-w*.20,y-h*.28)],steel[min(7,k+2)]);line(d,[pts[4],pts[5],pts[6]],ice[6])
def waste_layers():
 back=frozen_wall(layersize(info,(.35,.35)),12,True);d=ImageDraw.Draw(back);bw,bh=back.size
 for x,y,w,h in [(0,112,154,101),(172,88,212,132),(441,81,119,150)]:
  poly(d,[(x,y+h),(x,y+39),(x+13,y+10),(x+w*.64,y),(x+w-10,y+19),(x+w,y+h)],ice[3])
  poly(d,[(x+8,y+h),(x+9,y+40),(x+30,y+23),(x+w*.65,y+12),(x+w-19,y+22),(x+w-10,y+h)],ice[2])
  for j in range(3):line(d,[(x+5,y+h-14-j*9),(x+w-10,y+h-14-j*9)],ice[4],3)
 # Frosted clerestory; light spills through a deep cut only where the rock permits.
 poly(d,[(bm,by) for bm,by in [(bw-139,0),(bw-51,0),(bw-182,151),(bw-207,168),(bw-222,166),(bw-213,138)]],ice[5])
 poly(d,[(bw-122,3),(bw-84,3),(bw-196,143),(bw-211,150)],ice[6])
 for xx,yy in [(bw-161,97),(bw-167,116),(bw-215,139),(61,69),(106,52)]:
  line(d,[(xx,yy),(xx-6,yy+15),(xx-3,yy+20),(xx-15,yy+40)],ice[4]);line(d,[(xx-5,yy+15),(xx-2,yy+20)],ice[7])
 main=Image.new('RGBA',tuple(info['size']));d=ImageDraw.Draw(main)
 # Section through the waste transfer hall. Ice anchored roof meets steel on selective piers.
 roof=[(x,18+8*math.sin(x/69)+math.sin(x/18)*3) for x in range(-4,730,6)]
 poly(d,[(0,0),(720,0),*roof[::-1]],ice[5]);slab(d,8,18,102,51);slab(d,490,21,112,63)
 for x,ww in [(2,23),(284,19),(697,23)]:
  poly(d,[(x,0),(x+ww,0),(x+ww-3,164),(x+ww+7,343),(x+4,350)],steel[3]);line(d,[(x+ww-5,10),(x+ww-7,153),(x+ww,330)],steel[5],3)
 # Continuously drawn underfloor; bed is trimmed later to the walkway coordinates.
 terre=[(0,213),(157,212),(195,278),(223,281),(270,242),(415,240),(473,258),(543,300),(720,299)]
 poly(d,terre+[(720,350),(0,350)],steel[2]);poly(d,[(0,231),(144,223),(193,297),(240,292),(274,258),(401,253),(479,275),(540,316),(720,305),(720,350),(0,350)],steel[1])
 # Concrete lower shoes are sunk into the cut bank; each shoe is tied to the foundation.
 for x,y in [(283,238),(447,246)]:
  poly(d,[(x-17,y-19),(x+11,y-21),(x+18,y-7),(x+21,y+3),(x-21,y+3)],steel[4]);line(d,[(x-18,y-7),(x+16,y-9)],steel[6],2)
  for ox in (-13,12):bolt(d,x+ox,y-5,2)
 for x in [307,375,398]:box(d,x,227,8,13,steel[2])
 # Left conveyor discharge: separate fabric chute and household slop-pipe.
 chute(d,[(95,-5),(111,58),(155,102),(176,167),(166,193)],38,5)
 chute(d,[(231,-4),(235,49),(226,111),(208,178),(207,212)],56,4)
 for endx,endy,ww in [(166,193,22),(207,212,33)]:
  poly(d,[(endx-ww//2,endy-7),(endx+ww//2+1,endy-11),(endx+ww//2,endy+1),(endx-ww//2+3,endy+2)],steel[1]);line(d,[(endx-ww//2+1,endy-7),(endx+ww//2,endy-11)],ice[6],2)
 poly(d,[(194,211),(205,207),(208,208),(207,213),(203,218),(200,218),(201,212)],warm[2]);line(d,[(202,211),(205,210)],warm[4])
 oval(d,164,197,4,6,steel[4]);line(d,[(161,195),(166,193)],ice[7])
 for x,y,h in [(179,235,12),(195,261,18),(213,269,12)]:scrap(d,x,y,22,h,4,x)
 door(d,55,211,50,69);lamp(d,29,146);logo(d,78,150,steel[6])
 # Eccentric pressing yoke: forged arches, a chromed cylinder and a battered bed.
 outer=curve((268,236),(268,159),(265,74),(300,52))+curve((300,52),(338,25),(405,36),(432,60))+curve((432,60),(454,82),(462,161),(459,225))
 inner=curve((429,229),(423,161),(428,102),(401,82))+curve((401,82),(376,66),(329,66),(312,85))+curve((312,85),(291,104),(307,183),(296,233))
 poly(d,outer+inner,steel[2]);line(d,outer[12:64],steel[6],7);line(d,inner[5:61],steel[4],5)
 poly(d,[(278,169),(285,91),(300,65),(322,54),(311,69),(292,107),(290,190)],steel[5])
 poly(d,[(413,61),(433,75),(445,107),(455,185),(447,182),(434,115)],steel[4])
 for x,y in [(283,189),(286,144),(295,94),(313,62),(400,60),(436,123),(444,185)]:bolt(d,x,y,4)
 box(d,340,50,53,47,steel[4]);box(d,347,80,40,47,steel[1]);poly(d,[(350,88),(379,88),(377,141),(369,149),(351,144)],steel[6]);box(d,356,88,8,49,ice[7])
 poly(d,[(330,134),(382,132),(399,142),(391,155),(383,155),(379,164),(369,159),(358,169),(342,160),(320,161),(315,152)],steel[3]);line(d,[(319,147),(337,136),(380,134),(396,141)],steel[6],3)
 box(d,303,206,105,28,steel[3]);poly(d,[(301,204),(402,201),(416,207),(405,215),(301,214)],steel[5])
 for j,(x,y,w,h,k) in enumerate([(317,202,29,21,3),(343,201,43,37,4),(374,200,41,26,5),(391,202,20,12,3)]):scrap(d,x,y,w,h,k,46+j)
 # Waste cloth trapped in jaws. Clotted cold residue hangs off the mouth.
 poly(d,[(363,169),(373,160),(379,157),(385,161),(391,164),(398,168),(395,172),(387,169),(379,172),(378,181),(373,188),(368,186),(372,175)],warm[2])
 poly(d,[(375,162),(381,161),(384,164),(377,168),(373,167)],warm[4]);line(d,[(369,182),(375,184)],ice[6],2)
 # Hydraulic return line follows the outside of the frame, enters the piston through a brass union.
 pipe(d,[(385,78),(399,78),(407,69),(417,71),(427,86),(432,115)],6)
 for x,y in [(349,92),(349,126)]:box(d,x,y,35,4,steel[4]);line(d,[(x+3,y),(x+29,y)],ice[7])
 for x,y in [(341,67),(381,69)]:bolt(d,x,y,3)
 line(d,[(378,98),(375,104),(375,123),(372,131)],steel[5],2)
 # High escape pipe and low shipping drum have different silhouettes.
 pipe(d,[(708,51),(674,51),(659,62),(641,74),(634,109)],61)
 door(d,634,132,72,48);line(d,[(603,116),(612,108),(656,108),(664,114)],steel[4],3)
 # Longitudinal ribs on the shipping capsule; the hatch is an actual dark open mouth.
 oval(d,627,262,58,39,steel[2]);oval(d,628,257,54,33,steel[4]);poly(d,[(579,246),(592,236),(638,229),(668,239),(666,244),(609,241)],steel[6])
 for xx in [598,653]:line(d,curve((xx,233),(xx-8,245),(xx-7,274),(xx+2,288)),steel[2],4)
 oval(d,631,267,18,24,steel[1]);oval(d,633,268,13,19,steel[0]);line(d,arc(631,266,19,24,-85,30),ice[6],2)
 poly(d,[(589,257),(591,252),(596,248),(600,249),(605,254),(601,256),(598,255),(597,263),(594,265),(594,255)],ice[5])
 poly(d,[(586,256),(590,250),(594,247),(601,246),(608,252),(609,255),(603,257),(598,256),(591,258)],warm[3])
 poly(d,[(594,255),(601,255),(599,259),(600,266),(596,266),(595,261)],ice[6]);line(d,[(589,254),(593,250),(599,249)],warm[5],2);d.point((604,252),fill=steel[4])
 for x in [585,659]:poly(d,[(x,285),(x+8,284),(x+11,297),(x-4,297)],steel[1])
 for e in ps:pathbed(d,e['points'])
 platform(d,539,576,190);ladder(d,556,132,190);bolt(d,548,193,2);bolt(d,564,193,2)
 # Black return doorway has its own threshold and cable sleeve on the shadowed wall.
 poly(d,[(35,205),(35,160),(42,149),(50,147),(45,158),(44,203)],steel[4]);poly(d,[(47,208),(67,208),(72,201),(74,204),(72,211),(42,211)],steel[3]);line(d,[(51,187),(58,181),(72,181)],ice[4],2)
 for yy in [160,190]:box(d,33,yy,5,6,steel[5]);line(d,[(33,yy),(37,yy)],ice[7])
 # Packed scrap blocks, flattened kitchenware and different bands. No repeat pattern.
 for x,y,ww,hh in [(306,214,29,17),(339,215,25,18),(371,216,30,15)]:
  poly(d,[(x,y+3),(x+4,y),(x+ww,y+1),(x+ww-1,y+hh),(x+2,y+hh)],steel[2])
  for z in [3,8,11]:
   line(d,[(x+2,y+z),(x+8,y+z-2),(x+13,y+z),(x+ww-4,y+z-1)],steel[4])
  poly(d,[(x+ww*.65,y+1),(x+ww*.77,y),(x+ww*.8,y+hh),(x+ww*.69,y+hh-1)],steel[5])
 # Back of the capsule: ring overlaps the door which has slid sideways inside the drum.
 poly(d,[(623,257),(631,250),(639,250),(640,256),(634,261),(630,274),(624,277),(622,273)],steel[3]);line(d,arc(634,270,12,14,115,208),steel[5],2)
 for xx in (612,626):line(d,[(xx,289),(xx+8,288)],steel[6],2)
 # The open exhaust has a distant pale slit; droplets darken the lower flange of the flange.
 poly(d,[(611,107),(616,98),(634,95),(649,97),(653,101),(640,100),(624,102),(619,106)],ice[6]);line(d,[(621,101),(633,98),(645,99)],ice[8],2)
 for xx,yy in [(618,123),(650,117),(657,121)]:line(d,[(xx,yy),(xx+1,yy+4),(xx-1,yy+10)],steel[5])
 # Staging platform supports and the maintenance stairs to the high exhaust.
 for x,y in [(267,239),(385,239),(552,192),(604,132)]:poly(d,[(x,y+7),(x+20,y+7),(x-1,y+25)],steel[3])
 for x,y in [(46,208),(280,237),(507,239),(632,294)]:bolt(d,x,y,2)
 front=Image.new('RGBA',layersize(info,(1.18,1.18)));fd=ImageDraw.Draw(front);ww,hh=front.size
 for xx,y0,h in [(0,13,74),(ww-10,0,107)]:pipe(fd,[(xx,y0),(xx+4,y0+h)],15)
 poly(fd,[(0,hh),(0,hh-32),(24,hh-26),(48,hh-14),(112,hh-13),(157,hh-4),(ww-140,hh-5),(ww-51,hh-15),(ww,hh-30),(ww,hh)],steel[1])
 return dict(back=back,main=main,front=front)
if __name__=='__main__' and '--preview' in sys.argv:painting(NAME,info,waste_layers,shots)


if __name__=='__main__':
 if '--preview' in sys.argv:finals(NAME,shots,'press')
 if '--check' in sys.argv:inspect_room(NAME,shots)

