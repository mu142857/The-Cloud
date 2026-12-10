"""《云》真菌星 · 浮桶宿舍。花潮的品红伞沿、墨绿湿柄与弯曲桶腹。主光从右舷窗透入，左门只借到湿岸反光。
原生 480×270，背景为菌沼余晖和窗外浅水，主层为泥岸里的船舱与两铺，前景为湿苔、菌伞和船底滩泥。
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
# A thin-walled salvage hull half in a bank. The wood below the interior waterline is wet;
# the open porthole and mud bank are physical openings / material, not screened-on decorations.
from PIL import ImageFilter
from oscarkit.palette import to_lab
def blend(a,b,t):return tuple(oklab_to_srgb((to_lab(a)*(1-t)+to_lab(b)*t)[None])[0])
def cols(*p):return [pal(*q) for q in p]
lag=cols((.20,.035,250),(.26,.039,244),(.32,.045,223),(.39,.043,202),(.45,.038,184),(.52,.034,173),(.60,.042,155),(.67,.042,144),(.76,.043,121))
peat=cols((.195,.031,273),(.265,.039,267),(.325,.041,260),(.38,.041,251),(.435,.03,226),(.48,.03,202),(.555,.035,177),(.62,.035,164))
oak=cols((.225,.035,270),(.28,.038,275),(.34,.034,295),(.397,.038,323),(.452,.043,341),(.514,.045,357),(.58,.052,18),(.65,.061,29),(.735,.056,42),(.80,.047,48))
aqua=cols((.20,.042,240),(.275,.047,222),(.35,.056,202),(.405,.062,187),(.475,.060,181),(.57,.05,163),(.655,.037,151),(.735,.036,138),(.81,.04,115))
rose=cols((.29,.045,301),(.37,.052,317),(.46,.056,330),(.545,.066,343),(.62,.072,354),(.69,.076,6),(.76,.065,19),(.817,.056,31),(.871,.046,49))
skin=cols((.31,.04,305),(.385,.044,317),(.466,.041,335),(.55,.045,350),(.62,.047,5),(.69,.047,18),(.759,.046,33),(.82,.042,44),(.873,.036,53))
UV=np.mgrid[:H,:W]; Y,X=UV
def vnoise(h,w,sy,sx,seed):
 rng=np.random.default_rng(seed);n,m=math.ceil(h/sy)+2,math.ceil(w/sx)+2;g=rng.random((n,m));yy,xx=np.ogrid[:h,:w];yy=yy/sy;xx=xx/sx;i=yy.astype(int);j=xx.astype(int);v=yy-i;u=xx-j;u=u*u*(3-2*u);v=v*v*(3-2*v);return ((1-u)*g[i,j]+u*g[i,j+1])*(1-v)+((1-u)*g[i+1,j]+u*g[i+1,j+1])*v
def fillmask(mask,pal,tones):
 arr=np.zeros((*mask.shape,4),'u1');arr[:,:,:3]=np.asarray(pal)[np.clip(np.rint(tones),0,len(pal)-1).astype('u1')];arr[:,:,3]=255*mask;return Image.fromarray(arr)
def maskpath(pts):
 im=Image.new('L',(W,H));poly(ImageDraw.Draw(im),pts,255);return np.asarray(im)>0
def ell(d,x,y,rx,ry,c):
 d.ellipse((round(x-rx),round(y-ry),round(x+rx),round(y+ry)),fill=c)
def rec(d,b,c):d.rectangle(tuple(round(v) for v in b),fill=c)
def arc(p,q,r,s):return curve(p,q,r,s,42)
def stroke_curve(d,ps,c,n):ln(d,ps,c,n)
def root(d,p,ws,cs):
 # Tapered organic tubes. A changing top shoulder and one short moist lip describe the section.
 for j in range(len(p)-1):
  a,b=p[j:j+2];w1,w2=ws[j:j+2];dx,dy=b[0]-a[0],b[1]-a[1];le=max(1,math.hypot(dx,dy));nx=-dy/le;ny=dx/le
  poly(d,[(a[0]-nx*w1*.5,a[1]-ny*w1*.5),(b[0]-nx*w2*.5,b[1]-ny*w2*.5),(b[0]+nx*w2*.5,b[1]+ny*w2*.5),(a[0]+nx*w1*.5,a[1]+ny*w1*.5)],cs[1])
  if w1>2:ln(d,[(a[0]-nx*w1*.24,a[1]-ny*w1*.24),(b[0]-nx*w2*.24,b[1]-ny*w2*.24)],cs[2],max(1,round(w2*.25)))
 for j in range(1,len(p)-1):ell(d,*p[j],ws[j]*.39,ws[j]*.39,cs[1])
def landscape():
 n=vnoise(H,W,31,57,821);dust=vnoise(H,W,5,38,834)
 sky=cols((.45,.056,272),(.52,.054,284),(.585,.057,300),(.645,.056,315),(.70,.061,330),(.76,.065,346),(.825,.061,8),(.869,.050,32),(.898,.048,51))
 a=fillmask(np.ones((H,W),bool),sky,.65+Y/39+2.35*np.exp(-((X-341)/185)**2-((Y-102)/75)**2)+.40*(n-.5)+.14*dust);d=ImageDraw.Draw(a)
 for j in range(3):
  base=154+j*25;rng=random.Random(922+j);target=blend(sky[5],lag[6],.2+j*.18)
  for k in range(6+j):
   xx=rng.randint(-25,510);hh=rng.randrange(29,67);ww=hh*rng.uniform(.41,.85);tilt=rng.randrange(-8,7)
   cr=arc((xx-ww,base-hh+6),(xx-ww*.7,base-hh-14),(xx+ww*.01,base-hh-16),(xx+ww*.3,base-hh-10))+arc((xx+ww*.3,base-hh-10),(xx+ww*.57,base-hh-6),(xx+ww*.8,base-hh+2),(xx+ww,base-hh+5))
   floor=arc((xx+ww,base-hh+5),(xx+ww*.48,base-hh+12),(xx-ww*.42,base-hh+13),(xx-ww,base-hh+6))
   poly(d,[(xx-4,base+5),(xx+3+tilt,base-hh+2),(xx+7+tilt,base-hh+3),(xx+4,base+5)],blend(target,lag[4],.13))
   poly(d,cr+floor,blend(target,rose[4],.06+j*.07))
  h=base+drift1(W,42,5,811+j);poly(d,[(x,round(h[x])) for x in range(0,W,2)]+[(W,268),(0,268)],target)
 # Silhouette half outside the frame. Its cap fringes are sparse through the wet air.
 for xx,base,hh,ww,lean,seed in [(-29,210,161,81,8,18),(468,211,135,52,-4,59),(383,163,82,42,-8,77)]:
  aa=Image.new('RGBA',(W,H));fungus(aa,xx,base,hh,ww,lean,seed,.37 if xx!=383 else .65)
  ar=np.array(aa);m=ar[:,:,3]>0;c=sky[3] if xx!=383 else sky[5]
  ar[:,:,:3]=(ar[:,:,:3]*(.57 if xx!=383 else .41)+np.array(c)*(.43 if xx!=383 else .59)).astype('u1');a.alpha_composite(Image.fromarray(ar))
 return a
def drift1(w,period,amp,seed):
 rng=np.random.default_rng(seed);q=np.arange(-period,w+2*period,period);return np.interp(np.arange(w),q,rng.uniform(-amp,amp,len(q)))
outer=arc((32,196),(27,157),(36,111),(60,79))+arc((60,79),(91,35),(147,34),(206,36))+arc((206,36),(260,36),(289,29),(341,43))+arc((341,43),(391,53),(436,88),(446,140))+arc((446,140),(453,175),(431,209),(395,222))+arc((395,222),(312,234),(104,231),(65,223))+arc((65,223),(48,220),(37,211),(32,196))
inner=arc((48,193),(45,153),(54,113),(71,90))+arc((71,90),(104,54),(146,49),(202,49))+arc((202,49),(261,49),(291,44),(337,55))+arc((337,55),(386,66),(422,98),(432,142))+arc((432,142),(436,173),(417,200),(393,207))+[(79,211),(57,206)]
def hullbody():
 rng=random.Random(226);coarse=vnoise(H,W,20,45,44);fine=vnoise(H,W,5,29,69);grain=vnoise(H,W,2,18,383)
 om=maskpath(outer);im=Image.new('RGBA',(W,H))
 shellval=3.0+1.05*np.sin((X-24)/70)+1.1*np.cos((Y-42)/19)+1.80*(coarse-.5)+.8*(fine-.5)
 im.alpha_composite(fillmask(om,lag,shellval));mi=maskpath(inner)
 # Rolled inner skin in curved staves. Caustic light falls below and to the left of the starboard porthole.
 curv=10*((X-240)/179)**2+3.2*np.sin(X/66);z=Y-curv
 sl=np.array([-3,16,33,51,66,80,97,111,127,145,161,183,198,212,226,242,266]);band=np.clip(np.searchsorted(sl,z)-1,0,len(sl)-2);deep=z-sl[band];frac=deep/(sl[band+1]-sl[band])
 light=2.65+2.65*np.exp(-((X-322)/112)**2-((Y-107)/65)**2)+1.15*np.exp(-((X-106)/61)**2-((Y-101)/60)**2)-.7*np.clip((Y-157)/42,0,1)
 step=light+.71*(coarse-.5)+.44*(fine-.5)+.31*(grain-.5)+.25*np.sin(band*2.4)
 step-=((deep<1.65)&(fine>.16))*1.07;step+=((deep>2)&(deep<3.4)&(fine>.55))*.8
 raylo=129+.56*(333-X);rayhi=94+.56*(333-X)
 ray=np.clip((Y-rayhi+5)/11,0,1)*np.clip((raylo-Y+5)/11,0,1)*np.clip((354-X)/14,0,1)*np.clip((X-193)/77,0,1)
 step+=ray*(.35+.44*np.clip((X-159)/143,0,1))
 im.alpha_composite(fillmask(mi,[blend(oak[k],oak[min(9,k+1)],j/3) for k in range(10) for j in range(3)],step*3));d=ImageDraw.Draw(im)
 # Crown folds curl inward, with a broad lip on the inner flange.
 ln(d,inner[:85],lag[1],3);ln(d,outer[50:103],lag[6],2);ln(d,outer[127:151],lag[4],2)
 for j,x in enumerate([91,153,286,404]):
  yy=round(84 if j in [0,3] else 52);end=209
  p=arc((x+4,yy),(x-18,yy+39),(x-15,184),(x-4,end))
  ln(d,p,wood[1],5);ln(d,p[3:-2],lag[3+j%2],2);ln(d,p[8:18],lag[5])
  for xx,yy in p[7:40:12]:ell(d,xx,yy,1,1,lag[1]);d.point((round(xx),round(yy-1)),fill=lag[5])
 # Vessel door and window both open to the separate marsh layer.
 p=arc((54,207),(51,191),(51,146),(55,136))+arc((55,136),(57,120),(72,117),(82,126))+arc((82,126),(88,135),(88,181),(90,210))
 poly(d,p+[(53,211)],lag[1]);ln(d,p[:79],lag[5],3)
 p=arc((60,208),(58,191),(57,144),(61,135))+arc((61,135),(65,125),(76,123),(79,132))+[(83,209)]
 poly(d,p, (0,0,0,0));ln(d,p[10:47],oak[6],2)
 # A thick ellipse rolled inwards. The far rim is recessed up and right, exposing the near return.
 porthole(im)
 return im
def sewn_bed(d,lo,y,w,amp,upper):
 rng=random.Random(y);hi=lo+w
 xx=np.arange(lo,hi+1);u=(xx-lo)/w
 # Taut head rope, deeply weighted at one tether and shallower at the other.
 top=y+amp*np.sin(u*math.pi)**.84+1.7*np.sin(u*2*math.pi); top[-1]=y+1
 bp=y+amp*.84+4
 path=[(a,b) for a,b in zip(xx,top)]; seam=[(a,b+2+6*math.sin(float(t)*math.pi)**.68) for a,b,t in zip(xx,top,u)]
 poly(d,path+list(reversed(seam)),oak[1]);ln(d,path,oak[5],3)
 # Both residents keep their blanket differently: one rolled at the foot; the other extending over the lip.
 ranges=(.19,.88) if upper else (.09,.73);x0=round(lo+w*ranges[0]);x1=round(lo+w*ranges[1]);a=np.arange(x0,x1+1)
 fr=(a-x0)/(x1-x0);tt=top[a-lo]-4-2.2*np.sin(fr*8)-1.3*np.sin(fr*19);length=(8+10*np.sin(fr*math.pi)**.64) if upper else (11+16*np.sin(fr*math.pi)**.58)
 length+=np.sin(fr*18+1)*3;bot=tt+length
 m=(X>=x0)&(X<=x1)&(Y>=np.interp(X,a,tt))&(Y<=np.interp(X,a,bot))
 v=(Y-np.interp(X,a,tt))/np.maximum(1,np.interp(X,a,length));U=(X-x0)/(x1-x0)
 folds=1.3*np.sin(U*19+.63*v)+.63*np.sin(U*37-1.7*v)+.45*np.sin(U*8-3.1*v)
 tone=4.8-2*np.maximum(0,v)+folds+np.clip((X-170)/92,0,1)*.85-.75*(v>.89)
 fabric=rose if upper else [blend(c,aqua[min(i,8)],.69) for i,c in enumerate(skin)]
 arr=np.asarray(fabric)[np.clip(np.rint(tone),0,8).astype('u1')];mask=Image.fromarray(m.astype('u1')*255);img=Image.fromarray(arr.astype('u1'))
 d._image.paste(img,(0,0),mask)
 for j in range(2,len(a)-4,8):
  if (j//8)%4!=1:ln(d,[(a[j],bot[j]-2),(a[j+3],bot[j+3]-2)],fabric[4 if j%3 else 5])
 # Filled pillow lies on the slings, not on the wall.
 px=hi-34 if upper else lo+18;py=float(top[px-lo])-2
 p=arc((px-6,py),(px-4,py-4),(px+2,py-7),(px+11,py-7))+arc((px+11,py-7),(px+15,py-9),(px+22,py-6),(px+23,py-1))+[(px+17,py+2),(px,py+3)]
 poly(d,p,skin[4]);ln(d,p[7:42],skin[6],2);ln(d,p[-3:],skin[2],2)
 for x in [lo,hi]:
  ln(d,[(x-3,y-3),(x-1,y-6),(x+2,y-4),(x+2,y+2)],oak[6],2)
def inplace_berths(d):
 for x,yy in [(137,102),(278,103)]:
  poly(d,[(x-3,yy+1),(x+2,yy-1),(x+3,210),(x-4,211)],oak[2]);ln(d,[(x-2,yy+2),(x-3,181)],oak[5],2)
  rec(d,(x-5,202,x+4,211),lag[2]);ln(d,[(x-4,202),(x+3,202)],lag[4])
 for y in [128,176]:sewn_bed(d,139,y,138,11 if y==128 else 9,y==128)
 for x in (203,217):
  ln(d,[(x-1,211),(x-1,185),(x+1,140),(x+2,134)],oak[1],3);ln(d,[(x,202),(x+1,146)],oak[5])
 for j,yy in enumerate((147,159,172,185,199)):
  ln(d,[(203,yy),(216,yy-1)],oak[2],3);ln(d,[(204,yy-1),(212+j%3,yy-2)],oak[6])
def interior(i):
 d=ImageDraw.Draw(i);rng=random.Random(603)
 # A luggage ledge and a pared-down work apron frame the open passage. Two worn elbow seams and a thick hem.
 ln(d,[(91,94),(111,88),(129,90)],oak[1],3);ln(d,[(95,93),(113,89)],oak[6])
 poly(d,[(102,92),(106,93),(108,101),(114,101),(117,90),(121,91),(119,108),(123,122),(126,150),(122,152),(119,149),(114,153),(109,150),(103,153),(98,149),(103,122)],aqua[2])
 poly(d,[(108,106),(114,108),(111,138),(106,149),(102,149)],aqua[4]);poly(d,[(117,111),(118,129),(123,149),(117,145),(114,130)],aqua[1]);ln(d,[(106,119),(114,120),(119,117)],aqua[5],1)
 inplace_berths(d)
 # Shared counter on the wall and two tin cups.
 poly(d,[(298,162),(319,160),(385,160),(396,163),(391,169),(300,170)],oak[3]);ln(d,[(299,162),(329,161),(379,161)],oak[7],2)
 for xx,direction in [(305,1),(382,-1)]:
  p=[(xx,167),(xx+direction*13,167),(xx+direction*3,181),(xx,184)]
  poly(d,p,oak[2]);ln(d,[p[1],p[2]],oak[4],2)
  ln(d,[(xx,166),(xx+1,210)],lag[1],6);ln(d,[(xx-1,171),(xx,207)],lag[4],1)
  ln(d,[(xx+2,169),(xx+2,191)],oak[4])
 for xx,yy in [(310,154),(326,155)]:
  d.arc((xx+4,yy-4,xx+12,yy+3),-68,125,fill=lag[4],width=2);poly(d,[(xx-3,yy-5),(xx+6,yy-5),(xx+5,yy+6),(xx,yy+7),(xx-2,yy+4)],lag[4]);ln(d,[(xx-2,yy-5),(xx+6,yy-5)],skin[6],1)
 # Cargo tin with a carefully watered marsh cutting; one soft pink bloom is caught in the window light.
 poly(d,[(356,145),(368,144),(370,148),(369,159),(365,161),(357,159)],aqua[2]);ln(d,[(357,145),(368,145)],skin[6],2);ln(d,[(358,147),(359,155)],aqua[5],2)
 ln(d,[(364,144),(363,139),(366,132),(363,128),(361,122),(357,116),(357,113)],aqua[3],2)
 for pts in [[(365,135),(369,133),(372,128),(369,129),(366,131)],[(364,139),(362,136),(356,134),(358,138)],[(361,123),(355,122),(351,118),(357,119)]]:poly(d,pts,aqua[5])
 for xx,yy,rx,ry,k in [(353,113,3,2,4),(356,112,3,3,5),(358,114,3,2,6),(355,115,2,2,5)]:ell(d,xx,yy,rx,ry,rose[k])
 d.point((356,113),fill=skin[8])
 # A cast iron lid, the family's work tickets beneath a stopper, and a stowed cloth bundle.
 poly(d,[(317,194),(339,190),(355,193),(356,209),(317,211)],oak[2]);ln(d,[(318,194),(339,191),(355,194)],oak[6],2)
 for x in [323,346]:ln(d,[(x,194),(x,209)],lag[3],3)
 for x,y in [(328,193),(334,193),(340,192)]:poly(d,[(x,y),(x+7,y-2),(x+9,y),(x+2,y+2)],skin[4])
 for x,y in [(146,207),(156,206),(259,206)]:
  poly(d,[(x-3,y-6),(x+2,y-7),(x+4,y-3),(x+10,y),(x+9,y+2),(x-4,y+2)],oak[1]);ln(d,[(x-3,y-6),(x+1,y-6)],oak[4])
 # Lapped boards and narrow pink reflection along a tread worn by both occupants.
 poly(d,[(49,210),(95,209),(150,210),(216,211),(302,209),(411,208),(414,213),(393,219),(83,222),(54,218)],oak[2])
 for xa,xb in [(58,120),(123,202),(207,282),(286,368),(370,402)]:
  y=211 if xa<284 else 210;ln(d,[(xa,y),(xa+9,y),(xb,y-1)],oak[5],2);ln(d,[(xa+3,y+4),(xb-8,y+3)],oak[3])
 return i


def mudpaint(im,pts,seed):
 m=maskpath(pts);big=vnoise(H,W,13,31,seed);small=vnoise(H,W,2,7,seed+21);grain=vnoise(H,W,2,30,seed+30)
 # Old flood lines and silt packets wrap around roots. Moss sticks to the moist outer face.
 yy=Y+3*np.sin(X/21)+4.7*np.sin(X/49)+10*(big-.5)
 val=2.2+1.8*(big-.5)+.85*(small-.5)+.5*(grain-.5)+.52*np.sin(yy/3.4)
 im.alpha_composite(fillmask(m,peat,val));d=ImageDraw.Draw(im)
def bankcoat(im):
 d=ImageDraw.Draw(im);r=random.Random(77)
 left=arc((-6,110),(8,114),(17,136),(25,141))+arc((25,141),(34,150),(39,167),(47,176))+arc((47,176),(55,195),(47,203),(59,212))+[(84,216),(105,227),(0,246),(-6,246)]
 right=arc((484,64),(466,77),(461,105),(451,121))+arc((451,121),(437,139),(438,160),(430,173))+arc((430,173),(422,192),(411,205),(393,212))+[(379,221),(415,233),(484,233)]
 roof=arc((9,180),(12,142),(41,105),(55,83))+arc((55,83),(84,45),(131,27),(166,32))+arc((166,32),(193,28),(214,39),(236,36))+arc((236,36),(212,49),(188,40),(167,44))+arc((167,44),(115,52),(91,55),(70,79))+arc((70,79),(44,112),(38,149),(34,173))
 mudpaint(im,left,155);mudpaint(im,right,156);mudpaint(im,roof,157)
 banks=[(left,60),(right,73),(roof,95)]
 # Moss clusters with an irregular settling face and a few hanging spears, never free-floating dots.
 for bank,count in banks:
  pts=bank[:115] if bank is not roof else bank[59:158]; rng=random.Random(count)
  for j in range(count):
   k=rng.randrange(len(pts));x,y=pts[k];w=rng.randint(2,7);ht=rng.randint(2,5);p=[(x-w,y+1),(x-w+2,y-ht+2),(x-2,y-ht),(x+1,y-ht+1),(x+4,y-ht+1),(x+w,y+2),(x+w-2,y+3),(x-3,y+3)]
   poly(d,p,lag[rng.choice([2,3,3,4,4])])
   if j%3==0:ln(d,p[1:4],lag[5],1)
   if j%7==0:poly(d,[(x,y+1),(x+3,y+2),(x+1,y+ht+3)],aqua[3])
 for pts,ws in [
  ([(4,172),(18,161),(27,141),(43,122),(51,96),(66,79),(80,63),(96,56),(125,48)],[13,12,9,8,7,6,5,3,1]),
  ([(15,170),(28,163),(47,159),(51,148),(54,136)],[8,6,3,2,1]),
  ([(474,124),(456,137),(446,154),(442,171),(430,186),(427,204),(404,215),(387,217)],[14,13,10,9,7,5,3,1]),
  ([(442,171),(431,177),(424,175),(416,182),(409,190)],[7,5,3,2,1]),
  ([(89,56),(116,48),(126,49),(143,43),(159,41),(175,42),(196,35)],[5,5,4,4,3,2,1])]:
  root(d,pts,ws,lag)
 for p in [arc((2,203),(20,191),(23,183),(43,170)),arc((426,193),(438,184),(446,169),(451,162)),arc((105,49),(133,42),(143,46),(153,42))]:
  ln(d,p,aqua[5],1)
 return im
def mirefront():
 i=Image.new('RGBA',(W,H));d=ImageDraw.Draw(i);rng=random.Random(59)
 top=np.interp(np.arange(W),[0,32,55,92,129,191,245,303,371,417,449,479],[199,205,215,227,235,238,240,233,224,213,190,175])+drift1(W,11,1.3,49)
 n=vnoise(H,W,7,23,371);f=vnoise(H,W,2,12,81);depth=Y-top
 tone=2.3+1.5*(n-.5)+.9*(f-.5)+.6*np.sin((depth+4*np.sin(X/30))/4)-.7*(depth>22)
 i.alpha_composite(fillmask(depth>=0,peat,tone));rng=random.Random(82)
 for j in range(54):
  xx=rng.randrange(W);yy=int(top[xx])+rng.randint(2,22);wid=rng.randint(2,13)
  if 105<xx<362 and j%2==0:continue
  p=[(xx-wid,yy),(xx-wid*.5,yy-2),(xx+1,yy-3),(xx+wid*.8,yy-1),(xx+wid,yy+1),(xx+1,yy+1)]
  poly(d,p,lag[2+rng.randrange(2)]);ln(d,p[1:3],lag[4],1)
 for xx,hh in [(14,22),(39,15),(408,13),(447,23),(473,27)]:
  yy=int(top[xx])+4
  for j in range(7):
   xo=rng.randrange(-5,6);tilt=rng.randrange(-14,11);h=rng.randrange(7,hh+1)
   poly(d,[(xx+xo-1,yy),(xx+xo-1+tilt*.45,yy-h*.7),(xx+xo+tilt,yy-h),(xx+xo+tilt*.6+1,yy-h*.5),(xx+xo+2,yy)],aqua[rng.choice([2,2,3,4])])
 # Handful of bracket fungi nested in a bark crack. Unequal tubes grow from the same soaked stem.
 for xx,sz in [(32,10),(44,7),(435,13),(448,6)]:
  yy=int(top[xx])+4;fungus(i,xx,yy,sz+8,sz,1 if xx<200 else -2,xx,.23)
 return i
def nice_sky():
 # Sky band boundaries are close enough in OKLab to read as reflected light in damp air.
 n=vnoise(H,W,23,65,663);m=vnoise(H,W,5,37,664)
 sky=cols((.452,.042,279),(.515,.050,291),(.575,.056,308),(.634,.059,324),(.692,.067,344),(.759,.070,8),(.817,.063,26),(.865,.048,47),(.90,.036,60))
 pp=[blend(sky[i],sky[i+1],j/4) for i in range(8) for j in range(4)]+[sky[-1]]
 z=3+Y*.118+12*np.exp(-((X-346)/183)**2-((Y-106)/91)**2)+1.55*(n-.5)+.27*m
 i=fillmask(np.ones((H,W),bool),pp,z);d=ImageDraw.Draw(i)
 # The waterline is visible from both openings. Each bank receives the actual bottom of its grove.
 for j,(ht,seeds) in enumerate([(105,[(8,44,19,4),(116,53,24,-5),(148,44,17,2),(194,82,31,2),(219,66,27,8),(268,42,19,-4),(302,61,26,3),(371,32,13,2),(416,50,20,3),(470,67,28,-8)]),(113,[(50,43,23,9),(152,65,33,-9),(204,50,20,2),(240,48,19,-4),(286,71,30,3),(322,30,16,2),(390,37,19,-3),(450,68,31,-6)])]):
  bank=ht+drift1(W,29,3.1,109+j)+drift1(W,7,.95,300+j)
  cs=blend(pp[25-j],lag[5],.085+.18*j)
  for x,h,w,t in seeds:
   base=round(bank[x])+3
   sheet=Image.new('RGBA',(W,H));fungus(sheet,x,base,h,w,t,x+j*7,.55)
   ar=np.asarray(sheet).copy();fog=.32 if x==322 else .75-.12*j;ar[:,:,:3]=np.rint(ar[:,:,:3]*(1-fog)+np.asarray(cs)*fog).astype('u1')
   i.alpha_composite(Image.fromarray(ar))
  terrain(d,[(x,y) for x,y in enumerate(bank)],cs)
  if j:
   for x in (28,121,185,232,306,325,336,341,364,398,404):
    y=round(bank[x])+1
    for a,b in ((-1,6),(2,5),(5,8)):
     poly(d,[(x-1,y),(x+a-2,y-b+3),(x+a,y-b),(x+a,y-b+3),(x+1,y)],cs)
 # Continuous mirror, compressed reflections with an irregular horizontal drift in the breeze.
 yy,xx=np.mgrid[:H,:W];wob=vnoise(H,W,1.4,21,989);surf=115
 water=yy>=surf
 refl=np.array(i)[np.clip(np.rint(surf-(yy-surf)*1.70).astype(int),0,H-1),np.clip(np.rint(xx+(wob-.5)*(3+.13*(yy-surf))).astype(int),0,W-1),:3]
 tone=np.clip(.13+.0052*(yy-surf)+.05*np.rint((wob-.5)*3),0,.85)
 reflected=(refl*(1-tone[...,None])+np.array(lag[4])*tone[...,None])
 arr=np.array(i);arr[water,:3]=np.rint(reflected[water]).astype('u1');i=Image.fromarray(arr);d=ImageDraw.Draw(i)
 rng=random.Random(170)
 for j in range(103):
  x=rng.randrange(0,W);y=rng.randrange(120,183);w=rng.randrange(3,19)
  color=blend(i.getpixel((x,y))[:3],pp[29] if j%3 else lag[4],rng.uniform(.15,.42))
  ln(d,[(x,y),(x+w,y)],color)
 for x,yy,w in [(315,120,17),(335,122,13),(352,121,11),(314,125,7),(348,125,6),(60,147,13),(68,149,14),(65,151,6)]:
  ln(d,[(x,yy),(x+w,yy)],blend(pp[28],lag[7],.22))
 # Broken glints appear exactly where a narrow patch of bright sky is reflected.
 for x,y,w in [(335,115,6),(343,115,17),(332,117,8),(338,118,10),(353,117,13),(343,120,11),(348,123,10),(59,142,9)]:
  ln(d,[(x,y),(x+w,y)],blend(pp[31],rose[6],.25))
 # Mud shoulders enclose the footpath running up to the threshold.
 for j,floor in enumerate([159,179,197]):
  pts=[(x,floor+drift) for x,drift in enumerate(drift1(W,15,4.4,967+j)+drift1(W,5,1.6,982+j))]
  c=blend(pp[23],lag[3],.38+j*.2);terrain(d,pts,c)
  for x in (20,54,58,62,81,84,86,95,147,244,281,292,334,449):
   y=pts[x][1]+1
   for t in range(4):
    a=rng.randrange(-7,8);h=rng.randrange(4,19)
    poly(d,[(x-2,y+1),(x+a*.45-1,y-h*.53),(x+a,y-h),(x+a*.67+1,y-h*.58),(x+1,y)],c)
  if j==2:
   for x,y,w in [(60,199,18),(68,202,12),(75,206,15)]:ln(d,[(x,y),(x+w,y-1)],blend(c,pp[23],.32))
 return i
def inplace_berths(d):
 # Real berth cheeks backed by the shell. Both mattresses are long enough for an adult to lie flat.
 rng=random.Random(665)
 for xx in [134,282]:
  p=arc((xx,104),(xx-2,136),(xx-1,177),(xx-2,210));ln(d,p,oak[1],7);ln(d,p[:30],oak[5],2)
  rec(d,(xx-5,204,xx+4,211),lag[1]);ln(d,[(xx-2,205),(xx+2,205)],lag[4])
 for upper,y,x0,x1 in [(True,138,133,283),(False,185,132,284)]:
  # Bent timber at the lip is high at the ends and rests in through-tenons on the post.
  xx=np.arange(x0,x1+1);u=(xx-x0)/(x1-x0);yt=y+1.5*np.sin(u*np.pi)-1.4*np.cos(u*np.pi*2)
  # Exposed stuffed ticking underside between the quilt and timber.
  prof=yt-7-1.3*np.sin(u*8+.2)-1.1*np.cos(u*17)
  poly(d,[(x0,yt[0]-1),(x0+3,prof[2]+1),*[(x,yy) for x,yy in zip(xx[4:-2],prof[4:-2])],(x1,yt[-1]-4),(x1,yt[-1]+1),*[(x,yy+3) for x,yy in zip(reversed(xx),reversed(yt))]],skin[3 if upper else 2])
  ln(d,[(int(x),float(yy+2)) for x,yy in zip(xx[7:-5],prof[7:-5])],skin[4 if upper else 3])
  # The pillow pushes up a gentle mound; the quilt falls in front of the frame with differing length.
  px=x1-31 if upper else x0+10;py=y-8
  p=arc((px-2,py+1),(px-3,py-3),(px+4,py-6),(px+11,py-7))+arc((px+11,py-7),(px+16,py-9),(px+21,py-6),(px+26,py-4))+[(px+26,py),(px+21,py+3),(px+8,py+3)]
  poly(d,p,skin[5 if upper else 4]);ln(d,p[9:46],skin[7 if upper else 5],2);ln(d,p[-3:],skin[3],2)
  front=yt+3;poly(d,[(x,f) for x,f in zip(xx,front)]+[(x,f+7) for x,f in zip(reversed(xx),reversed(front))],oak[2])
  ln(d,[(x,f+1) for x,f in zip(xx,front)],oak[5],2)
  for x in [x0+8,x1-9]:
   ovaly=int(yt[x-x0])+5;ell(d,x,ovaly,2,2,lag[1]);d.point((x,ovaly-1),fill=lag[5])
  a=x0+17 if upper else x0+42;b=x1-33 if upper else x1-7;xs=np.arange(a,b+1);t=(xs-a)/(b-a)
  # Folds spread from a point where the cover is trapped under a ticking-roll.
  tops=y-6-2.8*np.sin(t*math.pi)-1.1*np.sin(t*11);lens=8+7*np.sin(math.pi*t)**.8+3*np.sin(t*13+.6)
  if not upper:lens+=4+4*np.sin(t*math.pi*1.4+.7);tops+=2
  z=(Y-np.interp(X,xs,tops))/np.maximum(1,np.interp(X,xs,lens));u=(X-a)/(b-a)
  mask=(X>=a)&(X<=b)&(z>=0)&(z<=1)
  p0=rose if upper else [blend(skin[k],aqua[k],.74) for k in range(9)]
  p0=[blend(p0[k],p0[min(8,k+1)],j*.5) for k in range(9) for j in range(2)]
  fine=vnoise(H,W,4,11,551+int(upper))
  fold=np.zeros_like(z,dtype=float)
  for pivot,slant,amp,spread in ([(.18,-.09,2.2,.089),(.51,.08,1.1,.13),(.77,-.13,2.9,.078)] if upper else [(.12,.14,2.3,.105),(.43,-.07,1.7,.10),(.68,.10,2.1,.08),(.91,-.10,1.3,.09)]):
   t=(u-pivot-slant*z)/spread;fold+=amp*np.exp(-((t+.38)*1.4)**2)-1.25*amp*np.exp(-((t-.57)*1.24)**2)
  tt=9.3+fold+.58*(fine-.5)-2.05*z-1.9*(z>.88)+1.25*np.clip(u,0,1)
  rr=np.asarray(p0)[np.clip(np.rint(tt),0,17).astype(int)];d._image.paste(Image.fromarray(rr.astype('u1')),(0,0),Image.fromarray(mask.astype('u1')*255))
  for j in range(4,len(xs)-4,6):
   if j%4:ln(d,[(xs[j],tops[j]+lens[j]-2),(xs[j+2],tops[j+2]+lens[j+2]-2)],p0[10])
  # Turn the sheet back only at one end, with a little weight pulling its corner down.
  if upper:
   pp=[(b-12,y-7),(b-6,y-9),(b+1,y-7),(b+4,y-3),(b+2,y+2),(b-3,y),(b-7,y-3)]
   poly(d,pp,skin[5]);ln(d,pp[:3],skin[7],1)
 for x in (203,217):
  ln(d,[(x-1,211),(x-1,190),(x+1,148),(x+1,139)],lag[1],4);ln(d,[(x,203),(x+2,147)],lag[4],1)
  ln(d,[(x,145),(x+1,137),(x+4,136),(x+4,140)],lag[5],1)
 for j,yy in enumerate((150,163,176,189,201)):
  ln(d,[(203,yy),(216,yy-1)],oak[2],3);ln(d,[(204,yy-1),(213,yy-2)],oak[6])
def plated(im):
 d=ImageDraw.Draw(im);rng=random.Random(326)
 # Recessed seams in the aft bulkhead. The dry tide lines are short; shell plates do not have a brick grid.
 for (x,y,ww) in [(69,106,49),(120,68,63),(169,76,76),(225,65,46),(239,97,36),(287,145,21),(351,63,32),(378,177,21)]:
  p=arc((x,y),(x+ww*.22,y-2),(x+ww*.6,y+2),(x+ww,y+2));ln(d,p,oak[3]);ln(d,p[9:25],oak[5])
  for xx in (x+5,x+ww-4):
   ell(d,xx,y+3,1,2,oak[2]);d.point((xx,y+2),fill=oak[6])
 # The broken hull plate overlaps its neighbour, exposing mill scale and a rolled flange.
 p=arc((252,37),(275,35),(309,38),(331,42));ln(d,p,lag[2],6);ln(d,p[6:32],lag[5],2)
 for x,y in [(254,38),(270,37),(307,39),(323,41)]:ell(d,x,y,2,1,lag[1]);d.point((x,y-1),fill=lag[6])
def r1_earth(im):
 d=ImageDraw.Draw(im)
 p=arc((-3,209),(59,210),(92,224),(131,225))+arc((131,225),(214,226),(262,228),(328,224))+arc((328,224),(384,223),(422,198),(482,192))+[(W,H),(0,H)]
 mudpaint(im,p,77)
 for pts,ws in [
  ([(477,111),(452,97),(438,91),(423,73),(399,65),(380,53),(345,47)],[10,9,7,8,5,3,1]),
  ([(436,91),(424,85),(414,86),(403,81),(395,75)],[7,4,3,2,1])]:root(d,pts,ws,lag)
 rng=random.Random(29)
 for j in range(33):
  x=rng.randint(377,454);y=round(np.interp(x,[377,395,419,438,454],[53,62,76,89,97]))+rng.randint(-2,2);w=rng.randint(2,6)
  poly(d,[(x-w,y+2),(x-w+2,y-2),(x,y-3),(x+w,y-1),(x+w-1,y+3)],lag[rng.randint(2,4)])
def gentlethings(im):
 d=ImageDraw.Draw(im)
 # Enamel is chipped where lips touch the two cups. The upper and lower break of the handle remain visible.
 for x,y,w,h in [(311,153,11,11),(328,156,9,8)]:
  ell(d,x+5,y,4,4,lag[5]);ell(d,x+5,y,2,2,oak[4])
  pp=[(x-w*.52,y-h*.4),(x+w*.45,y-h*.4),(x+w*.48,y+2),(x+w*.24,y+h*.53),(x-w*.13,y+h*.6),(x-w*.42,y+h*.41)]
  poly(d,pp,lag[4]);poly(d,[pp[0],(x-1,y-h*.4),(x-1,y+3),(x-2,y+h*.48),pp[-1]],lag[6])
  ell(d,x,y-h*.4,w*.5,1.8,lag[2]);ln(d,[(x-w*.4,y-h*.4-1),(x-1,y-h*.4-2),(x+w*.27,y-h*.4-1)],skin[7])
  d.point((x-2,y+2),fill=skin[6])
 for y,w in [(147,12),(155,11),(159,9)]:ln(d,[(362-w/2,y),(364,y+1),(364+w/2,y)],aqua[5])
 ln(d,[(357,146),(357,154),(359,156)],skin[5]);ln(d,[(362,143),(363,140),(364,137)],aqua[6])
 # Close petals around an asymmetrical central bell. A lower petal makes a small shadow.
 for xx,yy,rx,ry,k in [(362,120,4,3,3),(361,118,3,3,5),(365,118,4,3,5),(368,120,2,3,6),(364,121,3,3,5),(362,119,2,2,7)]:
  ell(d,xx-8,yy-7,rx,ry,rose[k])
 d.point((355,111),fill=skin[8])
 # Four soft motes lie in a shallow oblique fan below the porthole. They all stay against the solid wall.
 for xx,yy in [(300,131),(287,138),(292,122),(310,130),(295,147),(269,147)]:
  ln(d,[(xx,yy),(xx+1,yy)],blend(oak[6],skin[6],.34))


def veil(d):
 # A rock weight ties the curtain out of the opening. Its top follows the ship's curved brace.
 p=arc((372,74),(376,72),(384,77),(392,81))+arc((392,81),(389,94),(385,102),(381,110))+arc((381,110),(380,117),(387,128),(388,134))+[(385,139),(381,136),(378,139),(377,135),(373,136)]+arc((373,136),(375,124),(377,117),(377,111))+arc((377,111),(373,96),(370,87),(372,74))
 poly(d,p,skin[3]);poly(d,[(373,77),(378,77),(379,82),(378,92),(380,108),(377,102),(374,92)],skin[7])
 poly(d,[(379,79),(383,81),(384,85),(382,97),(381,108),(379,103),(381,88)],skin[5])
 poly(d,[(386,81),(390,82),(387,93),(382,105),(383,99),(385,88)],rose[4])
 poly(d,[(378,115),(380,115),(379,124),(383,133),(380,135),(377,130)],skin[6]);ln(d,[(376,110),(381,108),(383,108)],aqua[2],2)
 ln(d,[(382,109),(385,110),(387,115),(390,114)],oak[6]);ln(d,[(371,73),(377,72),(387,77),(393,80)],lag[2],3)
 for xx,yy in [(373,73),(380,74),(388,77)]:ln(d,[(xx,yy),(xx+1,yy+4)],skin[5],1)
def trace_life(d):
 # The family portrait is bleached at the window edge. Both figures follow the same reflected light.
 rope=arc((171,81),(189,80),(214,86),(246,75));ln(d,rope,oak[1],2);ln(d,rope[6:24],oak[5])
 for x,y,w,h,paper in [(180,81,21,24,skin[4]),(210,82,21,17,oak[6]),(236,77,11,16,skin[4])]:
  q=[(x,y),(x+w,y-1),(x+w-1,y+h-2),(x+3,y+h),(x+2,y+h-1)]
  poly(d,[(a+1,b+2) for a,b in q],oak[2]);poly(d,q,paper);ln(d,q[:2],skin[5])
  ln(d,[(x+4,y-2),(x+5,y+2)],lag[2],2)
 # Scene inside the print: sleeve on shoulder, the second head one pixel lower.
 poly(d,[(183,86),(197,85),(197,100),(184,101)],oak[3]);ell(d,187,90,2,3,skin[6]);ell(d,193,92,2,2,skin[5])
 poly(d,[(184,94),(187,92),(190,95),(191,100),(184,100)],aqua[4]);poly(d,[(189,96),(193,94),(196,96),(197,99),(189,100)],rose[3]);ln(d,[(188,94),(190,94),(192,95)],skin[4])
 ln(d,[(214,95),(219,91),(222,86),(226,84)],aqua[3]);poly(d,[(217,93),(214,90),(214,87),(217,89),(219,90)],aqua[4]);poly(d,[(221,90),(222,87),(227,86),(226,88)],aqua[3])
 ln(d,[(239,85),(244,85)],oak[4]);ln(d,[(240,87),(243,87)],oak[4])
def stitching(d):
 # The upper cover is darned from the underside; diagonal stitches peter out where the old cotton is still sound.
 p=[(171,134),(184,133),(192,135),(192,141),(186,144),(178,142),(172,143)]
 poly(d,p,rose[4]);ln(d,p[:3],rose[6]);ln(d,p[3:6],rose[2])
 for xx in (173,177,183,187):ln(d,[(xx,135),(xx+1,137)],skin[6]);ln(d,[(xx+1,141),(xx+2,143)],rose[6])
 # Piping terminates at the mattress seam, with a tiny frayed tassel.
 ln(d,[(236,138),(240,135),(244,134),(247,132)],rose[6],1)
 ln(d,[(176,181),(188,180),(205,182),(216,182)],aqua[6],2)
 for p in [[(223,181),(226,185),(228,189),(226,193)],[(252,181),(254,183),(254,190)],[(265,180),(267,184),(267,187)]]:
  ln(d,p,aqua[3]);ln(d,[(x+1,y) for x,y in p[:3]],aqua[5])
 # Stowed lace-boot tips emerge under the bunk. The heels contact the wet planking.
 for x,y in [(152,210),(163,210)]:
  poly(d,[(x-4,y-2),(x-4,y-9),(x+2,y-11),(x+3,y-5),(x+8,y-3),(x+9,y),(x-2,y)],oak[2]);ln(d,[(x-3,y-9),(x+2,y-10)],oak[5]);ln(d,[(x+2,y-4),(x+6,y-3)],oak[4])
def mud_seams(im):
 d=ImageDraw.Draw(im)
 for p in [arc((59,220),(84,221),(91,223),(116,223)),arc((177,225),(192,224),(216,227),(230,226)),arc((282,226),(314,225),(323,224),(345,223))]:
  ln(d,p,lag[2],2);ln(d,p[10:29],lag[4])
 p=arc((143,225),(155,216),(165,222),(164,228))+arc((164,228),(165,231),(175,229),(181,227));ln(d,p,peat[1],4);ln(d,[(x,y-1) for x,y in p[3:20]],oak[4],2)
 for j in range(6,24,4):x,y=p[j];ln(d,[(x,y-1),(x+1,y+1)],peat[5])
def go_in(d):
 # The outside skin is pushed back into the jamb. Rain has polished the easy handhold.
 p=[(55,136),(60,129),(63,132),(61,160),(63,196),(61,209),(53,210),(54,186)]
 poly(d,p,lag[3]);ln(d,p[1:4],lag[6],1);ln(d,[(56,150),(59,146)],oak[6],2);ln(d,[(54,167),(59,162)],lag[1],2)
 ln(d,[(61,182),(64,182),(65,187),(61,187)],lag[5],2)
 poly(d,[(56,210),(79,209),(84,210),(82,212),(54,212)],oak[5])
 pp=[(79,211),(107,210),(112,211),(106,214),(78,214),(73,213)];poly(d,pp,lag[3]);ln(d,[(81,211),(104,211)],lag[5])
 for xx in (83,87,92,96,101):ln(d,[(xx,210),(xx-2,212)],oak[6])
def windowlight(im):
 # A single oblique reflection, projected only on the back bulkhead before fittings and furniture.
 arr=np.array(im);m=maskpath(inner)&(arr[:,:,3]>0)
 s=(X+1.67*Y-526)/math.sqrt(1+1.67**2);t=(347-X)
 field=np.exp(-(s/16)**4)*np.clip(t/13,0,1)*np.clip((138-t)/62,0,1)
 field+=np.exp(-((X-341)/56.)**2-((Y-114)/38.)**2)*.37
 wt=np.rint(np.clip(field,0,1)*6)/6
 for v in (1,2,3,4,5,6):
  sel=(wt==v/6)&m;arr[sel,:3]=np.round(arr[sel,:3]*(1-v*.022)+np.array(skin[7])*v*.022).astype('u1')
 return Image.fromarray(arr)
def floweragain(d):
 # A little carnation-coloured marsh flower, facing the berth. It sits just below the sill on the dark metal.
 p=arc((363,145),(362,139),(356,143),(350,145))+arc((350,145),(345,145),(342,143),(338,143));ln(d,p,aqua[2],2);ln(d,p[6:19],aqua[6],1)
 poly(d,[(355,143),(354,138),(349,137),(351,140)],aqua[5]);poly(d,[(348,142),(344,146),(340,147),(343,143)],aqua[4])
 for xx,yy,pts,k in [(340,126,[(-4,-1),(-2,-4),(0,-2),(1,-5),(4,-3),(3,0),(1,2)],4),(337,127,[(-5,-1),(-4,-4),(-2,-3),(-1,-4),(1,-2),(4,1),(1,3),(-2,2)],5),(342,129,[(-3,-3),(0,-3),(1,-5),(4,-4),(4,-1),(2,1),(-1,2)],6),(337,129,[(-4,-2),(-2,-1),(0,-3),(2,-1),(2,1),(0,2),(-2,1)],7)]:
  poly(d,[(xx+a-3,yy+b+15) for a,b in pts],rose[k])
 ln(d,[(335,140),(337,140),(338,142)],rose[7]);ln(d,[(334,142),(336,143)],skin[8])


def hardware(im):
 d=ImageDraw.Draw(im)
 # The thin inner liner curls round the dark air cavity. Only the leading third catches the marsh glow.
 for p in [arc((50,125),(60,82),(96,55),(132,52)),arc((270,44),(293,40),(315,45),(337,50)),arc((391,74),(407,84),(420,101),(425,114))]:
  ln(d,p,lag[2],3);ln(d,p[4:22],lag[5],1);ln(d,p[8:17],blend(lag[6],rose[5],.28),1)
 # A salvaged vessel's strapped shoulder keeps its lap joint after the surrounding steel has corroded.
 for x,y in [(251,38),(327,48)]:
  poly(d,[(x-6,y),(x-1,y-2),(x+4,y),(x+6,y+4),(x+10,y+9),(x+5,y+10),(x+1,y+6)],lag[2]);ln(d,[(x-1,y-2),(x+3,y),(x+7,y+7)],lag[5],2);ell(d,x+5,y+5,1,1,lag[1])
 # Long but interrupted damp rust deposits track the foot of three rivets instead of filling the entire hull.
 for x,y,n in [(172,64,10),(274,91,16),(397,154,17),(96,108,8)]:
  poly(d,[(x-1,y+1),(x+2,y+1),(x+2,y+n*.55),(x+1,y+n),(x,y+n+1)],blend(oak[4],copper[3],.30))
  ell(d,x,y,1.5,1.5,lag[2]);d.point((x+1,y-1),fill=lag[5])
 # A compressed clay shoulder under the protruding starboard root. It joins the bank instead of bridging sky.
 pp=arc((416,81),(434,88),(448,92),(465,90))+[(479,90),(479,127),(456,140),(445,131),(435,112)]
 mudpaint(im,pp,923)
 q=arc((421,83),(439,95),(451,98),(468,96));ln(d,q,lag[3],3);ln(d,q[12:31],lag[5],1)
def fittings(im):
 d=ImageDraw.Draw(im);rng=random.Random(935)
 # Lapped end-grain on three boards at the foot; sufficient length remains clean for Chen.
 for x,y,ww in [(91,216,47),(223,216,41),(284,214,53),(352,215,29)]:
  p=arc((x,y),(x+ww*.3,y+1),(x+ww*.7,y-2),(x+ww,y-1));ln(d,p,oak[3]);ln(d,p[17:30],oak[4])
 # Separately lit edge of the cargo crate, patched label and tin hasp.
 p=[(316,194),(318,191),(337,190),(355,191),(358,194),(355,197),(318,198)]
 poly(d,p,oak[4]);ln(d,p[1:4],oak[6]);poly(d,[(319,198),(355,196),(355,208),(344,208),(319,210)],oak[2])
 for x in [323,349]:
  ln(d,[(x,193),(x+1,197),(x+1,209)],lag[3],3);ln(d,[(x,194),(x+1,196)],lag[5])
 p=[(331,200),(340,199),(342,201),(340,205),(333,206),(331,204)]
 poly(d,p,skin[3]);ln(d,[(334,202),(338,201)],oak[3]);ln(d,[(338,195),(341,195),(342,198)],lag[6])
 # The counter is an uneven piece of hatch timber with a pegged edge.
 pp=arc((298,165),(321,166),(361,164),(394,164));ln(d,pp,oak[3],3);ln(d,pp[1:14],oak[6]);ln(d,pp[24:35],oak[5])
 for x in (306,381):ell(d,x,166,1.5,1.5,lag[1]);d.point((x,165),fill=oak[6])
 # The bloom cups are used every day. A little four-point hand-painted mark is still visible on one.
 ln(d,[(309,154),(311,154)],skin[6]);d.point((310,153),fill=skin[6])
 # Wear on the bedding and different lashings at the foot; a little blue stitching repairs the lower mattress.
 for (x,y,ox) in [(137,137,1),(281,138,-1),(135,185,1),(280,186,-1)]:
  for j in range(3):
   a=x+(j-1)*2;ln(d,[(a,y+4),(a+3*ox,y+1)],oak[4+j%2],1)
  ln(d,[(x-1,y+4),(x+2*ox,y+10),(x+4*ox,y+7)],lag[2])
 for x,y,ww in [(146,133,15),(257,132,12),(159,180,9)]:
  ln(d,[(x,y),(x+ww*.5,y-2),(x+ww,y-1)],skin[5]);ln(d,[(x+1,y+1),(x+ww*.45,y)],skin[4])
 # A pair of left-behind iron buttons sewn into the apron bib and a double hem tug to the left.
 ell(d,105,100,1,1,aqua[6]);ell(d,115,102,1,1,aqua[5]);poly(d,[(106,123),(119,122),(118,128),(111,130),(107,128)],aqua[3]);ln(d,[(106,123),(118,122)],aqua[5])
 ln(d,[(102,148),(106,150),(112,148),(117,149)],aqua[4])


def porthole(im):
 d=ImageDraw.Draw(im)
 def rim(x,y,rx,ry,a,b):
  return [(x+rx*math.cos(q),y+ry*math.sin(q)) for q in np.linspace(a,b,180)]
 ell(d,347,104,46,35,oak[2]);ell(d,347,103,45,34,lag[1]);ell(d,347,103,42,31,lag[3]);ell(d,347,103,39,29,oak[1])
 for rx,ry,a,b,c,n in [(43,32,3.4,5.3,lag[5],1),(41,30,.8,2.52,lag[4],2),(38,28,.25,3.27,lag[5],3),(37,27,1.6,2.72,skin[5],2),(37,27,2.12,2.74,skin[7],1),(44,34,.74,1.8,oak[1],1)]:
  ln(d,rim(347,103,rx,ry,a,b),c,n)
 ell(d,349,102,36,25,(0,0,0,0))
 for angle in [3.18,3.86,4.49,5.1,5.97,.58,1.34,2.14,2.63]:
  x=round(347+42*math.cos(angle));y=round(103+31*math.sin(angle))
  ell(d,x,y,1.6,1.6,lag[1]);d.point((x,y-1),fill=lag[5])
def laps(im):
 # The skin turns under the top flange and meets a recessed kickboard at the deck.
 arr=np.array(im);scope=maskpath(inner)&(arr[:,:,3]==255)
 edge=Image.fromarray((scope*255).astype('u1'));stone=np.array(edge.filter(ImageFilter.MinFilter(17)))>0
 near=np.array(edge.filter(ImageFilter.MinFilter(7)))>0
 for mask,t in [(scope&~stone,.18),(scope&~near,.29)]:
  arr[mask,:3]=np.rint(arr[mask,:3]*(1-t)+np.array(oak[0])*t).astype('u1')
 im.paste(Image.fromarray(arr));d=ImageDraw.Draw(im)
 for x,y in [(156,50),(290,48),(404,84)]:
  poly(d,[(x-5,y+2),(x+1,y),(x+6,y+2),(x+4,y+6),(x-2,y+12),(x-6,y+10)],lag[2])
  ln(d,[(x+3,y+2),(x-2,y+10)],lag[4]);ell(d,x,y+5,1,1,lag[1])
 for path in [arc((96,70),(139,47),(181,53),(222,51)),arc((224,51),(261,50),(299,43),(342,57)),arc((342,57),(369,65),(395,78),(405,93))]:
  ln(d,path,oak[2],3);ln(d,path[3:39],oak[4])
 p=arc((88,205),(155,201),(295,210),(401,202))
 ln(d,p,oak[1],6);ln(d,p,oak[3]);ln(d,p[29:40],oak[4])
def floor_feet(d):
 # Every foot hides a different length of the running-board seam. Loads press the wood into the damp sill.
 for x,w,bottom in [(132,7,211),(281,7,211),(306,5,210),(383,5,210)]:
  ell(d,x-3,bottom,w+4,1,oak[1])
  q=[(x-w+2,204),(x+w-2,204),(x+w-2,bottom-3),(x+w,bottom-2),(x+w,bottom),(x-w,bottom),(x-w,bottom-2),(x-w+2,bottom-4)]
  poly(d,q,lag[1]);ln(d,q[:2],lag[4]);ln(d,[(x-1,205),(x,208),(x+3,208)],lag[3])
  ln(d,[(x-w+1,bottom-1),(x+w-1,bottom-1)],lag[3]);d.point((x+2,205),fill=oak[6])
  if x==281:
   poly(d,[(272,210),(287,209),(288,211),(272,211)],oak[4]);ln(d,[(273,210),(283,209)],oak[6])
 ln(d,[(143,210),(150,210),(154,211),(170,211)],oak[1],2)
 for x in [151,162]:
  ln(d,[(x-2,208),(x,209),(x+6,209)],oak[4]);ln(d,[(x-2,204),(x+1,205)],oak[5]);ln(d,[(x-2,206),(x+1,207)],oak[4])
def mud_lips(i):
 d=ImageDraw.Draw(i)
 for x,y in [(32,209),(44,216),(433,202),(446,195)]:
  p=arc((x-8,y+1),(x-4,y-1),(x+3,y+2),(x+8,y+(2 if x<60 else -3)))
  ln(d,p,peat[2],4);ln(d,p[4:27],lag[3],2);ln(d,p[10:24],lag[5])
 for p in [arc((57,225),(83,223),(93,250),(146,244)),arc((311,245),(339,235),(358,249),(384,227))]:
  ln(d,p,peat[1],4);ln(d,[(x,y-1) for x,y in p[:31]],peat[3],2);ln(d,[(x,y-2) for x,y in p[13:24]],lag[4])
def worn_furnishings(d):
 # Bent pegs sit across the shoulders, so that the ties do not simply stop on the wall.
 for x,y in [(104,91),(119,90)]:
  ell(d,x,y-1,2,2,lag[1]);ln(d,[(x-1,y),(x-1,y+3),(x+1,y+4),(x+2,y+1)],aqua[5]);ln(d,[(x,y-2),(x+2,y-1)],skin[5])
 p=arc((101,142),(108,143),(107,149),(113,146))+arc((113,146),(118,143),(121,148),(124,147))
 ln(d,p,aqua[1],3);ln(d,p[6:51],aqua[4]);ln(d,p[52:74],aqua[3]);ln(d,[(114,128),(114,136),(117,143)],aqua[3],2)
 ln(d,[(102,138),(103,130),(105,124)],aqua[5])
 # Chiseled top ends fit into a common salvage iron tie, just under the forward edge of each bunk.
 for x,sign in [(134,1),(282,-1)]:
  p=[(x-4,108),(x-3,103),(x-1,101),(x+2,102),(x+3,104),(x+3,110)]
  poly(d,p,oak[2]);ln(d,p[1:4],oak[5]);ln(d,[(x+1,104),(x+1,114)],oak[4])
  poly(d,[(x-4,112),(x+5,110),(x+5,116),(x-4,118)],lag[1])
  for j in range(2):ln(d,[(x-4,113+2*j),(x+4,111+2*j)],lag[4-j])
  ln(d,[(x+4*sign,112),(x+8*sign,113),(x+9*sign,116)],lag[2],2)
  ell(d,x+8*sign,114,1,1,lag[1]);d.point((x+8*sign,113),fill=lag[5])
 p=arc((248,129),(255,134),(268,134),(276,129));ln(d,p,skin[3],2);ln(d,p[4:22],skin[5])
 p=arc((140,176),(144,182),(157,181),(166,178));ln(d,p,skin[2],2);ln(d,p[7:27],skin[4])
 for x,y,k in [(258,125,7),(264,124,6),(145,174,5)]:
  ln(d,[(x,y),(x+2,y+1),(x+3,y+3)],skin[k])
 # The frayed edge and dark return identify one thick worktop rather than a wall shelf.
 p=arc((297,162),(319,162),(363,160),(391,161))
 q=arc((391,166),(361,168),(313,166),(299,168))
 poly(d,p+[(394,162),(393,165)]+q+[(297,165)],oak[3])
 ln(d,p,oak[6],2);ln(d,p[4:15],skin[6]);ln(d,q,oak[1],2)
 ln(d,[(298,163),(301,164),(310,164),(315,163),(329,163)],oak[5]);ln(d,[(348,164),(376,163),(389,164)],oak[4])
 for xx in (305,382):
  ell(d,xx,165,1,1,lag[1]);d.point((xx,164),fill=oak[6])
 for x,half,y in [(311,5,160),(328,5,160),(363,7,160)]:
  ln(d,[(x-half-2,y+1),(x+half-1,y+1)],oak[2]);ln(d,[(x-half+2,y),(x+half-2,y)],lag[3])
 ln(d,[(309,149),(311,148),(313,149)],skin[7]);ln(d,[(307,151),(307,155),(309,157)],aqua[6]);ln(d,[(356,146),(362,145),(368,145)],skin[6]);ln(d,[(357,147),(359,147)],skin[7])
 ln(d,[(360,119),(362,122),(363,126)],aqua[5]);ln(d,[(364,137),(364,141)],aqua[4]);ln(d,[(356,114),(359,113),(360,111)],rose[6])
 p=arc((310,210),(317,208),(342,209),(358,209));ln(d,p,oak[1],3);ln(d,p[10:38],oak[3])
 for x in [322,350]:ln(d,[(x,207),(x,209),(x+3,209)],lag[2],2)
 # The leading edge of each post receives the same rose light as the wall and pillow seams.
 for x,y,ht in [(283,119,8),(282,149,15),(306,171,7),(383,170,6)]:
  ln(d,[(x,y),(x,y+ht-2),(x-1,y+ht)],blend(oak[5],skin[5],.45))
 p=arc((255,179),(260,178),(263,179),(266,181));ln(d,p,blend(skin[6],aqua[5],.54))
 ln(d,[(280,149),(280,154),(279,160)],oak[5]);ln(d,[(245,135),(250,135),(253,137)],skin[5])
def cabin_mk():
 im=windowlight(hullbody());laps(im);plated(im);hardware(im);interior(im);bankcoat(im);r1_earth(im);gentlethings(im);d=ImageDraw.Draw(im);go_in(d);veil(d);trace_life(d);stitching(d);floweragain(d);fittings(im);floor_feet(d);worn_furnishings(d);mud_seams(im)
 back=nice_sky();fore=mirefront();fd=ImageDraw.Draw(fore);ln(fd,[(4,192),(5,194),(7,198),(9,202)],aqua[3]);mud_lips(fore)
 return {'back':back,'main':im,'front':fore}

def mk():return cabin_mk()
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
 # Geometry and its approved route diagram stay with the original design.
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

