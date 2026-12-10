"""《云》真菌星 · 浮桶宿舍。花潮的品红伞沿、墨绿湿柄与弯曲桶腹。光从左上裂口进来。
原生 480×270，背景为菌沼晨光与后窗树影，主层为货桶住宅与行走面，前景为断开的外桶箍与水草。
指定 AI Oscar Python -B tools/fungal_raftloft_art.py --design / --thumbs / --preview。自选很亮，理由见 thumbs/选稿.md。
"""
from pathlib import Path
from PIL import Image,ImageDraw
import argparse,sys,math,random,json
import numpy as np
sys.path.insert(0,'/Users/jiamulin/Desktop/程序programs/AI Oscar')
import oscarkit
from oscarkit.palette import oklab_to_srgb
R=Path(__file__).resolve().parents[1]; A=R/'art/fungal_raftloft'; P=A/'_preview'; D=A/'_design'; C=P/'selfcheck'
W,H=480,270
nodes=dict(sill=(76,212),beam=(156,212),ladder=(209,212),stove=(377,212),top=(209,141),letters=(259,141))
def edge(a,b,k):return dict(a=a,b=b,kind=k,points=[nodes[a],nodes[b]])
paths=[edge('sill','beam','walk'),edge('beam','ladder','walk'),edge('ladder','stove','walk'),edge('ladder','top','ladder'),edge('top','letters','platform')]
def pal(l,c,h):
 a=math.radians(h);return tuple(map(int,oklab_to_srgb(np.array([[l,c*math.cos(a),c*math.sin(a)]]))[0]))
def save(i,f):f.parent.mkdir(parents=True,exist_ok=True);i.save(f)
def setup():
 for f in (A,D,P,C,P/'thumbs'):f.mkdir(parents=True,exist_ok=True)
 for f in (D,P): (f/'.gdignore').touch()
def data():
 (A/'walk.json').write_text(json.dumps(dict(size=[W,H],spawn='sill',nodes=nodes,paths=paths,doors=[dict(at='sill',to='fungal_bellworks',entry='bunk')],layers=[dict(name=n,speed=s) for n,s in [('back',[.32,.32]),('main',[1,1]),('front',[1.24,1.24])]]),indent=2)+'\n')
def shell(x0=38,y0=39,x1=436,y1=214):
 return [(x0,y1-34),(x0+3,y0+61),(x0+17,y0+34),(x0+42,y0+14),(x0+84,y0+5),(x0+153,y0),(x0+263,y0+3),(x1-54,y0+18),(x1-24,y0+37),(x1-7,y0+66),(x1,y1-37),(x1-7,y1-16),(x1-34,y1),(x0+35,y1),(x0+11,y1-11)]
def layout():
 i=Image.new('RGB',(W,H),'#eddecf'); d=ImageDraw.Draw(i);d.polygon(shell(),fill='#787080');d.rectangle((100,207,409,222),fill='#3d5655');d.polygon([(172,105),(297,106),(308,123),(296,185),(184,201)],fill='#b28885');d.polygon([(46,108),(91,99),(98,135),(47,144)],fill='#935f79');d.ellipse((355,178,386,201),fill='#417965')
 for e in paths:d.line(e['points'],fill='#ffe592',width=3)
 for x,y in nodes.values():d.ellipse((x-3,y-3,x+3,y+3),fill='#fff4cc')
 save(i,D/'布局.png');data()
def color_draft(bright):
 i=Image.new('RGB',(W,H),pal(.83 if bright else .66,.039,344));d=ImageDraw.Draw(i)
 for x,y,sz in [(11,84,53),(114,94,40),(404,68,52),(473,126,56)]:
  d.polygon([(x-3,y),(x+8,y-1),(x+5,238),(x-9,238)],fill=pal(.50,.041,172));d.ellipse((x-sz,y-23,x+sz,y+8),fill=pal(.62,.10,348))
 d.polygon(shell(),fill=pal(.39,.042,201));d.polygon(shell(50,53,425,209),fill=pal(.59 if bright else .45,.041,337))
 d.polygon([(101,75),(150,61),(219,208),(141,208)],fill=pal(.70 if bright else .56,.048,21))
 d.ellipse((330,83,386,122),fill=pal(.83,.035,354));d.polygon([(116,91),(131,93),(135,150),(117,147),(111,152)],fill=pal(.34,.038,185))
 for y in [133,184]:
  d.polygon([(169,y-12),(194,y-5),(260,y+2),(295,y-13),(298,y-7),(267,y+8),(203,y+3),(171,y-4)],fill=pal(.64,.082,350))
 for x in (170,296):d.rectangle((x,109,x+5,208),fill=pal(.31,.032,188))
 d.rectangle((57,211,415,224),fill=pal(.31,.046,165));d.polygon([(0,245),(70,220),(162,224),(269,232),(321,219),(404,220),(480,206),(480,270),(0,270)],fill=pal(.38,.05,174))
 return i
if __name__=='__main__':
 setup()
 if '--design' in sys.argv:layout();sys.exit()
 if '--thumbs' in sys.argv:
  for n,b in [('mid',False),('bright',True)]:save(color_draft(b),P/'thumbs'/('thumb_'+n+'.png'))
  sys.exit()


import fungal_codex_art as F
FP=F.Palette('bright')
leaf,berry=FP.leaf,FP.petals
def ramp(values,c,h,turn):
 return [pal(l,c*(.65+.35*math.sin(l*math.pi)),h+turn*k/(len(values)-1)) for k,l in enumerate(values)]
iron=ramp([.22,.30,.38,.46,.54,.62,.70,.79],.040,248,-70)
wood=ramp([.24,.30,.38,.46,.54,.61,.69,.77],.045,291,90)
linen=ramp([.39,.47,.55,.62,.69,.75,.82,.88],.042,323,67)
copper=ramp([.35,.43,.50,.57,.63,.71,.79],.074,335,73)
def xy(pts):return [(round(x),round(y)) for x,y in pts]
def poly(d,pts,c):d.polygon(xy(pts),fill=c)
def ln(d,pts,c,w=1):d.line(xy(pts),fill=c,width=w)
def curve(a,b,c,f,steps=32):
 pts=[]
 for j in range(steps+1):
  t=j/steps;s=1-t;pts.append(tuple(s**3*a[k]+3*s*s*t*b[k]+3*s*t*t*c[k]+t**3*f[k] for k in [0,1]))
 return pts
def fungus(im,x,y,h,r,tilt,seed,fog):
 a,ax=F.mushroom(FP,(0,h,r,max(3,int(r*.58)),int(tilt*.8),tilt,1),fog,seed,small=h<32)
 im.alpha_composite(a,(round(x-ax),round(y-a.height+1)))
def terrain(d,top,c):
 poly(d,top+[(W,H),(0,H)],c)
def outside():
 a=F.heavens(FP).convert('RGBA');d=ImageDraw.Draw(a)
 for j,(h,c) in enumerate([(145,6),(163,5),(188,4)]):
  top=[(x,h+6*math.sin(x*.019+j)+3*math.sin(x*.073)) for x in range(-1,486,3)]
  terrain(d,top,F.mix(leaf[c],FP.air,.57-j*.09))
  for k in range(8):
   x=(23+81*k+j*37)%505;ht=18+(k*13%29);fungus(a,x,h+2,ht,int(ht*.46),k%4-1,k+31*j,.64-j*.10)
 for x,y,h,r,t,seed,f in [(15,204,137,48,-6,9,.18),(447,193,93,46,6,18,.23),(337,168,69,26,-2,122,.40)]:
  fungus(a,x,y,h,r,t,seed,f)
 terrain(d,[(x,223+3*math.sin(x/23)+4*math.cos(x/43)) for x in range(-1,485,3)],leaf[3])
 for x,h in [(3,19),(18,31),(463,16),(475,26)]:
  F.thicket(a,FP,x,245,42,h,44+x,.09)
 return a
def bellshape(d,x,y,ww,hh,colors):
 pts=curve((x,y+hh*.3),(x+ww*.15,y-hh*.05),(x+ww*.86,y-hh*.08),(x+ww,y+hh*.24))
 poly(d,pts+curve((x+ww,y+hh*.24),(x+ww*.97,y+hh*.88),(x+ww*.69,y+hh),(x+ww*.36,y+hh))+
      [(x+ww*.16,y+hh*.83)],colors[2])
 ln(d,pts,colors[5],2)
def apron(d):
 ln(d,[(99,90),(104,95),(112,90)],iron[1],2);ln(d,[(125,91),(129,94),(135,88)],iron[2],2)
 poly(d,[(102,93),(107,94),(111,102),(119,103),(124,94),(128,93),(125,110),(132,131),(137,157),(127,155),(122,160),(115,155),(105,158),(101,153),(96,155),(101,125),(105,111)],leaf[3])
 poly(d,[(107,105),(116,109),(111,139),(108,154),(102,155)],leaf[5]);poly(d,[(119,111),(121,134),(129,154),(119,153),(115,136)],leaf[2]);poly(d,[(109,124),(124,122),(123,132),(115,135),(108,130)],leaf[4]);ln(d,[(109,124),(123,123)],leaf[6])
def bed(d):
 for x,y0 in [(167,103),(298,107)]:
  poly(d,[(x,y0),(x+5,y0-2),(x+7,208),(x+1,211)],wood[2]);ln(d,[(x+1,y0),(x+2,204)],wood[5],2)
  d.rectangle((x-1,201,x+8,211),iron[2]);ln(d,[(x,201),(x+7,201)],iron[5])
 for idx,(y,sag) in enumerate([(129,12),(176,13)]):
  cr=curve((170,y-3),(193,y+sag),(268,y+sag+4),(297,y-2))
  lo=curve((297,y+3),(264,y+sag+15),(209,y+sag+16),(170,y+1))
  poly(d,cr+lo,linen[4-idx]);ln(d,lo[1:-1],linen[2-idx],2)
  for x,wid in [(185,11),(195,13),(267,17),(280,9)]:
   u=(x-170)/127;yy=y+round(4*(sag+3)*u*(1-u))
   poly(d,[(x,yy),(x+wid,yy+1),(x+8,yy+5),(x+4,yy+6)],linen[5-idx])
  ln(d,cr[:19],linen[6-idx],2)
  poly(d,[(257,y+5),(269,y+2),(278,y-3),(286,y-2),(289,y),(282,y+6),(272,y+8)],linen[6-idx]);ln(d,[(276,y-2),(286,y-2),(289,y)],linen[7-idx])
  ln(d,[(167,y+5),(169,y-4),(174,y-2)],wood[6],2)
 # Narrow cargo straps form permanent ladder; rungs are actually gripped between the straps.
 for x in (202,217):
  ln(d,[(x-1,210),(x+1,139),(x+2,132)],iron[1],4);ln(d,[(x-1,204),(x+1,139)],iron[5])
 for y in (150,163,175,188,201):
  ln(d,[(203,y),(215,y-1)],wood[4],3)
 for j in range(2):
  x=240+j*7;y=136-j
  poly(d,[(x,y),(x+8,y-1),(x+7,y+1),(x+6,y+2),(x,y+3)],linen[6])
def house():
 im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
 for x in [55,370]:
  poly(d,[(x,207),(x+29,203),(x+34,228),(x+1,231),(x-4,223)],wood[2])
  ln(d,[(x-2,223),(x+2,230),(x+32,227)],wood[1],2)
 poly(d,shell(),iron[2]);poly(d,shell(41,43,433,213),iron[4]);poly(d,shell(50,54,425,210),wood[3])
 # Shell-belly reflected light, broad faceted wall stains follow curvature.
 poly(d,[(59,132),(75,89),(117,65),(195,55),(265,57),(253,68),(170,78),(121,105),(111,172),(75,177)],wood[4])
 poly(d,[(91,89),(124,67),(165,58),(225,58),(246,68),(214,90),(179,137),(172,169),(139,174)],wood[5])
 poly(d,[(123,83),(150,67),(163,65),(178,86),(216,183),(184,189),(146,140)],linen[2]);poly(d,[(142,75),(156,70),(205,167),(194,159)],linen[3])
 poly(d,[(273,59),(339,66),(396,89),(419,121),(421,170),(407,182),(373,177),(364,123),(327,91)],wood[2])
 # Back ribs, set into the barrel rather than outlined around it.
 for x,c in [(90,4),(166,4),(302,3),(390,2)]:
  pts=curve((x+11,67),(x-18,102),(x-16,166),(x,206))
  ln(d,pts,iron[c-1],5);ln(d,[(a+2,b) for a,b in pts[2:-5]],iron[c+1],2)
 # Crumpled riveted metal on crown.
 for p,col in [([(82,54),(125,46),(171,43),(145,49),(102,52)],iron[6]), ([(192,40),(257,42),(275,47),(220,45)],iron[6]), ([(340,55),(376,62),(404,79),(384,70)],iron[5])]:poly(d,p,col)
 # Left door is inset into section; back and front can be read through the gap.
 d.rounded_rectangle((55,119,92,213),radius=14,fill=iron[1]);d.rounded_rectangle((60,124,86,211),radius=10,fill=(0,0,0,0))
 ln(d,[(56,207),(56,139),(60,127),(65,122)],iron[6],3);ln(d,[(90,134),(90,205)],wood[1],3)
 # Rear light, genuine alpha opening to outdoors.
 d.ellipse((329,84,394,132),fill=iron[1]);d.ellipse((332,85,392,130),fill=iron[5]);d.ellipse((336,89,388,125),fill=(0,0,0,0))
 ln(d,[(359,89),(357,124)],iron[3],2)
 ln(d,[(329,125),(338,131),(366,133),(386,128)],wood[5],3)
 # Small daily objects cluster around sleeping/sorting and washing.
 ln(d,[(94,93),(111,89),(143,89)],wood[2],3);apron(d);bed(d)
 for x,y in [(136,195),(164,195),(271,207)]:
  poly(d,[(x,y-6),(x+7,y-7),(x+8,y-2),(x+13,y),(x+12,y+3),(x,y+3)],wood[1]);ln(d,[(x+2,y-6),(x+6,y-6)],wood[4])
 # Short cook shelf and the battered drip bucket.
 poly(d,[(326,164),(391,161),(405,164),(403,169),(324,172)],wood[5]);poly(d,[(324,172),(403,168),(401,173),(326,177)],wood[2])
 for x in [330,393]:poly(d,[(x,173),(x+5,172),(x+4,210),(x,211)],iron[2])
 d.ellipse((349,158,380,164),fill=iron[1]);bellshape(d,348,143,31,19,iron)
 ln(d,curve((349,150),(346,134),(372,132),(378,149)),iron[5],2)
 d.ellipse((349,144,378,149),fill=iron[1]);ln(d,[(350,147),(356,145),(369,145)],iron[6])
 for dx,hh in [(329,17),(339,12)]:
  d.rectangle((dx,162-hh,dx+5,162),fill=leaf[4]);d.rectangle((dx+1,159-hh,dx+4,162-hh),fill=wood[4]);d.line((dx+1,164-hh,dx+1,155),fill=leaf[7])
 # Shared boot shelf, nailed into the wall standard.
 poly(d,[(130,199),(177,198),(181,200),(178,202),(130,203)],wood[4])
 for xx in [133,173]:poly(d,[(xx,202),(xx+4,202),(xx+1,210),(xx,210)],iron[2])
 # Repurposed cargo case & a handful of torn thermal ration tickets.
 poly(d,[(339,194),(372,192),(380,194),(381,211),(339,211)],wood[2]);poly(d,[(339,194),(371,190),(381,193),(379,196),(340,197)],wood[5])
 ln(d,[(345,197),(346,209)],iron[3],2);ln(d,[(372,196),(373,210)],iron[3],2)
 for xx,yy in [(356,192),(360,193),(362,190)]:
  poly(d,[(xx,yy),(xx+9,yy-2),(xx+11,yy),(xx+6,yy+3),(xx,yy+2)],linen[5]);d.point((xx+8,yy),fill=copper[3])
 d.rectangle((353,183,358,191),fill=leaf[4]);d.rectangle((354,180,357,183),fill=iron[5]);ln(d,[(354,185),(354,188)],leaf[7])
 # Raised floorboards: the tread remains at the y=212 route.
 poly(d,[(47,212),(411,212),(429,203),(425,216),(403,222),(72,223),(49,219)],wood[2]);ln(d,[(54,212),(193,212),(211,213),(301,212),(408,212)],wood[6],2)
 for x,w,c in [(72,41,4),(170,19,3),(269,55,4),(360,28,4)]:poly(d,[(x,216),(x+w,215),(x+w-8,218),(x+2,218)],wood[c])
 # Drain is attached to the shell; marks run down from each fastener.
 for x,y,h in [(137,83,13),(145,87,6),(319,86,16),(387,142,11),(394,137,6),(77,105,6)]:
  poly(d,[(x,y),(x+3,y+1),(x+1,y+h),(x,y+h+2)],copper[2]);d.point((x+1,y),fill=iron[6])
 # Rolled seam, pitted steel and the edge of the roof tear.
 for p in [curve((52,107),(128,49),(272,49),(373,72)),curve((87,183),(139,204),(268,198),(317,184))]:
  ln(d,p,wood[3]);ln(d,[(x,y+1) for x,y in p[6:18]],wood[5])
 for xx,yy in [(112,73),(193,57),(279,59),(316,64),(302,187)]:
  d.ellipse((xx-1,yy-1,xx+2,yy+1),fill=iron[3]);d.point((xx,yy-1),fill=iron[6])
 poly(d,[(123,48),(151,42),(172,42),(164,46),(152,48),(145,52),(129,55)],(0,0,0,0))
 poly(d,[(128,54),(142,48),(154,51),(164,46),(160,53),(145,57)],iron[3]);ln(d,[(128,54),(142,48),(154,51)],iron[7])
 # Little family keepsakes clipped to a bent piece of belt.
 ln(d,curve((215,84),(233,88),(260,89),(278,79)),wood[2],2)
 for xx,yy,ww,hh in [(222,85,12,17),(243,87,14,12),(264,82,9,14)]:
  poly(d,[(xx,yy),(xx+ww,yy-1),(xx+ww-2,yy+hh),(xx+2,yy+hh+1)],linen[3]);poly(d,[(xx+2,yy+3),(xx+ww-2,yy+2),(xx+ww-3,yy+hh-3),(xx+3,yy+hh-2)],wood[4])
  ln(d,[(xx+3,yy-1),(xx+4,yy+2)],iron[1],2)
 # Collapsed blanket patch and cross-stitched load straps.
 for yy in (129,176):
  poly(d,[(219,yy+10),(237,yy+10),(249,yy+11),(241,yy+18),(229,yy+17)],copper[3]);ln(d,[(222,yy+11),(230,yy+13),(241,yy+13)],copper[5])
  ln(d,[(172,yy-4),(181,yy+2),(202,yy+6)],linen[5],2);ln(d,[(274,yy+7),(291,yy),(297,yy-3)],wood[2],2)
 for xx in [201,215]:ln(d,[(xx,141),(xx-1,135),(xx+4,134),(xx+5,139)],linen[3],2)
 poly(d,[(351,150),(356,151),(359,157),(365,161),(357,160),(352,157)],iron[4]);ln(d,[(350,147),(356,145),(369,145)],linen[6])
 ln(d,[(357,159),(362,161),(367,161)],iron[5]);ln(d,[(331,174),(331,197)],iron[5])
 # Broken lip, two walls of the same curled sheet.
 poly(d,[(148,42),(165,40),(175,40),(167,44),(157,45),(151,48)],iron[3]);ln(d,[(153,43),(163,41),(172,41)],iron[6])
 # The hanging prints preserve the people who used this space.
 for xx,yy in [(227,91),(231,92)]:
  d.ellipse((xx,yy,xx+2,yy+3),fill=linen[6]);poly(d,[(xx,yy+4),(xx+2,yy+3),(xx+4,yy+8),(xx-1,yy+8)],leaf[3])
 poly(d,[(246,94),(248,90),(253,90),(255,93),(251,93),(252,96),(250,96),(250,93)],berry[4]);ln(d,[(266,88),(271,88)],wood[2]);d.rectangle((267,83,269,86),fill=copper[5])
 # Apron ties, a rolled glove in the big patch pocket, worn hem and hip repair.
 ln(d,[(103,114),(96,117),(92,117),(89,120)],leaf[3],2)
 poly(d,[(121,143),(128,142),(132,149),(131,152),(125,150)],leaf[4])
 poly(d,[(111,122),(112,118),(113,120),(114,116),(116,117),(116,115),(118,117),(118,122)],copper[4])
 ln(d,[(111,123),(115,125),(120,122)],leaf[6],2)
 ln(d,[(103,152),(106,150),(110,151),(113,149)],leaf[5])
 # Damp track follows the lower rim exactly to the water vessel. Young inkcaps drink the leak.
 ln(d,[(346,128),(352,132),(354,134),(354,139),(356,142)],iron[4],2)
 ln(d,[(348,129),(353,132),(355,136)],iron[6])
 for xx,yy,hh,rr,tt,seed in [(378,159,11,6,-1,54),(384,161,8,4,1,56),(374,160,7,4,1,33)]:
  fungus(im,xx,yy,hh,rr,tt,seed,.10)
 poly(d,[(61,205),(85,205),(98,211),(74,212),(59,211)],iron[1])
 ln(d,[(59,210),(65,211),(80,211)],wood[6])
 for xx,y,ww in [(144,213,31),(272,214,42)]:
  poly(d,[(xx,y),(xx+ww-4,y),(xx+ww,y+2),(xx+4,y+4)],wood[4]);ln(d,[(xx+2,y+1),(xx+ww-8,y+1)],wood[5])
 poly(d,[(295,107),(298,100),(304,97),(304,102),(300,106),(300,112)],iron[3]);ln(d,[(296,106),(299,100),(303,99)],iron[6]);d.point((301,102),fill=iron[1])
 return im
def grass(im,x,y,seed):
 rr=random.Random(seed);d=ImageDraw.Draw(im)
 for i in range(21):
  xx=x+rr.randint(-20,20);h=rr.randint(8,28);l=rr.randint(-15,13);k=rr.randrange(2,6)
  poly(d,[(xx-2,y),(xx+l*.3-2,y-h*.6),(xx+l,y-h),(xx+l*.53+2,y-h*.45),(xx+2,y)],leaf[k])
def front():
 i=Image.new('RGBA',(W,H));d=ImageDraw.Draw(i)
 top=[(x,230+round(3*math.sin(x/17)+5*math.cos(x/39))) for x in range(-1,484,3)]
 terrain(d,top,leaf[2]);terrain(d,[(x,y+8+math.sin(x/32)*4) for x,y in top],leaf[1])
 for x,y,w in [(66,236,42),(113,241,19),(319,236,31),(400,239,45),(432,233,15)]:
  poly(d,[(x,y),(x+w*.18,y-3),(x+w*.75,y-2),(x+w,y),(x+w*.67,y+1),(x+w*.13,y+1)],leaf[3])
 for x in (14,35,447,476): grass(i,x,239+(x%6),9+x)
 for x,y,h,r,t in [(23,238,29,13,1),(36,239,16,9,-2),(450,238,41,18,2),(468,240,28,13,-1)]:fungus(i,x,y,h,r,t,37+x,0)
 # Three tips whose stalk bends beyond the frame are omitted at the right edge.
 ImageDraw.Draw(i).rectangle((478,215,479,217),fill=(0,0,0,0))
 return i
def mk():
 return {'back':outside(),'main':house(),'front':front()}
def comp(lays,at=(200,212),drawchen=True):
 i=lays['back'].copy();i.alpha_composite(lays['main'])
 if drawchen:
  s=F.chen_idle();i.alpha_composite(s,(at[0]-28,at[1]-56))
 i.alpha_composite(lays['front']);return i.convert('RGB')
def output():
 ls=mk()
 for n,a in ls.items():save(a,A/(n+'.png'))
 img=comp(ls);save(img,P/'current.png')
 save(img.resize((1920,1080),Image.Resampling.NEAREST),P/'current_4x.png')
 route=ls['back'].copy();route.alpha_composite(ls['main']);d=ImageDraw.Draw(route)
 for e in paths:ln(d,e['points'],pal(.88,.14,85),2)
 save(route,P/'路线.png')
if __name__=='__main__' and '--preview' in sys.argv:output()


if __name__=='__main__':
 if '--preview' in sys.argv:
  save(Image.open(P/'current.png'),P/'final.png');save(Image.open(P/'current_4x.png'),P/'final_1920.png')
 if '--check' in sys.argv:
  import subprocess
  from snowfield_art import components
  for layer in ('main','front'):
   m=np.array(Image.open(A/(layer+'.png')))[:,:,3]>0;lab,n=components(m,wrap=False);assert n==1
  proc=subprocess.run([sys.executable,'-B','-m','oscarkit.checks',str(P/'final.png'),'--school','block_room'],cwd='/Users/jiamulin/Desktop/程序programs/AI Oscar',capture_output=True,text=True);print(proc.stdout);assert '0 FAIL' in proc.stdout

