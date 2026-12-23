"""《云》锈红峡谷 · 风筛天阶。左侧低斜阳，锈红／赭／奶沙沉积岩，风筛沿收窄的谷槽逆挂。
远到近为天、背风台地、远筛、石翅、断崖、主帆与七段晾台、近岸。
--design 原生布局，--thumbs 两档草稿，--stage final 七层全图，--check 检查透明层和风格。
"""
from pathlib import Path
import math,sys,random,json,argparse
from functools import lru_cache
from math import sin,cos,pi
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,'/Users/jiamulin/Desktop/程序programs/AI Oscar')
import oscarkit
from oscarkit.palette import from_lch,oklab_to_srgb,to_lab
from oscarkit.checks import check_image,report
import canyon_art as C
R=Path(__file__).resolve().parents[1];OUT=R/'art/canyon_windstairs';P=OUT/'_preview';D=OUT/'_design';W,H=2520,986
S={'sky':0,'ridge':.06,'far':.18,'midfar':.38,'mid':.62,'main':1,'front':1.4}
N={'low':[73,847],'entry':[200,823],'load':[500,783],'well':[840,779],'cloth':[1156,710],'step':[1310,661],'foot':[1500,610],'fork':[1710,510],'rack':[1875,414],'startdry':[2048,350],'case':[2250,275],'vat':[2350,258],'rim':[2478,212],'winch':[1500,448],'seam':[1630,360],'peg':[1710,360],'upper':[2048,230],'packing':[2250,230]}
L=[]
def path(a,b,k='walk',via=()):L.append(dict(a=a,b=b,kind=k,points=[N[a],*via,N[b]]))
path('low','entry',via=[[134,846],[173,825]]);path('entry','load',via=[[284,822],[374,806],[440,783]]);path('load','well',via=[[615,783],[682,799],[760,791]])
path('well','cloth',via=[[888,779],[960,758],[1030,751],[1082,730]]);path('cloth','step',via=[[1192,710],[1235,690],[1281,677]])
path('step','foot',via=[[1341,656],[1407,627],[1472,610]]);path('foot','fork',via=[[1528,610],[1578,581],[1612,559],[1665,551],[1683,522]])
path('fork','rack',via=[[1742,505],[1794,475],[1812,448],[1854,436]]);path('rack','startdry',via=[[1910,414],[1967,379],[1995,370],[2019,350]]);path('startdry','case',via=[[2083,350],[2150,316],[2198,310],[2230,281]])
path('case','vat',via=[[2282,275],[2318,258]]);path('vat','rim',via=[[2384,258],[2420,234],[2455,227]])
path('foot','winch','ladder');path('winch','seam','stairs',[[1530,448],[1580,392],[1597,392]]);path('seam','peg','platform');path('peg','fork','ladder')
path('startdry','upper','ladder');path('upper','packing','platform');path('packing','case','ladder')
def xy(x):return np.round(x).astype(int)
def pp(d,ps,c):d.polygon([(round(x),round(y)) for x,y in ps],fill=c)
def line(d,ps,c,w=1):d.line([(round(x),round(y)) for x,y in ps],fill=c,width=w,joint='curve')
def box(d,x,y,u,v,c):d.rectangle((round(min(x,u)),round(min(y,v)),round(max(x,u)),round(max(y,v))),fill=c)
def circ(d,x,y,rx,ry,c):d.ellipse((round(x-rx),round(y-ry),round(x+rx),round(y+ry)),fill=c)
def cam(xy):return tuple(max(0,min(w-v,i-e)) for i,e,w,v in zip(xy,[200,203],[W,H],[480,270]))
VIEWS={k:(cam(N[n]),N[n]) for k,n in [('0','entry'),('300','load'),('640','well'),('筛脚','foot'),('上锚','seam'),('晾床','startdry'),('验色','vat')]}
def wjson():return dict(size=[W,H],spawn='low',effects=[dict(kind='sifting',p=[1365,605],size=[28,65]),dict(kind='sifting',p=[1890,391],size=[14,22])],nodes=N,paths=L,doors=[dict(at='rim',to='canyon_foldshore',entry='crest'),dict(at='low',to='canyon_foldshore',entry='sluice'),dict(at='vat',to='canyon_colorhouse',entry='kiln')],layers=[dict(name=k,speed=[s,s]) for k,s in S.items()],cameras={k:[*p,list(n)] for k,(p,n) in VIEWS.items()})
def fcurve(a,b,c,d,n=31):return [tuple((1-t)**3*a[i]+3*(1-t)**2*t*b[i]+3*(1-t)*t*t*c[i]+t**3*d[i] for i in [0,1]) for t in np.linspace(0,1,n)]
GROUND=[]
for e in L[:12]:GROUND+=e['points'][:-1]
GROUND=[[0,851],*GROUND,N['rim'],[2519,210]]
def gy(x):return float(np.interp(x,[p[0] for p in GROUND],[p[1] for p in GROUND]))
def sketch():
 im=Image.new('RGB',(W,H),'#f1d0ae');d=ImageDraw.Draw(im);pp(d,GROUND+[(W,H),(0,H)],'#a65d59')
 for a,b,c,h in [(335,683,635,100),(1063,1725,370,270),(1762,2090,297,123)]:
  top=fcurve((a,c),(a+75,c+h*.52),(b-110,c+h*.63),(b,c-64));q=fcurve((a,c),(a+120,c+h),(b-130,c+h*1.1),(b,c-64));pp(d,top+q[::-1],'#9c6775')
 for x,y,w,h in [(804,779,38,29),(1600,552,119,44),(2258,275,162,96)]:box(d,x,y-h,x+w,y,'#6a5e68')
 for e in L:line(d,e['points'],'#fff4b5',5)
 for n in ('low','rim','vat'):x,y=N[n];circ(d,x,y,7,7,'#605164')
 im.save(D/'布局.png');(OUT/'walk.json').write_text(json.dumps(wjson(),ensure_ascii=False,indent=2)+'\n')
PAL=C.Pal('bright');Rust=PAL.fam['rust'];O=PAL.fam['ochre'];Sand=PAL.fam['cream'];Pl=PAL.fam['plum']
def thumbs():
 for key in ['mid','bright']:
  p=C.Pal(key);im=Image.new('RGB',(480,270),p.bg(156));d=ImageDraw.Draw(im)
  pp(d,[(0,134),(66,102),(97,103),(117,128),(201,120),(245,101),(272,101),(301,127),(389,91),(457,92),(479,103),(479,270),(0,270)],p.fam['ochre'][3])
  pp(d,[(0,191),(126,188),(218,205),(314,184),(400,171),(479,146),(479,270),(0,270)],p.fam['rust'][1])
  top=fcurve((21,29),(128,98),(350,125),(462,1));bottom=fcurve((21,29),(140,166),(345,184),(462,1));pp(d,top+bottom[::-1],p.fam['plum'][2])
  for t in [.24,.43,.68,.84]:
   i=round(t*30);line(d,[top[i],bottom[i]],p.fam['ochre'][2],3)
  image,_=C.chen_sprite(7);sp=Image.fromarray(image);im.paste(sp,(172,147),sp);im.save(P/'thumbs'/f'thumb_{key}.png')
if __name__=='__main__' and '--design' in sys.argv:sketch();sys.exit()
if __name__=='__main__' and '--thumbs' in sys.argv:thumbs();sys.exit()
def ramp(l0,l1,c,h,dh,n):
 return [tuple(from_lch(l0+(l1-l0)*t,c*(.73+.27*sin(pi*t*.64)),h+dh*t)) for t in np.linspace(0,1,n)]
Cl=ramp(.29,.86,.102,339,76,12);Hem=ramp(.29,.76,.077,343,72,10);Wire=ramp(.26,.74,.039,285,87,9);Water=ramp(.40,.84,.058,216,-28,8);Sage=ramp(.34,.67,.047,98,30,7)
def blank(k):s=S[k];return Image.new('RGBA',(math.ceil(480+(W-480)*s),math.ceil(270+(H-270)*s)))
def bar(d,a,b,w,p=Wire,l=3):
 dx=b[0]-a[0];dy=b[1]-a[1];le=math.hypot(dx,dy) or 1;u=dy*w/(2*le);v=-dx*w/(2*le)
 if v>0 or (v==0 and u>0):u,v=-u,-v
 def side(h):return [(x+h*u,y+h*v) for x,y in [a,b]]
 pp(d,side(1)+side(-1)[::-1],p[l-1]);pp(d,side(.84)+side(-.59)[::-1],p[l]);pp(d,side(1)+side(.60)[::-1],p[min(len(p)-1,l+2)])
def bolt(d,x,y,r=2):
 circ(d,x,y,r+1,r+1,Wire[1]);circ(d,x-1,y-1,r,r,Wire[4]);line(d,[(x-r,y-1),(x,y-2)],Wire[6])
def reel(d,x,y,r):
 for z,k in [(1,1),(.9,6),(.72,3),(.55,2),(.28,5)]:circ(d,x,y,r*z,r*z,Wire[k])
 for j in range(5):
  t=2*pi*j/5+.22;line(d,[(x+.29*r*cos(t),y+.29*r*sin(t)),(x+.75*r*cos(t+.12),y+.75*r*sin(t+.12))],Wire[4],2)
def rope(d,a,b,sag,col=Wire[3],w=2):
 x,y=a;u,v=b;q=fcurve(a,(x+(u-x)*.31,y+(v-y)*.33+sag),(x+(u-x)*.67,y+(v-y)*.67+sag),b)
 line(d,q,col,w)
def palette_mix(pal,target,t):return [C.mixc(c,target,t) for c in pal]
def plate_rock(im,x,base,w,h,seed,fog=0):
 # The slot walls weather into tilted fins, rotated in the bedding rather than turned toward the viewer.
 rng=random.Random(seed);rw=max(18,round(w));rh=max(16,round(h));yy,xx=np.mgrid[:rh,:rw]
 row=np.arange(rh);u=row/rh;shift=w*(.14*(1-u)+.036*np.sin(u*9+seed)+.018*np.sin(u*27))
 left=w*(.12+.18*(1-u)**2)-shift*.15;right=w*(.82-.18*(1-u)**2)+shift*.43
 for a,sgn in [(left,1),(right,-1)]:
  a+=sgn*(np.sin(row*.041+seed)*w*.029+np.sin(row*.105+seed)*w*.013)*(1-.53*u)
 top=rh*.055+rh*.036*np.sin(xx[0]*.034+seed)+rh*.027*np.cos(xx[0]*.057+seed)+np.abs(xx[0]-rw*.45)*.13
 mask=(xx>=left[:,None])&(xx<=right[:,None])&(yy>=top[None,:]);mask[-1]=mask[-2]
 strati=C.Strata(seed,top=-30,bottom=rh+30,scale=max(.72,min(1.42,w/200)),wobble=2.4)
 arr=C.render(mask,strati,seed%960,0,PAL,seed,detail=1,alcoves=3 if w>95 else 1)
 if fog>0:
  z=arr[:,:,3]>0;target=np.array(PAL.haze);arr[z,:3]=np.round(arr[z,:3]*(1-fog)+target*fog).astype('uint8')
 im.alpha_composite(Image.fromarray(arr),(round(x-w/2),round(base-h+1)))
def sheets(im,xl,yl,xr,yr,weight,seed,scale=1,faded=0):
 # One physical sheet. Panel edges converge on their attachment; holes are removed from this layer.
 span=xr-xl;r=random.Random(seed);height=abs(yr-yl)+weight*1.04+15
 loc=Image.new('RGBA',(math.ceil(span+10),math.ceil(height)));d=ImageDraw.Draw(loc);yoff=min(yl,yr)-4
 y1=yl-yoff;y2=yr-yoff
 def uv(u,v):
  bell=(sin(pi*np.clip(u,0,1)))**.73
  top=y1+(y2-y1)*u+weight*(.26+.035*sin(4*u+seed))*bell
  bot=y1+(y2-y1)*u+weight*(.92+.047*sin(8*u+seed)+.016*sin(31*u))*bell
  return (4+span*u+(v*(1-v))*span*.012*sin(2*pi*u+seed),top+(bot-top)*v)
 pal=palette_mix(Cl,PAL.haze,faded) if faded else Cl
 hd=palette_mix(Hem,PAL.haze,faded) if faded else Hem
 cols=150 if span>400 else 75;rows=45 if scale>.5 else 18
 ug=np.linspace(0,1,cols+1);vg=np.linspace(0,1,rows+1);U,V=np.meshgrid(ug,vg);bell=np.sin(pi*U)**.73
 top=y1+(y2-y1)*U+weight*(.26+.035*np.sin(4*U+seed))*bell
 bottom=y1+(y2-y1)*U+weight*(.92+.047*np.sin(8*U+seed)+.016*np.sin(31*U))*bell
 XX=4+span*U+(V*(1-V))*span*.012*np.sin(2*pi*U+seed);YY=top+(bottom-top)*V
 cuts=np.array([0,.12,.29,.44,.61,.81,1.]);phases=np.array([.5,-.3,.7,-.8,.2,-.4])
 for i in range(cols):
  u=(i+.5)/cols;bay=np.searchsorted(cuts,u)-1;within=(u-cuts[bay])/(cuts[bay+1]-cuts[bay]);a=phases[bay];bend=sin(pi*u)
  for j in range(rows):
   v=(j+.5)/rows
   fold=sin(pi*2*(within+.19*v+.13*sin(pi*v+u*3)+.08*sin(4*u+seed)))
   wrinkle=.35*cos(2*pi*(within*2.1+v*.65))
   tone=5.85+.88*(1-v)-1.53*v**2+.44*a-.67*u+fold*(1.02+.44*(1-v))+wrinkle+.21*sin(12*v+a*2+u*3)
   if bay in (1,4):tone+=.45
   idx=int(np.clip(round(tone),2,10))
   ps=[(XX[j,i],YY[j,i]),(XX[j,i+1],YY[j,i+1]),(XX[j+1,i+1],YY[j+1,i+1]),(XX[j+1,i],YY[j+1,i])];pp(d,ps,pal[idx])
 # Sewn double felled seams, then lifted translucent folds on the light side.
 for u in cuts[1:-1]:
  q=[uv(u+.004*sin(v*pi),v) for v in np.linspace(.015,.985,22)]
  line(d,q,hd[4],max(1,round(scale*2)));line(d,[(a-1,b) for a,b in q],hd[7])
 for j in range(max(2,round(span/118))):
  u=r.uniform(.08,.9);v=r.uniform(.24,.64);uw=r.uniform(.016,.052);vh=r.uniform(.12,.27)
  if span<175:continue
  q=[uv(u,v),uv(u+uw*.75,v-.035),uv(u+uw,v+.12),uv(u+uw*.80,v+vh),uv(u+.002,v+vh-.012)]
  pp(d,q,pal[r.choice([4,7])]);line(d,q[:3],hd[7],1)
 # Retain the lifted lighter hemming on irregular parts of the lower edge.
 for j in range(2,11):
  if j in (4,8):continue
  us=np.linspace(j/13,min(1,(j+.85)/13),17);q=[uv(u,.977) for u in us]
  pp(d,q+[uv(u,.997) for u in us[::-1]],hd[6])
 # Long rips between warp threads are actual transparent holes exposing the sky / farther rock.
 for j,u in enumerate([.19,.39,.395,.64,.78,.84]):
  if scale<.6 and j not in (1,4):continue
  v=.17+.13*((j+1)%4);le=(.07+.05*(j%3));q=[uv(u,v),uv(u+.009,v+le*.42),uv(u+.018,v+le*.6),uv(u+.027,v+le),uv(u+.011,v+le*.82)]
  pp(d,q,(0,0,0,0));line(d,q[1:4],pal[8])
 # Windward torn fringe stops distinctly short of each fixed ring.
 for j in range(11 if scale>.5 else 3):
  u=r.uniform(.27,.88);a,b=uv(u,.985);le=r.uniform(2,11)*scale
  line(d,[(a,b),(a+le*.15,b+le*.45),(a+le*.55,b+le)],hd[4 if j%2 else 5])
 sew(d,uv,pal,hd,seed,span,scale)
 im.alpha_composite(loc,(round(xl-4),round(yoff)))
 return uv
def ridge_line(im,rng,avg,ampl,color):
 w,h=im.size;x=-7;q=[]
 while x<w+35:
  u=rng.randrange(15,70);y=avg+ampl*(.72*sin(x*.011)+.33*sin(x*.035));q.extend([(x,y),(x+u*.24,y-rng.randrange(1,7)),(x+u*.72,y-rng.randrange(1,8))]);x+=u
 q.append((w+1,avg));pp(ImageDraw.Draw(im),q+[(w+1,h+1),(-5,h+1)],color)
def bg():
 ls={k:blank(k) for k in S};ls['sky']=Image.fromarray(C.sky(PAL).a)
 for i,k in enumerate(['ridge','far','midfar','mid']):
  im=ls[k];w,h=im.size;r=random.Random(212+i)
  # Texture heights Track the camera's vertical speed. Deep canyon remains warm and sunlit.
  ybase=round(h*(.77 if k!='mid' else .91));fog=[.85,.70,.58,.44][i]
  ridge_line(im,r,ybase+8,16+4*i,C.mixc(Rust[2],PAL.haze,fog))
  for j in range(max(4,round(w/(139+27*i)))):
   x=j*(142+30*i)+r.randint(-35,32);bh=r.randint(25+10*i,59+32*i);wid=r.randint(78+8*i,154+24*i)
   plate_rock(im,x,ybase+29+round(13*sin(x*.011)),wid,bh,227+i*40+j,fog)
  if k=='far':
   d=ImageDraw.Draw(im); c=C.mixc(Pl[3],PAL.haze,.58);y0=205
   for a,b in [((101,271),(100,174)),((241,273),(240,146))]:line(d,[a,b],c,3)
   sheets(im,100,173,240,145,64,631,.32,.53)
 return ls
def soil(im):
 # Strata rise toward the wind stair in visible, pinching ribbons; eroded pockets interrupt the contact.
 ww,hh=im.size;xx=np.arange(ww);g=np.interp(xx,[p[0] for p in GROUND],[p[1] for p in GROUND]);d=ImageDraw.Draw(im);q=[(x,g[x]) for x in range(0,ww,2)]+[(ww,g[-1])]
 pp(d,q+[(ww,hh),(0,hh)],Pl[1]);rng=random.Random(117)
 top=g.copy();lo=0;fam=[PAL.sand,Rust,O,Pl,Rust,Pl,Rust,O,Pl]
 while lo<hh-min(g)+40:
  pal=fam[lo%9] if lo==0 else fam[rng.randrange(1,9)];th=rng.randrange(7,29) if lo else 8
  dep=th+th*.32*np.sin(xx*.017+lo*.06)+np.maximum(0,4*np.sin(xx*.065+lo))
  z=top+dep
  # Continuous sediment bands pinch out in long lenses rather than stopping at tile boundaries.
  u=np.arange(0,ww,2);u=np.r_[u,ww-1];idx=2 if lo%5 else 3
  pp(d,[(x,top[x]) for x in u]+[(x,z[x]) for x in u[::-1]],pal[idx])
  for a in range(-170,ww,175):
   x=a+rng.randrange(18,86);le=rng.randrange(85,220);u=np.arange(max(x,0),min(ww,x+le),2)
   if len(u)<3:continue
   wave=np.sin(np.pi*(u-x)/le)**1.36;mid=top[u]+dep[u]*(.31+.13*np.sin(u*.014+lo));half=dep[u]*wave*rng.uniform(.11,.29)
   pp(d,list(zip(u,mid-half))+list(zip(u[::-1],(mid+half)[::-1])),pal[max(0,idx+(-1 if rng.random()<.65 else 1))])
  for j in range(ww//23):
   x=rng.randint(0,ww-25);le=rng.randint(7,34);u=np.arange(x,min(ww,x+le));v=rng.uniform(.08,.68);c=pal[int(rng.choice([1,3]))]
   pp(d,[(a,top[a]+dep[a]*v-.3) for a in u[::3]]+[(a,top[a]+dep[a]*v+(1-v)*1.8*sin((a-x)/le*pi)) for a in u[::3][::-1]],c)
  top=z;lo+=th
def rock_support(im,x,ground,wt,ht,seed):
 plate_rock(im,x,ground+7,wt,ht,seed)
 d=ImageDraw.Draw(im);r=random.Random(seed)
 for j in range(4):
  a=x+r.randint(-round(wt*.32),round(wt*.31));y=ground+2;w=r.randint(8,17);pp(d,[(a-w,y),(a-w*.35,y-4),(a+3,y-6),(a+w,y-1)],Rust[r.randrange(2,5)])
def mast(d,x,top,base,lean):
 bar(d,(x+lean,base),(x,top),8,Wire,3);bar(d,(x+lean-9,base),(x+lean-2,base-41),5,Hem,3);bar(d,(x+lean+15,base),(x+lean+1,base-32),5)
 for j in range(3):bar(d,(x-5,top+5+j*5),(x+5,top+4+j*5),2,Hem,4)
 reel(d,x,top+2,6)
def board(d,ps):
 for a,b in zip(ps,ps[1:]):
  bar(d,a,b,6,Hem,3)
  if b[0]-a[0]>40:
   for i in range(12,int(b[0]-a[0]),27):
    y=a[1]+(b[1]-a[1])*i/(b[0]-a[0]);line(d,[(a[0]+i,y-2),(a[0]+i+2,y)],Hem[6])
def ladd(d,pts):
 (x,y),(xx,yy)=pts;a,b=sorted((y,yy))
 for s in (-6,6):bar(d,(x+s,a-2),(x+s,b+1),3,Hem,3)
 for z in range(a+3,b,9):line(d,[(x-5,z),(x+6,z)],Hem[2],3);line(d,[(x-4,z-1),(x+4,z-1)],Hem[6])
def pole(d,x,y,h):
 bar(d,(x-4,y),(x,y-h),6,Hem,3);bolt(d,x,y-h,1)
def crate(d,x,y,w,h,seed):
 rng=random.Random(seed);pp(d,[(x,y),(x-1,y-h+4),(x+4,y-h),(x+w-3,y-h-1),(x+w,y-h+2),(x+w-2,y)],Hem[4]);pp(d,[(x+4,y-h+2),(x+w-4,y-h+1),(x+w-6,y-h+6),(x+2,y-h+7)],Hem[7])
 for u in (x+7,x+w-8):box(d,u,y-h+2,u+2,y-1,Wire[3])
 if w>32:line(d,[(x+10,y-5),(x+w-8,y-h+7)],Hem[6],2)
def funnel(d,x,y,w,h):
 p=[(x-w//2,y-h),(x+w//2,y-h-2),(x+w//2-8,y-h*.52),(x+5,y-6),(x+3,y),(x-4,y),(x-9,y-h*.31)]
 pp(d,p,Hem[4]);pp(d,[p[0],(x,y-h+3),(x-1,y-h*.36),p[-1]],Hem[6]);line(d,p[:2],O[3],2)
 for a in [-w*.32,w*.36]:bar(d,(x+a,y-h*.64),(x+a-2,y+5),4,Wire,3)
def waterhut(d,x,y,w,h):
 pp(d,[(x,y),(x+1,y-h*.62),(x+w*.17,y-h),(x+w*.81,y-h),(x+w,y-h*.72),(x+w-2,y)],Sand[2])
 pp(d,[(x+6,y),(x+6,y-h*.56),(x+w*.2,y-h*.84),(x+w*.74,y-h*.87),(x+w-6,y-h*.68),(x+w-7,y)],Wire[2])
 box(d,x+7,y-8,x+w-7,y-3,Hem[2]);circ(d,x+w*.55,y-10,4,2,Water[3]);line(d,[(x+w*.56,y-11),(x+w*.64,y-19)],Wire[6])
def proofhouse(d,x,y):
 # A private washroom perched on the lip, separated from the workers by its own clear cistern.
 pp(d,[(x-5,y),(x,y-71),(x+23,y-95),(x+111,y-89),(x+151,y-69),(x+152,y)],Sand[1])
 pp(d,[(x+2,y-69),(x+23,y-89),(x+107,y-84),(x+139,y-67),(x+139,y-59),(x+23,y-67)],Sand[4])
 box(d,x+9,y-61,x+138,y-4,Pl[3])
 for j in range(4):
  u=x+15+j*22;pp(d,[(u,y-57),(u+17,y-58),(u+17,y-23),(u+1,y-23)],Water[4 if j%2==0 else 3]);pp(d,[(u+2,y-56),(u+13,y-56),(u+6,y-44),(u+2,y-40)],Water[6])
 box(d,x+96,y-55,x+128,y,Wire[2]);pp(d,[(x+98,y-50),(x+103,y-55),(x+111,y-55),(x+108,y-3),(x+98,y-2)],Hem[5])
 line(d,[(x+94,y-56),(x+127,y-57),(x+131,y-52)],Sand[3],3)
 for j in range(3):box(d,x+10+j*29,y-18,x+32+j*29,y-13,Hem[3])
 for u in (x+49,x+82):bar(d,(u,y-86),(u,y-113),4,Wire,3)
 pp(d,[(x+37,y-114),(x+89,y-114),(x+86,y-91),(x+77,y-86),(x+53,y-87),(x+42,y-94)],Wire[4]);pp(d,[(x+40,y-113),(x+87,y-113),(x+84,y-109),(x+43,y-109)],Water[6]);bar(d,(x+84,y-97),(x+143,y-97),4)
 bar(d,(x+143,y-97),(x+143,y-36),3);line(d,[(x+145,y-36),(x+145,y-30)],Water[5])
def foliage(d,x,y,r,seed):
 rng=random.Random(seed)
 for j in range(max(5,round(r*.65))):
  le=r*rng.uniform(.38,1);u=rng.uniform(-.95,.95);p=[(x,y),(x+u*le*.36,y-le*.50),(x+u*le,y-le*(.85-.48*abs(u)))]
  line(d,p,Sage[rng.randrange(1,4)],max(1,round(le/10)));pp(d,[(p[1][0]-1,p[1][1]),p[2],(p[1][0]+1,p[1][1]+2)],Sage[5])
def reefed(d):
 # The first installation is furled at the western anchor. A taut broken outline leaves the true far sieve visible.
 rope(d,(335,638),(683,574),12,Wire[4],2)
 for i in range(5):
  x=336+i*10;y=634+i*4
  pp(d,[(x,y),(x+7,y+3),(x+16,y+15),(x+11,y+26),(x+7,y+24),(x+2,y+13)],Cl[5+i%3])
  line(d,[(x+2,y+3),(x+8,y+10),(x+12,y+19)],Cl[8],2)
 rope(d,(335,640),(391,672),13,Hem[3],3);bar(d,(388,667),(386,701),3,Hem,4)
def worksite(im):
 d=ImageDraw.Draw(im)
 for x,y,ww,h,seed in [(345,gy(345),98,184,410),(684,gy(684),119,186,422),(1063,gy(1063),167,329,426),(1725,gy(1725),180,163,433),(1771,gy(1771),94,150,441),(2085,gy(2085),150,99,448)]:
  rock_support(im,x,y,ww,h,seed)
 for x,t,l in [(335,635,-8),(683,571,5),(1063,370,-15),(1725,306,9),(1762,297,-8),(2090,233,-4)]:
  b=gy(x)+2;mast(d,x,t,b,l);rope(d,(x,t+5),(x-44 if l<0 else x+44,b-2),18,Hem[3],2)
 reefed(d);sheets(im,1063,370,1725,306,272,61,1.0);sheets(im,1762,297,2090,233,133,90,.70)
 for x,y,w,h in [(558,gy(558),47,36),(981,gy(981),49,44),(1342,gy(1342),94,57),(1800,gy(1800),61,35)]:funnel(d,x,y-2,w,h)
 for x,y in [(799,778),(697,796)]:waterhut(d,x,int(y),38 if x>700 else 27,29 if x>700 else 18)
 # return aperture inside lowest cliff shoulder
 x,y=N['low'];pp(d,[(x-32,y),(x-28,y-37),(x-17,y-50),(x+12,y-49),(x+29,y-36),(x+30,y)],Pl[2]);pp(d,[(x-24,y),(x-21,y-33),(x-12,y-43),(x+9,y-43),(x+22,y-33),(x+22,y)],Wire[2]);bar(d,(x-19,y-37),(x-21,y-1),4,Hem,4)
 for x in (1598,1637,1672):bar(d,(x,gy(x)),(x+2,543),6,Hem,4)
 bar(d,(1596,544),(1705,543),8);rope(d,(1599,521),(1691,518),12,Hem[4]);reel(d,1669,530,10)
 # Tiered drying beds, from wet streaks to cracked slabs; cross the lower alignment beyond the cloth edge.
 for i,(x,wd) in enumerate([(1864,53),(1920,65),(1986,52),(2083,67),(2150,52)]):
  y=round(gy(x+wd/2))-3;box(d,x,y-8,x+wd,y-2,Hem[3]);pp(d,[(x+3,y-9),(x+wd-5,y-11),(x+wd,y-7),(x+4,y-5)],Rust[2+i%3]);bar(d,(x+3,y),(x+6,gy(x+6)),4,Hem,3)
  if i>1:
   for j in range(3):line(d,[(x+6+j*13,y-8),(x+10+j*13,y-9),(x+13+j*13,y-7)],Rust[0])
 for x,y,w,h in [(2179,230,35,17),(2206,230,40,25),(2189,213,35,14),(2262,273,41,24)]:crate(d,x,y,w,h,x)
 proofhouse(d,2246,259)
 for e in L[12:]:
  if e['kind']=='ladder':ladd(d,e['points'])
  else:board(d,e['points'])
 for x,y in [(1489,448),(1722,361),(2058,230),(2243,230)]:bar(d,(x-11,y+20),(x+9,y+2),4)
 for x in [149,259,527,962,1069,1304,1764,2011,2420]:foliage(d,x,gy(x)+2,12+x%13,x)
 # Rim gate, wrapped marker and guide rail, at the high physical connection.
 x,y=N['rim'];pole(d,x-11,y,36);pole(d,x+13,y,48);rope(d,(x-11,y-27),(x+13,y-35),5,Hem[4],2)
def fore(im):
 d=ImageDraw.Draw(im);w,h=im.size
 # Narrow near shoulders connect to bottom of the layer. They frame the approach without crossing the upper route.
 for x,y,ww in [(0,h-121,126),(612,h-74,148),(1030,h-97,92),(1744,h-55,154),(w-24,h-114,139)]:
  pp(d,[(x-ww,h),(x-ww*.77,y+13),(x-ww*.32,y+8),(x-ww*.04,y-12),(x+ww*.17,y-14),(x+ww*.48,y+2),(x+ww*.75,y+15),(x+ww,h)],PAL.front[1])
  pp(d,[(x-ww*.77,y+13),(x-ww*.32,y+8),(x-ww*.04,y-12),(x+ww*.17,y-14),(x+ww*.08,y),(x-ww*.25,y+10)],PAL.front[3]);foliage(d,x+9,y+1,9+x%12,x)
def build():
 ls=bg();main=ls['main'];worksite(main);soilmain=blank('main');soil(soilmain)
 # Equipment is grounded behind the actual sand crest.
 main.alpha_composite(soilmain);fore(ls['front']);r1(ls);r2(ls);door_marks(ls);return ls
def mender(d,x,y,s=1,pose=0):
 # scarf, bent knees, work apron. The long arms reach toward either the scraper or the ration ladle.
 sg=-1 if pose==1 else 1
 def q(ps):return [(x+a*sg*s,y+b*s) for a,b in ps]
 pp(d,q([(-8,-14),(-3,-21),(4,-20),(5,-11),(2,-5),(6,-2),(5,0),(-1,0),(-2,-9),(-5,-7),(-8,0),(-12,0)]),Wire[2])
 pp(d,q([(-8,-28),(-2,-33),(5,-32),(9,-23),(4,-16),(-10,-13),(-6,-23)]),Hem[3]);pp(d,q([(-6,-28),(-2,-31),(4,-30),(3,-24),(-3,-22),(-6,-16),(-8,-16)]),Hem[5])
 pp(d,q([(-3,-37),(1,-41),(7,-38),(8,-33),(5,-31),(0,-32)]),Cl[6])
 pp(d,q([(-6,-37),(-3,-42),(2,-44),(8,-42),(8,-39),(13,-37),(8,-36),(0,-37),(-4,-34),(-9,-30)]),Wire[4])
 line(d,q([(-4,-40),(2,-42),(7,-41)]),Sand[4],2)
 line(d,q([(4,-27),(10,-22),(17,-26)]),Wire[2],max(2,round(4*s)))
 if pose==1:line(d,q([(14,-14),(19,-30),(25,-35)]),Wire[5],2)
 else:line(d,q([(15,-25),(18,-19),(24,-18)]),Hem[5],2)
def sew(d,uv,pal,hd,seed,span,scale):
 if scale<.56:return
 r=random.Random(seed+991);a=scale
 # Rip stop webbing follows fabric deflection. Openwork repair panels reveal sky under the remaining warp.
 # Veins of slack cloth narrow into each selvage. The light lies only on its windward edge.
 for i in range(9 if span>400 else 5):
  u0=r.uniform(.03,.91);v0=r.uniform(.06,.32);v1=r.uniform(.62,.98);dr=r.uniform(-.024,.033)
  ub=lambda t:u0+dr*t+.013*sin(t*pi*(1.4+i%3)+i*.7)
  pts=[uv(ub(t),v0+(v1-v0)*t) for t in np.linspace(0,1,14)]
  n=[uv(ub(t)+.0028*sin(pi*t),v0+(v1-v0)*t) for t in np.linspace(0,1,14)]
  pp(d,pts+n[::-1],pal[4+i%2]);line(d,n[3:9],pal[7])
 repairs=[(.24,.27,.079,.24),(.72,.46,.044,.31),(.52,.70,.036,.12)] if span>400 else [(.385,.41,.058,.34),(.785,.68,.028,.13)]
 for z,(u,v,du,dv) in enumerate(repairs):
  q=[uv(u,v),uv(u+du*.63,v-.05),uv(u+du,v+.04),uv(u+du*.94,v+dv*.64),uv(u+du*.71,v+dv),uv(u+.003,v+dv-.026),uv(u-.004,v+dv*.45)]
  pp(d,q,(0,0,0,0));line(d,q[1:4],hd[3],max(1,round(scale*2)));line(d,q[4:]+q[:2],pal[8])
  for ii in range(1,9):
   t=ii/9;uu=u+du*(.06+t*.82);line(d,[uv(uu,v+(abs(t-.5)-.42)*.09),uv(uu-.003,v+dv*.42),uv(uu+.001,v+dv*(.90+.06*sin(ii)))],hd[6 if ii%3 else 4])
  for ii in [1,2,4,5]:
   vv=v+dv*ii/6;line(d,[uv(u+.001,vv),uv(u+du*.46,vv+.024),uv(u+du*.94,vv-.019)],hd[5])
 for u in (.125,.286,.443,.609,.808):
  for v in np.linspace(.18,.83,6):
   if r.random()<.45:continue
   line(d,[uv(u-.002,v),uv(u+.002,v+.014)],hd[8])
 for j in range(13 if span>400 else 5):
  u=r.uniform(.14,.90);du=r.uniform(.024,.094);vv=r.uniform(.87,.95)
  p=[uv(t,vv+.012*sin(t*24+seed)) for t in np.linspace(u,min(.98,u+du),12)]
  pp(d,p+[uv(t,.995) for t in np.linspace(min(.98,u+du),u,12)],pal[4 if j%3 else 3])
 # Dust is trapped behind the hem where the folds turn, it rises on the light side of each ridge.
 for j in range(round(span*.21)):
  u=r.uniform(.08,.94);v=r.uniform(.52,.98);du=r.uniform(.001,.014);dr=r.uniform(.005,.026)
  if sin(29*u+seed*.3+v*3)<.15:continue
  pp(d,[uv(u,v),uv(u+du*.37,v-dr),uv(u+du,v-dr*.21),uv(u+du*.55,v+.007)],pal[6+r.randrange(3)])
 for a0,b in [(.08,.20),(.51,.65),(.78,.93)]:
  q=[uv(t,.02) for t in np.linspace(a0,b,24)];lncol=hd[8];line(d,q,lncol,1)
def r1(ls):
 # Ground the visible remote anchor poles with a separate, sun-bleached outcrop.
 d=ImageDraw.Draw(ls['far']);y0=147;hi=ls['far'].height;col=C.mixc(Rust[3],PAL.haze,.71)
 for x,yt in [(100,248),(240,247)]:
  pp(d,[(x-34,hi),(x-25,yt+16),(x-18,yt+4),(x+9,yt),(x+20,yt+5),(x+31,yt+35),(x+40,hi)],col)
 under=blank('main');rock_support(under,66,852,161,93,821)
 d=ImageDraw.Draw(under)
 for x,y,w in [(1653,548,104),(1880,409,59),(1944,386,67),(2020,351,50),(2117,325,63),(2174,310,59),(2304,260,155)]:
  b=round(gy(x))+18;pp(d,[(x-w//2,y-8),(x+w*.5,y-7),(x+w*.54,b),(x+w*.22,b+8),(x-w*.54,b+5)],Rust[1])
  pp(d,[(x-w*.49,y-4),(x+w*.21,y-6),(x+w*.14,b-4),(x-w*.44,b)],O[2])
 under.alpha_composite(ls['main']);ls['main']=under;d=ImageDraw.Draw(under)
 # A spout at the public water shelter is chained; workers fill one measure.
 bar(d,(799,768),(818,746),4);rope(d,(809,759),(824,763),5,Wire[3]);circ(d,818,767,4,2,Water[5]);circ(d,818,766,3,1,Wire[6])
 mender(d,782,round(gy(782)),.77,0);rope(d,(800,round(gy(782))-18),(818,766),4,Hem[4],2)
 # Deep shadowed throat of the access cut with striped remnants from the shipping sled.
 for u,h in [(55,29),(61,35),(68,34)]:bar(d,(u,844),(u+1,844-h),3,Hem,3)
 for u in (53,83):bolt(d,u,803,2)
 bar(d,(47,843),(88,843),5);rope(d,(43,818),(62,806),4,Hem[4],2)
 # Loose screening frame: lower tray, peg-supported roller, scraper and a pigment apron.
 box(d,1629,521,1689,529,Hem[4]);pp(d,[(1629,522),(1644,516),(1685,519),(1687,522),(1660,527)],O[3])
 for j in range(9):bar(d,(1632+j*6,522),(1636+j*6,527),2,Hem,5)
 bar(d,(1669,540),(1669,526),5);reel(d,1668,529,9)
 pole(d,1601,round(gy(1601)),37);rope(d,(1600,round(gy(1601))-32),(1640,523),8,Hem[4],2)
 mender(d,1609,round(gy(1609)),.71,1)
 # The upper sewing platform carries a tackle block, a doubled fall and a roll of spare seine.
 pole(d,1664,360,42);bar(d,(1644,324),(1674,319),5,Hem,5);rope(d,(1648,325),(1725,308),17,Wire[4],2)
 reel(d,1667,325,7);rope(d,(1665,328),(1657,351),2,Hem[4],2)
 for x,y,r in [(1684,354,5),(1690,354,4),(1688,346,4)]:circ(d,x,y,r,r,Cl[4]);circ(d,x,y,r-2,r-2,Cl[7]);circ(d,x+1,y,1,1,Wire[2])
 # A tilted tray is hairline cracked into scales, another is still smooth wet paste.
 for x,yl,w in [(1923,round(gy(1950))-12,49),(2088,round(gy(2116))-12,52),(2152,round(gy(2174))-13,45)]:
  for i in range(4):
   a=x+i*(w/4);pp(d,[(a,yl+4),(a+1,yl+1),(a+w*.15,yl-1),(a+w*.22,yl+1),(a+w*.16,yl+4)],Cl[6+i%3])
 # Angled sample racks visible through the fenestration, water line and brass drain.
 for j in range(4):
  x=2262+j*22;y=225-j%3*3;box(d,x,y,x+14,y+6,Wire[4]);pp(d,[(x+1,y),(x+2,y-2),(x+6,y-4),(x+8,y-1),(x+10,y-5),(x+13,y)],Cl[5+j%3])
 for y in (153,160):line(d,[(2288,y),(2303,y+2),(2321,y),(2331,y)],Wire[4],2)
 bar(d,(2389,166),(2389,225),3,Wire,4);circ(d,2389,217,4,4,Wire[5]);line(d,[(2386,217),(2392,217)],Sand[2])

def labels8(image):
 mask=np.asarray(image.getchannel('A'))>0
 arr=np.zeros_like(mask,'int32');parent={};nn=0;prev=[]
 def find(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 for yy,row in enumerate(mask):
  bands=np.where(np.diff(np.r_[False,row,False]))[0].reshape(-1,2);now=[];j=0
  for a,b in bands:
   while j<len(prev) and prev[j][1]<a:j+=1
   ids=[];k=j
   while k<len(prev) and prev[k][0]<=b:ids.append(find(prev[k][2]));k+=1
   if ids:
    ii=min(ids)
    for i in ids:parent[i]=ii
   else:nn+=1;ii=nn;parent[nn]=nn
   arr[yy,a:b]=ii;now.append((a,b,ii))
  prev=now
 tab=np.array([0]+[find(i) for i in range(1,nn+1)]);arr=tab[arr];boundary=set(np.unique(np.r_[arr[0],arr[-1],arr[:,0],arr[:,-1]]));vals,cnt=np.unique(arr,return_counts=True)
 return arr,[(i,int(c)) for i,c in zip(vals,cnt) if i not in boundary and i!=0]

def r2(ls):
 # Upper organ fins and a visible cut between their sloping strata establish the height of the upper stations.
 im=ls['midfar'];under=blank('midfar')
 for a,b,c,h,sd in [(767,442,138,234,337),(849,441,111,269,341),(920,433,120,190,345),(1115,425,198,168,349)]:
  plate_rock(under,a,b,c,h,sd,.60)
 under.alpha_composite(im);ls['midfar']=under
 d=ImageDraw.Draw(ls['main'])
 # Near-foot scours and offset polyhedral footings embed the anchors in the same slope as the walk.
 for x,l,span in [(335,-8,61),(683,5,83),(1063,-15,110),(1725,9,65),(1762,-8,67),(2090,-4,47)]:
  y=gy(x+l);q=[(x+l-10,y+1),(x+l+6,y+.3)]
  for t in (.28,.55,.82,1):q.append((x+l+span*t,gy(x+l+span*t)+1+3*sin(pi*t)))
  pp(d,q+[(x+span*.64,gy(x+span*.64)+8),(x+span*.29,gy(x+span*.29)+6),(x,gy(x)+4)],Rust[1])
  u=x+l;pp(d,[(u-12,y-.5),(u-9,y-6),(u+1,y-8),(u+11,y-4),(u+14,y),(u+4,y+2)],O[2])
  line(d,[(u-10,y-4),(u-1,y-7),(u+5,y-6)],Sand[2])
 # Pigment crust at the hopper ends, a worn graduation and stiff braces that transfer load to the soil.
 for x,w,h in [(558,47,36),(981,49,44),(1342,94,57),(1800,61,35)]:
  y=gy(x)-2
  pp(d,[(x-w*.36,y-h*.84),(x-w*.22,y-h*.94),(x-w*.04,y-h*.97),(x+w*.22,y-h*.91),(x+w*.29,y-h*.86),(x+w*.03,y-h*.82)],Cl[6])
  for i,t in enumerate([.27,.39,.53]):line(d,[(x-1,y-h*t),(x+3+i,y-h*t-1)],Hem[7])
  bar(d,(x-w*.33,y-h*.44),(x+w*.25,gy(x+w*.25)+1),3,Hem,3)
  for z in (x-w*.28,x+w*.35):
   yb=gy(z);pp(d,[(z-4,yb),(z-2,yb-3),(z+3,yb-4),(z+6,yb)],O[2])
 # A handle and spigot touch the ration tin. Leave the walk open between Chen and the crouched queue.
 bar(d,(810,759),(809,770),2,Wire,5);bar(d,(810,769),(817,769),2,Wire,5)
 for x,y in [(796,765),(800,765),(804,765)]:line(d,[(x,y),(x-1,y+3)],Sand[3])
 # Pawl hanging against the wheel at the upper anchorage, return chain tightened below it.
 for j in range(7):
  t=2*pi*j/7;pp(d,[(1667+6*cos(t),325+6*sin(t)),(1667+9*cos(t+.1),325+9*sin(t+.1)),(1667+7*cos(t+.42),325+7*sin(t+.42))],Wire[3])
 bar(d,(1677,324),(1671,330),3,Hem,5);bar(d,(1678,323),(1681,317),3,Wire,4)
 rope(d,(1679,321),(1695,350),7,Hem[4],2);bolt(d,1680,320,1)
 # Saw-horse feet under each mattress are scribed to the local slope rather than a horizontal baseline.
 for i,(x,w) in enumerate([(1864,53),(1920,65),(1986,52),(2083,67),(2150,52)]):
  y=round(gy(x+w/2))-9
  for l in (.08,.69,.91):
   a=x+w*l;b=gy(a);bar(d,(a,y+1),(a+2,b+2),4,Hem,4)
   if b>y+5:bar(d,(a-4,b-2),(a+3,y+1),2)
  a=x+3;b=x+w*.69
  if gy(a)>y+7:bar(d,(a,gy(a)-2),(b,y+2),3,Hem,3)
  if i<2:
   pp(d,[(x+5,y-1),(x+w*.23,y-4),(x+w*.64,y-4),(x+w*.76,y-3),(x+w*.42,y),(x+w*.11,y+1)],Cl[5]);line(d,[(x+8,y-2),(x+w*.29,y-3),(x+w*.36,y-3)],Cl[8])
  else:
   for j in range(4):
    u=x+4+j*(w-8)/4;pp(d,[(u,y-1),(u+4,y-4),(u+8,y-5),(u+12,y-3),(u+9,y-1)],Cl[6+j%3])
 # Sealed jars, washbasin, and overflowing bright water belong to the sample house only.
 for j,(x,y,h,w,col) in enumerate([(2264,224,12,6,Cl[7]),(2273,224,16,5,Rust[2]),(2286,221,13,8,Cl[4]),(2298,221,9,6,O[2])]):
  pp(d,[(x,y),(x-1,y-h+4),(x+2,y-h+2),(x+2,y-h),(x+w-2,y-h),(x+w-2,y-h+3),(x+w,y-h+5),(x+w-1,y)],col);line(d,[(x+2,y-h),(x+w-2,y-h)],Wire[3]);line(d,[(x,y-h+6),(x,y-2)],Water[5])
 pp(d,[(2311,222),(2333,221),(2328,229),(2315,229)],Wire[3]);line(d,[(2313,222),(2325,221),(2332,222)],Water[6],2)
 bar(d,(2324,217),(2324,206),2,Wire,5);bar(d,(2324,205),(2332,205),2,Wire,5);line(d,[(2332,206),(2331,218)],Water[5])
 x,y=N['rim']
 for u in (x-11,x+13):
  z=gy(u);bar(d,(u-4,y-3),(u-4,z+2),5,Hem,3);pp(d,[(u-9,z),(u-6,z-4),(u+1,z-5),(u+5,z-1),(u+7,z+1)],Rust[2])
 # Avoid isolated chips from plate highlights on the sub-pixel lip. Larger parts must have a visible connection.
 for k in ['ridge','far','midfar','mid','main','front']:
  arr,un=labels8(ls[k]);a=np.asarray(ls[k]).copy()
  for ii,count in un:
   yy,xx=np.where(arr==ii)
   if count>155:raise ValueError(('detached body',k,count,[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]))
   a[arr==ii]=0
  ls[k]=Image.fromarray(a)
def door_marks(ls):
 d=ImageDraw.Draw(ls['main'])
 # Low: worn sliding bar across the service door, twin sockets and a release loop at the free end.
 x,y=N['low']
 pp(d,[(x-24,y-23),(x+16,y-26),(x+19,y-23),(x+16,y-19),(x-23,y-17)],Hem[3])
 line(d,[(x-22,y-23),(x+14,y-25),(x+16,y-24)],Sand[3],2)
 for a in (x-18,x+9):
  pp(d,[(a-2,y-26),(a+2,y-26),(a+3,y-18),(a-1,y-17)],Wire[3]);line(d,[(a-1,y-25),(a+1,y-25)],Wire[7])
 line(d,[(x+16,y-21),(x+19,y-19),(x+18,y-16),(x+15,y-16),(x+14,y-19)],Hem[7])
 # High: three turns round the post hold a tightly bound knot. The two short tails blow to the left.
 x,y=N['rim'];u=x+11;v=y-31
 for j in range(3):
  line(d,[(u-3,v-5+j*3),(u+3,v-7+j*3),(u+6,v-5+j*3)],Cl[3],3)
  line(d,[(u-3,v-6+j*3),(u+2,v-7+j*3)],Cl[9],1)
 pp(d,[(u-3,v-3),(u+1,v-2),(u+3,v+2),(u,v+5),(u-4,v+2)],Cl[7])
 line(d,[(u-2,v+1),(u-7,v+6),(u-14,v+6),(u-17,v+10)],Cl[5],3)
 line(d,[(u,v+4),(u-2,v+8),(u-6,v+12),(u-5,v+16)],Hem[3],3)
 for a,b in [(-18,11),(-6,17)]:
  for j in range(3):line(d,[(u+a+3,v+b-2),(u+a+2-j,v+b),(u+a-2-j,v+b+2+j%2)],Cl[7+j%2])
 # The export office uses paired fired standards: their clipped corners and ochre seal are the kiln door's marks.
 x,y=N['vat'];u=x-17;v=y-33
 # Hung off the lintel between the basin and the opening. The lower stamp tilts away from its mate.
 line(d,[(u-8,v-9),(u-5,v-15),(u-3,v-14),(u+1,v-9)],Wire[3],2);bolt(d,u-5,v-15,1)
 pp(d,[(u-11,v-6),(u+5,v-8),(u+9,v-4),(u+8,v+10),(u-9,v+12)],Wire[2])
 pp(d,[(u-13,v-10),(u+2,v-11),(u+7,v-7),(u+6,v+6),(u-12,v+8)],Cl[4])
 line(d,[(u-12,v-9),(u+2,v-10),(u+6,v-7)],Sand[4],2);line(d,[(u-10,v+5),(u+4,v+3)],Cl[7])
 pp(d,[(u-9,v-2),(u-6,v-7),(u,v-6),(u+3,v-2),(u-1,v+3),(u-7,v+2)],O[4])
 line(d,[(u-6,v-1),(u-3,v-5),(u,v-1)],Rust[1],2)

def checks(ls):
 for k,s in S.items():
  im=ls[k];assert im.size==blank(k).size,(k,im.size);print(k,im.size)
  if k=='sky':assert im.getchannel('A').getextrema()==(255,255)
  else:
   _,blocks=labels8(im);print(k,'8 连通悬空',len(blocks));assert not blocks
 for k,v in VIEWS.items():
  vals=check_image(np.array(frame(ls,v)),school='block_room');print(report(vals,k));assert not any(t['level']=='FAIL' for t in vals)
 print('各可走边端点、三门、地面与两条登梯路')
 seen={next(iter(N))}
 for _ in N:
  for e in L:
   assert e['points'][0]==N[e['a']] and e['points'][-1]==N[e['b']]
   if {e['a'],e['b']} & seen:seen.update((e['a'],e['b']))
 assert seen==set(N)
 for src in GROUND[1:-1]:assert abs(gy(src[0])-src[1])<.001
 print('节点数',len(seen),'边数',len(L),'高差',N['low'][1]-N['rim'][1])

def frame(ls,v):
 (x,y),(fx,fy)=v;im=Image.new('RGBA',(480,270))
 for k,s in S.items():
  if k=='front':sp,_=C.chen_sprite(7);im.alpha_composite(Image.fromarray(sp),(fx-x-28,fy-y-56))
  a,b=round(x*s),round(y*s);im.alpha_composite(ls[k].crop((a,b,a+480,b+270)))
 return im
def stage(ls,label):
 if label=='final':
  for k,v in ls.items():v.save(OUT/(k+'.png'))
 for k,v in VIEWS.items():
  im=frame(ls,v)
  if label=='final':
   im.save(P/f'final_cam_{k}.png')
   if k=='0':im.resize((1920,1080),Image.Resampling.NEAREST).save(P/'final_1920.png')
  else:im.resize((1920,1080),Image.Resampling.NEAREST).save(P/'selfcheck'/f'{label}_cam_{k}.png')
 if label=='final':
  r=Image.new('RGBA',(W,H),Sand[3]);r.alpha_composite(ls['main']);d=ImageDraw.Draw(r)
  for e in L:line(d,e['points'],(221,239,200) if e['kind']!='ladder' else (214,230,237),5)
  for n in ('low','rim','vat','seam'):x,y=N[n];circ(d,x,y,7,7,(61,104,98))
  r.resize((1260,493),Image.Resampling.NEAREST).save(P/'路线.png')
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--stage',default='final');ap.add_argument('--check',action='store_true');p=ap.parse_args();ls=build()
 if p.check:checks(ls)
 else:stage(ls,p.stage)
