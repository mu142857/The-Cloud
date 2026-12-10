"""冰脉城·初照台。AI Oscar .venv/bin/python -B tools/snow_solarium_art.py --design / --thumbs / --preview。
很亮档，左上灯光，丁香冰、茶金灯、暗青铜。正侧面水园与肋拱剧院各有自己的轮廓。
从远及近：洞顶雾、冰脊、矿灯与旧城、玻璃园及后池、垂花林和近池、可行走的初照台与影厅、湿叶。
"""
from pathlib import Path
import math,sys,json,random,shutil,argparse
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0,'/Users/jiamulin/Desktop/程序programs/AI Oscar')
import oscarkit
from oscarkit.palette import srgb_to_oklab,oklab_to_srgb
BASE=Path(__file__).resolve().parents[1];OUT=BASE/'art'/'snow_solarium';PRE=OUT/'_preview';DES=OUT/'_design'
W,H=3480,1160; S={'sky':0,'ridge':.06,'far':.18,'midfar':.38,'mid':.62,'main':1.,'front':1.4}
N=dict(garden=(108,913),sun=(432,930),water=(748,885),skates=(999,787),rink=(1224,787),square=(1527,691),lampfoot=(1662,653),hand=(1883,493),theatre=(2226,373),foyer=(2430,350),look=(2650,278),terrace=(2756,268),inside=(2992,993),stalls=(3140,973),stage=(3348,935),wing=(3408,931))
seq=list(N)[:12];inter=list(N)[12:];N['lantern']=(1710,451)
via={'garden':[(178,915),(255,926),(337,932)],'sun':[(510,930),(636,917)],'water':[(811,870),(914,817)],'rink':[(1286,780),(1362,752),(1463,704)],'square':[(1576,685)],'lampfoot':[(1709,624),(1770,568)],'hand':[(1956,466),(2036,439),(2120,401)],'theatre':[(2293,365),(2360,352)],'foyer':[(2502,340),(2566,307)],'stalls':[(3204,968),(3272,945)]}
PTH=[dict(a=a,b=b,kind='walk',points=[N[a],*via.get(a,[]),N[b]]) for ss in (seq,inter) for a,b in zip(ss,ss[1:])]
PTH.append(dict(a='hand',b='lantern',kind='walk',points=[N['hand'],(1865,470),(1835,453),(1790,449),N['lantern']]))
land=[(0,915)]+[p for e in PTH[:11] for p in e['points'][:-1]]+[N['terrace'],(2840,270),(2910,299),(2978,347),(3084,419),(3250,491),(3481,524)]
def gy(x):return round(np.interp(x,[p[0]for p in land],[p[1]for p in land]))
def rooms(x):return round(np.interp(x,[2780,2992,3140,3204,3272,3348,3408,3479],[1000,993,973,968,945,935,931,931]))
def pos(n):x,y=N[n];return max(0,min(W-480,x-200)),max(0,min(H-270,y-203))
def dims(k):return math.ceil(480+(W-480)*S[k]),math.ceil(270+(H-270)*S[k])
def bl(k):return Image.new('RGBA',dims(k))
def rgb(h):return tuple(bytes.fromhex(h))
def ramp(*stops,n=13):
 a=srgb_to_oklab(np.array([rgb(c)for c in stops],dtype='uint8'));t=np.linspace(0,len(a)-1,n);arr=oklab_to_srgb(np.stack([np.interp(t,np.arange(len(a)),a[:,j])for j in range(3)],axis=-1));return [tuple(map(int,v))for v in arr]
def mix(a,b,t):
 q=srgb_to_oklab(np.array([a,b],dtype='uint8'));return tuple(map(int,oklab_to_srgb((q[0]*(1-t)+q[1]*t)[None,:])[0]))
def pts(ps):return [(round(x),round(y))for x,y in ps]
def fill(d,p,c):d.polygon(pts(p),fill=c)
def line(d,p,c,w=1):d.line(pts(p),fill=c,width=max(1,round(w)))
def ell(d,x,y,rx,ry,c):d.ellipse((round(x-rx),round(y-ry),round(x+rx),round(y+ry)),fill=c)
def bez(*p):
 a=p[0];out=[a]
 for b,c,e in p[1:]:
  for t in np.linspace(0,1,27)[1:]:
   s=1-t;out.append(tuple(s*s*s*a[j]+3*s*s*t*b[j]+3*s*t*t*c[j]+t*t*t*e[j]for j in (0,1)))
  a=e
 return out
def sv(im,path):path.parent.mkdir(parents=True,exist_ok=True);im.save(path)
def design():
 im=Image.new('RGB',(W,H),'#c6c2cf');d=ImageDraw.Draw(im)
 fill(d,land+[(2840,H),(0,H)],'#505369')
 fill(d,[(1465,690),(1552,542),(1589,311),(1663,287),(1700,458),(1778,300),(1846,247),(1816,554),(1737,678)],'#b39479')
 for x,y,w,h,c in [(108,913,72,78,'#718897'),(980,787,68,64,'#86949a'),(2430,350,515,158,'#7b6c89'),(3135,993,612,310,'#786682')]:d.rectangle((x-w//2,y-h,x+w//2,y),fill=c)
 for e in PTH:line(d,e['points'],'#ffd38f',6)
 for x,y in N.values():ell(d,x,y,6,6,'#e29577')
 sv(im,DES/'布局.png')
 (DES/'关卡.md').write_text("""# 初照台草图关卡
低岸脚点 (432,930)，高台 (2756,268)，高差 662。厅内低门 (2992,993)。
主碑从约 (1465,247) 至 (1850,680)，385×433。脚下是 (1662,653)，抬头只能看见一部分。影厅从 x=2790 延伸至 3479。
出生镜头 (0,710) 看到 far 的人工太阳。相邻的远岸是一列旧园，模型在水的另一侧；主碑下缘首先从冰场镜头 (1024,584) 右边入画，广场镜头 (1327,488) 看到基座，纪念台镜头 (1683,290) 从梁间望向灯。剧院从 (1820,236) 露出左檐，(2230,147) 到入场门。
水边坐席 → 冰场鞋棚及低墙 → 碑座广场和斜行扶壁 → 高起的乐舞廊与剧院天台。不同地势在 y=930 / 787 / 691 / 350 / 268。
剧院内厅约 624×320，计时亭 75×85，面积约 31.3 倍。冰场为开敞水槽，计时亭只容一扇门，剧院为多跨玻璃拱顶，有不同的立面。
水边上行到冰面，沿碑座坡逐渐望见手中的灯，再走剧院长坡俯瞰城市。东侧露台最高。售票入口能走进放映厅，厅内微坡通向银幕一侧。全区没有梯子。
""")
def thumbs():
 for bright in (False,True):
  im=Image.new('RGB',(480,270),'#b3a9be' if not bright else '#e5cacc');d=ImageDraw.Draw(im)
  for j in range(6):ell(d,209,96,89-j*9,89-j*9,mix(rgb('c0b0c6'if not bright else'e6ccd0'),rgb('fbe5b4'),j/5))
  d.rectangle((0,152,479,226), fill='#aeb4c4'if not bright else '#c3c6cf')
  for x in [-8,65,352,413,467]:
   line(d,[(x-5,161),(x,127),(x-8,103)],'#807b91',4);ell(d,x-5,111,29,23,'#aa8eaa');ell(d,x-15,104,21,12,'#c9a2ab')
  line(d,[(209,50),(209,0)],'#a49aaf',2);ell(d,209,83,27,27,'#fff0bc')
  for i in range(10):
   line(d,[(188-i%3,159+i*4),(223+i%4,159+i*4)],'#f2d9b4',2)
  fill(d,[(0,195),(65,195),(130,209),(231,216),(384,202),(479,180),(479,270),(0,270)],'#4e4d63')
  line(d,[(32,195),(39,130),(16,84)],'#45475b',13)
  for x,y,r in [(0,67,43),(31,62,34),(62,79,33),(91,74,20)]:ell(d,x,y,r,r*.66,'#a97790'if not bright else '#c184a0')
  sv(im,PRE/'thumbs'/('thumb_bright.png'if bright else'thumb_mid.png'))
if __name__=='__main__' and ('--design' in sys.argv or '--thumbs' in sys.argv):
 if '--design'in sys.argv:design()
 if '--thumbs'in sys.argv:thumbs()
 sys.exit()
slate=ramp('1b2034','454557','777484','b8adba','ded4cb')
steel=ramp('182b39','40515d','747981','b3b6ad','eee0c9')
bronze=ramp('2a283d','625060','9c7169','d4a584','f4d5a0')
jade=ramp('18303c','325751','609480','9eb99a','dbd1a7')
rose=ramp('422e49','784a68','ba7287','e5a1a5','f8d3af')
lil=ramp('353248','615574','9a87a9','c9b4c9','ebd5cf')
gold=ramp('4b4051','876c62','b59667','e4bd7e','fae2a2')
ice=ramp('495568','718197','9fb2bd','c7d3d1','eee0c7')
waterpal=ramp('66788c','859ba8','b4b9b7','d9c5bc','f4d9ae',n=32)
def field(w,h,sx,sy,seed):
 rr=np.random.default_rng(seed);grid=Image.fromarray((rr.random((max(3,math.ceil(h/sy)+2),max(3,math.ceil(w/sx)+2)))*255).astype('uint8'))
 return (np.asarray(grid.resize((w,h),Image.Resampling.BICUBIC)).astype('float32')/127.5-1)
def tex(im,p,pal,shade):
 u,v=np.floor(np.min(p,axis=0)).astype(int);r,b=np.ceil(np.max(p,axis=0)).astype(int)+1;u=max(0,u);v=max(0,v);r=min(im.width,r);b=min(im.height,b)
 if r<=u or b<=v:return
 y,x=np.mgrid[v:b,u:r];vals=shade(x,y);arr=np.array(pal,np.uint8)[np.clip(np.round(vals).astype(int),0,len(pal)-1)]
 mask=Image.new('L',(r-u,b-v));fill(ImageDraw.Draw(mask),[(a-u,z-v) for a,z in p],255);im.paste(Image.fromarray(arr),(u,v),mask)
def stem(d,points,w,base,light):
 line(d,points,base,w);line(d,[(x-w*.19,y-w*.16)for x,y in points[1:]],light,max(1,w*.24))
def shape_leaf(d,x,y,dx,dy,width,c):
 ln=max(.01,math.hypot(dx,dy));nx=-dy/ln*width;ny=dx/ln*width
 fill(d,[(x,y),(x+dx*.31+nx*.69,y+dy*.31+ny*.69),(x+dx*.65+nx,y+dy*.65+ny),(x+dx,y+dy),(x+dx*.61-nx*.42,y+dy*.59-ny*.42),(x+dx*.29-nx*.29,y+dy*.29-ny*.29)],c)
def spray(d,x,y,k,pal,s,seed):
 r=random.Random(seed)
 for j in range(k):
  dx=r.uniform(-18,20)*s;dy=-r.uniform(6,24)*s;shape_leaf(d,x,y,dx,dy,r.uniform(1,3)*s,pal[r.choice([2,3,4,5,6,8])])
def crown(im,cx,cy,rx,ry,pal,seed):
 rng=random.Random(seed);w=max(7,round(rx*2.5)+6);h=max(6,round(ry*2.7)+6);X=w*.49;Y=h*.48;loc=Image.new('RGBA',(w,h));d=ImageDraw.Draw(loc)
 phases=[rng.random()*6.28 for _ in range(4)]
 def shape(k,j=0):
  out=[]
  for t in np.linspace(0,2*math.pi,max(29,round(rx*2.9))):
   radial=1+.097*math.sin(3*t+phases[0]+j)+.065*math.cos(7*t+phases[1])+.049*math.sin(13*t+phases[2])+.043*math.cos(17*t+phases[3])
   out.append((X+rx*(math.cos(t)*radial*k+.12*math.sin(t)),Y+ry*(math.sin(t)*radial*k+.08*math.cos(2*t))))
  return out
 p=shape(1);fill(d,p,pal[3]);mask=loc.getchannel('A')
 for i in range(12):
  a=rng.uniform(-.88,.78);b=rng.uniform(-.85,.67);dx=rx*rng.uniform(.22,.63);dy=ry*rng.uniform(.17,.59);val=int(np.clip(7-2*a-3*b+rng.uniform(-2,1),2,10))
  q=[(X+rx*a+dx*(math.cos(t)+.15*math.cos(4*t)),Y+ry*b+dy*(math.sin(t)+.14*math.sin(5*t+.8)))for t in np.linspace(0,math.tau,28)]
  fill(d,q,pal[val])
 for j in range(max(3,round(rx*.82))):
  x=X+rng.uniform(-rx*.98,rx*.98);y=Y+rng.uniform(-ry,ry*.96);wide=rx*rng.uniform(.09,.25);col=int(np.clip(8.9-(x-X)/rx-2.2*(y-Y)/ry+rng.uniform(-2,1),4,11));s=1 if j%3 else -1
  shape_leaf(d,x,y,s*wide,-wide*.45,wide*.24,pal[col])
 loc.putalpha(mask);im.alpha_composite(loc,(round(cx-X),round(cy-Y)))
def tree(x,y,h,wide,pal,seed,air=0,lean=-.10,willow=False):
 r=random.Random(seed);ww=round(wide*2.75+abs(lean)*h+30);hh=round(h*1.41+18);X=ww*.5;Y=hh-5
 im=Image.new('RGBA',(ww,hh));d=ImageDraw.Draw(im); bark=ramp('26313f','4c4252','7b6266','ac8e85','cbb5a4')
 haze=rgb('d3c5ca')
 if air:bark=[mix(c,haze,air)for c in bark];pal=[mix(c,haze,air)for c in pal]
 def limb(x0,y0,dx,dy,bw,ew):
  bend=r.uniform(-.11,.13)*h;progress=bez((x0,y0),((x0+dx*.10+bend*.24,y0+dy*.35),(x0+dx*.66+bend*.1,y0+dy*.74),(x0+dx,y0+dy)))
  A=[];B=[]
  for j,(xx,yy)in enumerate(progress):
   u=j/(len(progress)-1);radius=.5*(bw*(1-u)**1.24+ew*u);A.append((xx-radius,yy));B.append((xx+radius,yy+.13*radius))
  fill(d,A+B[::-1],bark[3]);line(d,A[:-1],bark[6],max(1,bw*.16));line(d,B[2:],bark[1],max(1,bw*.12));return progress
 axis=limb(X,Y,lean*h,-h*.81,h*.107,h*.028)
 balls=[]
 for j,(t,s) in enumerate([(0.23,-1),(.3,1),(.42,-1),(.52,1),(.63,-1),(.75,1),(.9,-1)]):
  xx,yy=axis[round(t*26)];dx=s*wide*r.uniform(.53,.88)*(1.15-.41*t);dy=-h*r.uniform(.19,.36)
  a=limb(xx,yy,dx,dy,h*(.058-.021*t),max(1,h*.014))
  for k in range(2 if j%3 else 3):
   at=.40+.27*k;bx,by=a[round(at*26)]
   dx2=s*wide*r.uniform(.17,.43);dy2=-h*r.uniform(.13,.25)
   branch=limb(bx,by,dx2,dy2,h*.019,h*.008)
   tipx,tipy=branch[-1];rad=wide*r.uniform(.20,.32);balls.append((tipx,tipy,rad,rad*r.uniform(.58,.94),r.randrange(99999)))
  balls.append((a[-1][0],a[-1][1],wide*.29,wide*r.uniform(.14,.23),r.randrange(99999)))
 balls.append((axis[-1][0],axis[-1][1]-h*.13,wide*.35,wide*.28,r.randrange(99999)))
 for bx,by,rx,ry,sd in sorted(balls,key=lambda q:(q[1],q[0])):
  if willow:
   for j in range(4):
    start=bx+(j-1.4)*rx*.38;ll=r.uniform(.15,.47)*h;sig=r.uniform(-1,1)
    strand=bez((start,by),((start+sig*9,by+ll*.3),(start+sig*3,by+ll*.73),(start-4,by+ll)))
    line(d,strand,pal[4],max(1,h*.009))
    for k in range(2,26,3):
     q,v=strand[k];shape_leaf(d,q,v,(1 if k%2 else -1)*r.uniform(3,7),r.uniform(4,8),1.5,pal[5+k%4])
  crown(im,bx,by,rx,ry,pal,sd)
 for j in range(5):
  s=(-1,1)[j%2];dx=wide*r.uniform(.13,.32)*s
  fill(d,[(X-2,Y),(X-3,Y-r.uniform(4,12)),(X+dx*.45,Y-3),(X+dx,Y),(X+dx,Y+1)],bark[3+j%3])
 return im,(round(x-X),round(y-Y))
def place_tree(im,*args,**kwargs):
 a,loc=tree(*args,**kwargs);im.alpha_composite(a,loc)
def person(d,x,y,s=1,hue=0,pose='stand',sg=1,seed=1):
 coat=[steel,rose,lil,jade,gold,bronze][hue%6];hair=[slate[2],bronze[2],slate[7],gold[5]][seed%4];skin=[bronze[9],bronze[7],bronze[8],bronze[10]][seed%4]
 def pp(ps):return [(x+s*sg*u,y+s*v)for u,v in ps]
 def f(ps,c):fill(d,pp(ps),c)
 def l(ps,c,w):line(d,pp(ps),c,max(1,w*s))
 def o(u,v,rx,ry,c):ell(d,x+u*s*sg,y+v*s,rx*s,ry*s,c)
 sit=pose in ('sun','book','cello','project');sk=pose=='skate';zz=7 if sit else 0;tilt=3 if sk else 0
 if sit:
  f([(-5,-18),(3,-18),(9,-14),(12,-11),(11,-3),(7,-2),(5,-10),(-7,-12)],slate[2])
  l([(5,-12),(8,-8),(7,-1),(11,0)],slate[4],3)
 elif sk:
  l([(0,-16),(-7,-10),(-16,-7)],slate[3],4);l([(1,-16),(7,-8),(11,-2)],slate[2],4);l([(5,-1),(14,-1),(17,-3)],ice[10],2)
 else:
  l([(-4,-15),(-3,-7),(-4,-1),(-7,0)],slate[2],4);l([(2,-14),(3,-6),(4,-1),(7,-1)],slate[3],4)
 torso=[(-3+tilt,-35+zz),(-8,-32+zz),(-8,-24+zz),(-10,-13+zz*.38),(-3,-11+zz*.24),(6,-13+zz*.42),(5,-24+zz),(4+tilt,-33+zz)]
 f(torso,coat[3]);f([torso[i]for i in [0,1,2,3,4]]+[(0,-20+zz)],coat[6]);f([(-6,-32+zz),(1,-35+zz),(5,-32+zz),(3,-28+zz),(0,-29+zz),(-4,-25+zz)],coat[9])
 hx=1+tilt;hy=-38+zz-(1 if pose=='sun' else 0)
 o(hx,hy,4.6,5.6,skin);f([(hx-5,hy+2),(hx-5,hy-4),(hx-2,hy-7),(hx+3,hy-7),(hx+5,hy-4),(hx+2,hy-3),(hx,hy-1),(hx-1,hy+3)],hair)
 f([(hx+2,hy-1),(hx+5,hy-2),(hx+6,hy),(hx+4,hy+1),(hx+4,hy+3),(hx+1,hy+4)],skin)
 if seed%3==1:l([(hx-5,hy-4),(hx-3,hy-6),(hx+2,hy-6),(hx+5,hy-3)],coat[8],3)
 arm=([(1,-31+zz),(3,-22+zz),(11,-25+zz)] if pose in ('book','cello','project') else [(-2,-30+zz),(4,-23+zz),(9,-18+zz)] if pose=='sun' else [(-1,-31),(9,-25),(19,-28)] if sk else [(0,-31),(4,-25),(2,-19)])
 l(arm,coat[5],4);l(arm[-2:],coat[7],3);o(*arm[-1],1.6,1.5,skin)
 if pose=='book':f([(7,-20),(12,-18),(16,-21),(14,-15),(10,-14),(6,-17)],gold[10])
 if sk:l([(-2,-31),(-10,-26),(-18,-32)],coat[7],3)
def near_pal(t):return [mix(c,rgb('c8bec7'),t)for c in slate]
def sky():
 w,h=dims('sky');y,x=np.mgrid[:h,:w]
 p=ramp('6c718e','9694ab','c8b6c7','e3c9c8','f2d9bf',n=45)
 v=10+21*np.exp(-((x-222)/225)**2-((y-95)/164)**2)+7*np.clip(y/170,0,1)+2.2*field(w,h,100,36,109)
 band=np.sin(x/101-y/34)+.37*np.cos(x/32+y/37)
 v+=1.5*(band>.92)+1.7*np.clip((y-105)/120,0,1)
 v+=5.3*np.exp(-((x-215)/103)**2-((y-70)/76)**2)+2.3*np.maximum(0,np.cos((x-.55*y-102)/19))**5*np.exp(-((x-195)/137)**2-((y-85)/120)**2)
 return Image.fromarray(np.uint8(np.array(p)[v.round().astype(int).clip(0,44)])).convert('RGBA')
def cave(im):
 w,h=im.size;d=ImageDraw.Draw(im);r=random.Random(282)
 xx=np.arange(w);btm=77+30*np.sin(xx/112+.5)+14*np.cos(xx/39)-27*np.exp(-((xx-248)/118)**2)+5*field(w,1,14,1,15)[0]
 p=list(zip(xx,btm));cc=ramp('85839f','a79ab2','c6b0bd','e0c7c7')
 fill(d,[(0,0),(w,0)]+p[::-1],cc[6])
 for j in range(24):
  x=r.randrange(-25,w);sz=r.randrange(7,43);base=btm[min(w-1,max(0,x))]-r.randrange(2,15);depth=r.randrange(9,42)
  poly=[(x-sz*.55,base-4),(x+sz*.5,base-6),(x+sz*.28,base+depth*.64),(x+sz*.07,base+depth),(x-sz*.2,base+depth*.43)]
  fill(d,poly,cc[r.choice((4,5,6))]);fill(d,[poly[1],poly[2],poly[3],(x,base+depth*.12)],cc[8])
 for k in range(3):
  q=btm-(k*15+15)-8*np.sin(xx/(47+8*k)+k);fill(d,[(0,0),(w,0)]+list(zip(xx,q))[::-1],cc[5-k])
 for x in [62,230,391,558]:
  a=round(btm[x]-13);line(d,[(x-22,a-23),(x+4,a-20),(x+16,a-11),(x+20,a-10)],cc[7],2)
 # Soft bedding planes inside the vault. Branching cracks touch a primary seam.
 for x in [37,148,283,413,563]:
  y0=round(btm[x]-19);q=bez((x-39,y0-15),((x-24,y0-9),(x-14,y0-14),(x-4,y0-9)),((x+5,y0-3),(x+15,y0-6),(x+22,y0-1)))
  line(d,q,cc[6],2);line(d,[(x-5,y0-9),(x+2,y0-16),(x+13,y0-17)],cc[6],1)
 # Remote inhabited ice shelf, visible between higher arches.
 for i in range(38):
  x=i*19+r.randint(-9,9);y=215+9*math.cos(x/32);ht=r.randrange(13,35);width=r.randrange(9,25)
  fill(d,[(x,234),(x+2,y-ht+6),(x+width*.37,y-ht),(x+width-2,y-ht+r.randrange(3,8)),(x+width,234)],cc[5])
  for u in range(5,width-1,7):line(d,[(x+u,y-ht+9),(x+u,y-ht+12)],cc[9],2)
 p=[(x,209+8*math.sin(x/61)+5*math.cos(x/25))for x in range(0,w+4,3)];fill(d,p+[(w,h),(0,h)],cc[7])
def lamp_far(im):
 d=ImageDraw.Draw(im);w,h=im.size;X,Y=262,199;pal=ramp('78768a','a99ba4','d0b79f','ebcaa5','fff1be')
 # A metal strip passing over the lamp; lines actually reach the ceiling.
 for x,shift in [(X-12,-3),(X+13,4)]:
  line(d,[(x+shift-6,-4),(x+shift,91),(x,Y-38)],pal[4],2)
 # The distant air carries the glow. Only the lamp itself has a hard boundary.
 ell(d,X,Y,42,42,pal[10]);ell(d,X-2,Y+2,37,37,pal[12])
 cap=bez((X-46,Y-12),((X-40,Y-29),(X-28,Y-39),(X-17,Y-41)),((X-2,Y-46),(X+29,Y-42),(X+44,Y-17)),((X+48,Y-8),(X+44,Y-8),(X+40,Y-11)))
 fill(d,cap+[(X+22,Y-26),(X+4,Y-32),(X-23,Y-30)],pal[3]);line(d,cap[:41],pal[7],3)
 for j in (-1,1):
  p=bez((X+j*31,Y-24),((X+j*45,Y-2),(X+j*40,Y+33),(X+j*16,Y+40)))
  line(d,p,pal[6],2)
 line(d,[(X-25,Y-39),(X-19,Y-47),(X+13,Y-47),(X+20,Y-41)],pal[3],3)
 for x in range(X-14,X+16,6):line(d,[(x,Y-44),(x+2,Y-41)],pal[8],2)
 for j in (-1,1):
  a=bez((X+j*27,Y-26),((X+j*32,Y-11),(X+j*31,Y+18),(X+j*16,Y+31)));line(d,a,pal[9],2)
 foot=bez((X-22,Y+35),((X-11,Y+39),(X+9,Y+42),(X+21,Y+34)));line(d,foot,pal[4],4);line(d,foot[2:12],pal[7],2)
 for j,dx in enumerate([-19,-11,-3,6,14]):
  line(d,[(X+dx,Y-40),(X+dx+2,Y-35),(X+dx+7,Y-32+(j%2))],pal[5],3)
 cap2=bez((X-40,Y-15),((X-30,Y-30),(X-13,Y-34),(X,Y-33)),((X+19,Y-33),(X+32,Y-28),(X+40,Y-18)))
 line(d,cap2,pal[4],3);line(d,cap2[7:31],pal[9],2)
 for sg in [-1,1]:
  ell(d,X+sg*23,Y-38,3,3,pal[3]);ell(d,X+sg*23-1,Y-39,1,1,pal[8])
 # Sloped opposite quay, separate towers break the water line at varied heights.
 c=ramp('8d899e','b3a7b4','d3bec5','e0ccc4')
 for x,y,hh,ww in [(7,285,60,84),(129,292,31,41),(415,284,51,73),(472,285,24,60),(573,290,73,54),(685,280,51,82),(825,274,75,45),(913,286,115,92)]:
  p=bez((x-ww*.6,y),((x-ww*.53,y-hh*.61),(x-ww*.33,y-hh),(x+ww*.05,y-hh)),((x+ww*.4,y-hh*.97),(x+ww*.53,y-hh*.56),(x+ww*.57,y)))
  fill(d,p,c[4]);line(d,p[:28],c[8],2)
  for a in range(-round(ww*.32),round(ww*.36),12):
   line(d,[(x+a,y-16),(x+a,y-36+abs(a)*.27)],c[2],3)
 # A small cast of the civic lamp stands on the far bank for the low garden.
 for xx,v,hh,sg in [(378,273,51,-1),(383,273,44,1)]:
  a=bez((xx,v),((xx+8*sg,v-14),(xx+25*sg,v-24),(xx+15*sg,v-hh)),((xx+19*sg,v-30),(xx+4*sg,v-27),(xx,v-18)));fill(d,a,c[3])
 ell(d,381,241,6,8,c[10]);line(d,[(363,274),(396,274)],c[3],5)
 p=[(x,279+5*math.sin(x/70)+3*math.sin(x/22))for x in range(0,w+3,3)];fill(d,p+[(w,h),(0,h)],c[6])
def pond(im,level,pal,seed,shine,depth=95):
 w,h=im.size;y,x=np.mgrid[level:h,:w];noise=field(w,h-level,43,4,seed);v=16-10*np.minimum((y-level)/depth,1)+2.2*np.sin(x/121+y/61)+1.7*noise+1.1*field(w,h-level,23,2,seed+1)
 for xx,amt,rad in shine:v+=amt*np.exp(-((x-xx)/(rad+.19*(y-level)))**2)*(1+.23*noise)
 im.paste(Image.fromarray(np.uint8(np.array(pal)[np.clip(np.rint(v).astype(int),0,len(pal)-1)])),(0,level))
def reflect(im,local,loc,limit=38,seed=3):
 x,y=loc;w,h=local.size;level=y+h-4;left=max(0,x);right=min(im.width,x+w);lim=min(limit,im.height-level-1)
 if right<=left or lim<=1:return
 xx=np.arange(left-x,right-x);yy,xx=np.meshgrid(np.arange(lim),xx,indexing='ij')
 noise=field(right-left,lim,17,2,seed);u=(xx+np.round((.8+.16*yy)*noise)).astype(int).clip(0,w-1);v=(h-7-np.round(yy*2.4+noise*1.4)).astype(int).clip(0,h-1)
 data=np.array(local)[v,u];old=np.array(im.crop((left,level,right,level+lim)));t=(.54-.35*yy/lim)*((noise>-.35)|(yy<2))*(data[:,:,3]>0)
 old[:,:,:3]=(old[:,:,:3]*(1-t[...,None])+data[:,:,:3]*t[...,None]).round().astype('uint8')
 im.paste(Image.fromarray(old),(left,level))
def greenhouse(im,x,y,w,h,pal):
 d=ImageDraw.Draw(im);a=bez((x,y),((x+3,y-h*.72),(x+w*.26,y-h),(x+w*.51,y-h)),((x+w*.83,y-h*1.02),(x+w*.98,y-h*.54),(x+w,y)))
 line(d,a,pal[3],5);line(d,a[:36],pal[8],2);line(d,[(x,y),(x+w,y)],pal[5],5)
 for j in (.13,.29,.48,.65,.81,.93):
  idx=round(j*(len(a)-1));u,v=a[idx];line(d,[(u,v+1),(u+3*math.sin(j*4),y-2)],pal[4],2)
 b=bez((x+w*.03,y-h*.22),((x+w*.30,y-h*.3),(x+w*.64,y-h*.3),(x+w*.97,y-h*.24)));line(d,b,pal[5],2)
def middle(k,level):
 im=bl(k);w,h=im.size;d=ImageDraw.Draw(im);s=S[k];r=random.Random(775+round(100*s))
 pond(im,level,waterpal,227 if k=='midfar'else 331,[(210+s*235,11,52),(773,7,78),(1330,6,85)])
 if k=='midfar':
  c=near_pal(.57)
  for x,y,ww,hh in [(-59,level,183,113),(128,level-8,137,83),(421,level+1,222,122),(693,level-4,181,97),(987,level,254,154),(1317,level,155,94)]:greenhouse(im,x,y,ww,hh,c)
  group=[(18,77,38,0),(96,54,33,1),(166,34,27,3),(225,44,33,2),(378,36,26,0),(457,71,43,1),(563,52,38,2),(665,70,40,0),(825,48,31,1),(974,50,39,1),(1056,97,55,0),(1137,68,43,1),(1270,38,26,0),(1412,57,31,2),(1518,88,43,0)]
 else:
  group=[(-12,103,52,3),(75,153,86,0),(141,73,47,3),(403,76,47,1),(514,172,90,2),(647,80,58,3),(827,122,63,0),(970,76,42,3),(1184,102,63,1),(1388,127,71,3),(1684,111,65,2),(1799,75,50,0),(2010,151,76,0),(2190,73,49,2)]
 for j,(x,ht,rad,idx) in enumerate(group):
  pal=(rose,lil,gold,jade)[idx]
  level0=level+(j%4-1)*2
  a,xy=tree(x,level0,ht,rad,pal,733*j+round(s*100),.55 if k=='midfar' else .28,(-.10,.16,-.18)[j%3],idx==3)
  reflect(im,a,xy,37 if k=='midfar' else 61,j+392);im.alpha_composite(a,xy)
  n=47 if k=='midfar'else 61;bank=bez((x-n,level0+1),((x-n*.7,level0-1),(x-n*.37,level0-4),(x,level0-4)),((x+n*.52,level0-5),(x+n*.75,level0),(x+n,level0+1)))
  bp=[mix(c,rgb('c6bcc3'),.57 if k=='midfar'else .36) for c in jade];fill(d,bank+[(x+n*.52,level0+4),(x-n*.35,level0+4)],bp[4])
  for z in range(8):
   sx=x+r.randint(-n+6,n-6);spray(d,sx,level0+1,4,bp,r.uniform(.19,.41),abs(sx)+j+125)
 for j in range(70 if k=='midfar' else 114):
  x=r.randrange(w);y=level+r.randrange(3,70);sz=r.randrange(4,21);val=r.choice((13,15,17,19))
  line(d,[(x-sz,y),(x+sz*.15,y),(x+sz*.32,y-1)],waterpal[val])
 # Lamp glints broaden on the near surface; the dark gaps are water, not translucent holes.
 sx=210+s*235
 for j in range(20):
  yy=level+3+j*2;length=max(3,(30 if k=='mid'else 23)-abs(7-j)*1.48)
  drift=6*math.sin(j*1.91)+2*math.cos(j*.5)
  line(d,[(sx+drift-length,yy),(sx+drift-length*.31,yy-1),(sx+drift+length*.72,yy-1)],waterpal[24+j%5],1)
 # The near basin slopes away into the street. Keep it at the garden only; high district opens behind.
 return im
def backgrounds():
 ls={k:bl(k)for k in S};ls['sky']=sky();cave(ls['ridge']);lamp_far(ls['far']);ls['midfar']=middle('midfar',440);ls['mid']=middle('mid',620);return ls
def stonepath(im):
 d=ImageDraw.Draw(im);h,w=im.height,im.width;x=np.arange(w);ys=np.interp(x,[u for u,v in land],[v for u,v in land]);edge=np.rint(ys).astype(int)
 yy,xx=np.mgrid[:h,:w];dep=yy-edge[None,:]
 n=field(w,h,98,24,422);n2=field(w,h,42,10,492)
 folds=(dep+7*n2+3*np.sin(xx/39))/(18+4*n)
 z=3.2+1.25*n+1.22*np.cos((dep-2*n2)/20+.009*xx)+.56*n2-.3*np.minimum(dep/120,1)
 z+=np.where((folds%1)<.11,-1.3,0)+np.where((folds%1)>.94,.62,0)
 z=np.where(dep<3,7.5+.59*n2,z);z=np.where((dep>=3)&(dep<=8),5.9+.8*n2,z)
 arr=np.zeros((h,w,4),np.uint8);arr[:,:,:3]=np.array(slate)[z.round().clip(0,12).astype(int)];arr[:,:,3]=255*(dep>=0);im.alpha_composite(Image.fromarray(arr));r=random.Random(541)
 for i in range(335):
  x0=r.randrange(0,2821);yy0=gy(x0)+r.choice((1,3,5,12,22,41,77));le=r.randint(6,41);sg=r.choice([-1,1]);co=slate[r.choice([4,5,6,7])if yy0-gy(x0)<10 else r.choice([2,3,4])]
  p=[(u,gy(u)+yy0-gy(x0)+round(math.sin((u-x0)/le*3)*sg*1.5))for u in range(x0,min(x0+le,2828),2)]
  if len(p)>1:line(d,p,co,1)
 for x0 in range(35,2800,82):
  x0+=r.randrange(-25,29);z=gy(x0);line(d,[(x0,z+5),(x0+4,z+9),(x0-2,z+14),(x0+4,z+20),(x0+17,z+22)],slate[2],2)
def bench(d,x,y,sz=1):
 p=lambda a:[(x+q*sz,y+v*sz)for q,v in a]
 for dx in [-19,18]:
  line(d,p([(dx,-13),(dx+1,0),(dx+4,0)]),steel[2],3*sz)
 line(d,p([(-25,-22),(-23,-21),(23,-21),(26,-23)]),bronze[5],4*sz)
 line(d,p([(-25,-13),(-3,-12),(24,-13)]),bronze[5],5*sz);line(d,p([(-24,-14),(17,-14)]),bronze[9],1*sz)
 for u in (-18,16):line(d,p([(u,-22),(u+1,-13)]),steel[3],2*sz)
def archdoor(im,x,y,w,h,pal,mode='light'):
 d=ImageDraw.Draw(im);a=bez((x-w*.51,y),((x-w*.49,y-h*.42),(x-w*.62,y-h*.78),(x-w*.26,y-h*.88)),((x-w*.10,y-h*.97),(x+w*.08,y-h*1.02),(x+w*.25,y-h*.90)),((x+w*.50,y-h*.80),(x+w*.49,y-h*.55),(x+w*.49,y)))
 fill(d,a,pal[2]);line(d,a,pal[5],5);line(d,a[4:48],pal[8],2)
 if mode!='open':
  b=bez((x-w*.33,y-2),((x-w*.31,y-h*.49),(x-w*.46,y-h*.78),(x-1,y-h*.82)),((x+w*.31,y-h*.81),(x+w*.33,y-h*.58),(x+w*.32,y-1)))
  fill(d,b,steel[3]);line(d,b[:26],steel[5],2);line(d,[(x-2,y-4),(x-2,y-h*.74)],steel[1],2)
  for off in [-.18,.12]:line(d,[(x+w*off,y-h*.52),(x+w*off,y-h*.66)],gold[8],2)
 ell(d,x+w*.18,y-h*.37,2,2,bronze[10]);line(d,[(x-w*.52-2,y),(x+w*.51+2,y)],pal[8],3)
def gate(im,x=108):
 b=gy(x);d=ImageDraw.Draw(im)
 p=bez((x-50,b),((x-49,b-40),(x-51,b-69),(x-32,b-77)),((x-8,b-95),(x+6,b-66),(x+21,b-71)),((x+27,b-69),(x+39,b-53),(x+40,b-19)))
 tex(im,p+[(x+43,b)],steel,lambda u,v:4+.88*np.cos((u+.38*v)/11)+.7*np.sin(v/14))
 line(d,p[:59],steel[7],3);line(d,p[7:25],bronze[8],2);archdoor(im,x,b,34,63,bronze)
 # Timing dial and a fan of ten-minute counter tokens.
 ell(d,x-32,b-48,9,10,steel[2]);ell(d,x-32,b-49,7,7,gold[8]);line(d,[(x-33,b-54),(x-32,b-49),(x-28,b-48)],steel[3],2)
 for j,h in enumerate([9,7,5]):line(d,[(x+24+j*4,b-41),(x+24+j*4,b-41+h)],bronze[8],2)
def lampPost(d,x,y,scale=1):
 p=lambda a:[(x+u*scale,y+v*scale)for u,v in a];c=steel
 line(d,p([(0,0),(-2,-20),(0,-45),(0,-70),(6,-76),(14,-76),(17,-72)]),c[2],4*scale);line(d,p([(-2,-4),(-3,-21),(-1,-49)]),c[7],1*scale)
 fill(d,p([(11,-69),(14,-74),(19,-74),(23,-69),(21,-61),(16,-58),(12,-62)]),bronze[4])
 fill(d,p([(13,-68),(20,-69),(19,-63),(16,-61),(14,-63)]),gold[11])
 line(d,p([(-7,0),(5,0)]),c[4],4*scale)
def benchgarden(im):
 d=ImageDraw.Draw(im)
 for i,(x,ht,ra,pal,le) in enumerate([(29,119,65,jade,.18),(240,161,78,rose,-.11),(682,184,92,gold,-.07),(787,102,60,lil,.16)]):
  loc=gy(x)+3;place_tree(im,x,loc,ht,ra,pal,326+i*73,.03,le,i==0)
  for a in (-17,8,19):spray(d,x+a,gy(x+a)+1,8,jade,.72,a+339+i)
 for x in [345,532]:bench(d,x,gy(x),1.05)
 person(d,338,gy(345)-1,.83,3,'sun',1,2);person(d,522,gy(532)-1,.88,2,'book',-1,1)
 person(d,613,gy(613),.85,0,'stand',-1,7)
 for x in [51,184,270,468,654,718,841]:
  for j in range(5):spray(d,x+j*5,gy(x+j*5)+2,6,jade,.45+((j+1)%3)*.09,x+j)
 gate(im);lampPost(d,372,gy(372),.67)
def rink(im):
 d=ImageDraw.Draw(im);left,right,b=910,1251,788
 # Lacquered ice lies in the lowered reservoir; front edge intersects the road where visitors enter.
 p=bez((left,b),((left+5,b-10),(left+40,b-13),(left+89,b-13)),((right-120,b-13),(right-46,b-15),(right-9,b-10)),((right+4,b-9),(right+6,b-2),(right,b)))
 wall=bez((left,b-1),((left+15,b+12),(left+48,b+14),(left+93,b+9)))
 fill(d,wall+[(left+93,gy(left+93)+4),(left+30,gy(left+30)+3),(left-7,gy(left-7)+4)],steel[3])
 line(d,wall[:23],steel[6],3)
 for off in [14,25,34]:
  z=gy(left+off);line(d,[(left+off,b+8),(left+off,z-3)],slate[2],3)
 tex(im,p+[(right-12,b+7),(left+21,b+11)],ice,lambda x,y:8.5+.75*np.cos(x/19)+.7*np.sin(y*.83+x*.013))
 c=[mix(x,ice[9],.50)for x in steel]
 for x in [925,979,1052,1138,1230]:line(d,[(x,b-11),(x,b-33)],c[3],3)
 line(d,bez((923,b-31),((1012,b-25),(1103,b-39),(1233,b-31))),c[4],2)
 for j in range(8):
  xx=938+36*j;yy=b-3-(j%3)*2;q=bez((xx,yy),((xx+5,yy-3),(xx+26,yy-4),(xx+33,yy-2)));line(d,q,ice[7+j%3])
 for x,s,sg,co in [(1001,.72,1,3),(1103,.85,-1,1),(1197,.61,1,0)]:
  person(d,x,b-6,s,co,'skate',sg,x%4)
 # Boot dryer, open faces and paired hanging blades.
 x=877;y=gy(x)
 p=bez((x-33,y-43),((x-27,y-57),(x-8,y-67),(x+8,y-68)),((x+23,y-65),(x+34,y-53),(x+40,y-54)))
 fill(d,p+[(x+30,y-46),(x-21,y-34)],slate[4]);line(d,p[4:33],bronze[8],3)
 for a in (-24,27):line(d,[(x+a,y-43),(x+a,y+1)],steel[3],4)
 for j,a in enumerate([-18,-3,13]):
  z=y-34+j%2*4;line(d,[(x+a,y-45),(x+a,z)],bronze[8],2)
  fill(d,[(x+a-4,z),(x+a+2,z),(x+a+3,z+7),(x+a+8,z+8),(x+a+8,z+11),(x+a-5,z+11)],slate[3+j])
  line(d,[(x+a-4,z+13),(x+a+7,z+13),(x+a+10,z+11)],ice[8],2)
def monument(im):
 d=ImageDraw.Draw(im);c=ramp('252c41','54465b','8a6765','b58c77','dabe92');verd=ramp('30434d','526965','7f8980','a3a18e')
 # Lower cast-metal terraces carry the weight. There is daylight around both rising gestures.
 for j,(x,y,w,h) in enumerate([(1609,684,296,32),(1618,666,221,42),(1633,636,138,57)]):
  p=bez((x-w*.55,y),((x-w*.51,y-h*.66),(x-w*.37,y-h*.72),(x-w*.28,y-h)),((x+w*.02,y-h*1.03),(x+w*.34,y-h*.91),(x+w*.42,y-h*.72)),((x+w*.48,y-h*.55),(x+w*.52,y-h*.24),(x+w*.55,y)))
  tex(im,p,slate,lambda X,Y:4+(y-Y)/h*1.7+.9*np.sin(X/41+Y/19));line(d,p[14:42],bronze[7],4)
 # Leaning wrist, split palm and the separate bent fingers of two hands sheltering the first shift lamp.
 def cast(p,i,pal=c):
  tex(im,p,pal,lambda x,y:5.2+1.99*np.sin((x*.67+y*.28)/21+i)+1.22*np.cos((x-.41*y)/11+i)+.72*np.sin((x+y)/47));line(d,p[:len(p)//2],pal[7],3)
 left=bez((1611,619),((1603,569),(1551,548),(1525,508)),((1495,462),(1487,415),(1488,370)),((1486,354),(1481,342),(1485,337)),((1495,331),(1504,347),(1508,369)),((1514,393),(1524,414),(1541,431)),((1531,405),(1519,370),(1520,345)),((1518,329),(1522,314),(1528,313)),((1536,318),(1539,343),(1542,353)),((1555,392),(1570,409),(1591,427)),((1609,445),(1628,452),(1648,443)),((1663,436),(1669,414),(1680,414)),((1691,415),(1684,444),(1672,464)),((1662,483),(1640,493),(1634,508)),((1627,544),(1666,572),(1678,595)),((1669,612),(1645,628),(1611,619)))
 cast(left,1)
 right=bez((1641,607),((1662,559),(1694,534),(1720,490)),((1737,460),(1754,450),(1764,424)),((1781,383),(1796,368),(1803,326)),((1814,278),(1813,257),(1823,248)),((1832,249),(1826,295),(1822,324)),((1821,356),(1814,376),(1806,402)),((1825,385),(1837,350),(1849,323)),((1852,315),(1860,317),(1858,329)),((1850,363),(1841,408),(1821,440)),((1801,472),(1769,505),(1753,541)),((1739,574),(1730,606),(1723,621)),((1693,637),(1657,629),(1641,607)))
 cast(right,3)
 for ps,pal in [(bez((1502,366),((1513,421),(1535,468),(1563,484)),((1588,498),(1599,512),(1603,534))),c),
                (bez((1531,340),((1539,391),(1571,427),(1603,446)),((1621,460),(1644,464),(1660,454))),c),
                (bez((1821,289),((1807,383),(1772,448),(1743,478)),((1713,514),(1691,552),(1684,574))),verd)]:
  line(d,ps,pal[3],7);line(d,ps[3:37],pal[8],3)
 for u,v,sg in [(1576,485,-1),(1601,509,1),(1747,504,-1),(1772,462,1),(1657,588,1)]:
  q=bez((u,v),((u+5*sg,v+7),(u+4*sg,v+15),(u-2,v+22)));line(d,q,verd[4],3)
 # Old mine safety lamp in the raised palm. Brass guard rods and lens enclose a warm wick.
 x,y=1648,436
 bulb=bez((x-26,y-4),((x-36,y-22),(x-32,y-70),(x-22,y-79)),((x-10,y-91),(x+6,y-92),(x+20,y-78)),((x+37,y-65),(x+32,y-17),(x+24,y-3)))
 tex(im,bulb,gold,lambda X,Y:8.8+2.2*np.cos((X-x+7)/18)+.7*np.sin((Y-y)/12));line(d,bulb,c[3],4)
 for sg in (-1,1):
  p=bez((x+sg*18,y-2),((x+sg*26,y-34),(x+sg*26,y-69),(x+sg*12,y-81)));line(d,p,c[5],4);line(d,p[:13],c[9],1)
 for yy,rx,ry in [(y-5,32,7),(y-78,26,6)]:ell(d,x,yy,rx,ry,c[4]);line(d,[(x-rx+5,yy-2),(x-2,yy-5),(x+rx-6,yy-2)],c[9],2)
 arc=bez((x-14,y-81),((x-24,y-118),(x+12,y-128),(x+16,y-83)));line(d,arc,c[3],5);line(d,arc[2:19],c[8],2)
 archdoor(im,1527,gy(1527),46,67,bronze)
def playhouse(im):
 d=ImageDraw.Draw(im);c=slate;z=bronze;glass=ramp('53586e','7d8993','a6a9b1','d3bcc3','efd5bf')
 # Old locomotive hall roof. The left bays are high, the foot of the glass fan returns to the ticket door.
 p=bez((2078,424),((2100,379),(2107,357),(2136,341)),((2154,332),(2187,315),(2206,281)),((2222,254),(2237,226),(2267,220)),((2307,212),(2329,234),(2358,235)),((2407,238),(2443,185),(2499,175)),((2541,166),(2570,182),(2589,214)),((2617,251),(2628,277),(2655,294)))
 base=p+[(2649,gy(2649)),(2588,gy(2588)),(2497,gy(2497)),(2405,gy(2405)),(2230,gy(2230)),(2080,gy(2080))]
 tex(im,base,glass,lambda x,y:5.4+1.67*np.sin((x+y*.78)/38)+1.33*np.cos((x+.43*y)/16)+.49*np.sin(y/7))
 # Some hinged panes stand open to the real parallax behind the roof.
 for i,(a,b) in enumerate([(2166,2196),(2248,2282),(2316,2350),(2375,2405),(2450,2481),(2486,2514),(2533,2562)]):
  y1=min(p,key=lambda P:abs(P[0]-a))[1]+24;y2=min(p,key=lambda P:abs(P[0]-b))[1]+24
  rise=21+(i%3)*5
  poly=[(a,y1),(b,y2),(b+7,y2+rise),(a+6,y1+rise+2)]
  if i in (1,4,5):
   fill(d,poly,(0,0,0,0));line(d,poly[:2],steel[3],3);line(d,poly[2:],steel[5],3)
   q=[(a-3,y1-1),(b-2,y2-2),(b+1,y2+3),(a-2,y1+7)];fill(d,q,glass[7]);line(d,q[:2],bronze[8],2)
   line(d,[(b+1,y2+3),(b+5,y2+rise-2)],steel[3],2)
  else:
   fill(d,poly,glass[6+i%3]);line(d,[poly[0],poly[3]],steel[5],2)
   fill(d,[(a+5,y1+3),(a+12,y1+1),(a+22,y1+rise-5),(a+16,y1+rise-2)],glass[8+i%2])
 for a,b in [(2086,gy(2086)),(2165,gy(2165)),(2241,gy(2241)),(2301,gy(2301)),(2369,gy(2369)),(2444,gy(2444)),(2522,gy(2522)),(2589,gy(2589))]:
  # Each pier rises to its point on the bent skylight.
  root=min(p,key=lambda xy:abs(xy[0]-a));u,v=root;end=(a+20,gy(a+20)+2)
  rib=bez((u,v),((u+8,v+32),(a+18,b-31),end));line(d,rib,steel[3],6);line(d,[(x-1,y)for x,y in rib[2:18]],bronze[8],2)
 for shift in [16,35]:
  q=[(x,y+shift*(.6+.4*math.sin((x-2078)/577*math.pi)))for x,y in p];line(d,q,steel[4],3)
 line(d,p,steel[2],7);line(d,[(x,y-2)for x,y in p[2:-2]],bronze[8],3)
 # Foyers and deep arcades. Glazing above remains visible through the open-backed bays.
 for x,w,ht in [(2128,53,40),(2190,44,65),(2226,43,74),(2295,73,72),(2367,53,83),(2430,56,88),(2500,68,61),(2581,47,50)]:
  y=gy(x);a=bez((x-w*.52,gy(x-w*.52)+1),((x-w*.5,y-ht*.43),(x-w*.63,y-ht*.78),(x-w*.25,y-ht*.90)),((x+w*.38,y-ht*1.24),(x+w*.55,y-ht*.63),(x+w*.53,gy(x+w*.53)+1)))
  fill(d,a,steel[2]);line(d,a,steel[4],6);line(d,a[8:34],bronze[7],3)
  if x in (2226,2430):archdoor(im,x,y,w*.64,ht*.77,bronze,'open')
  else:
   for u in [-.20,.04,.25]:
    a0=x+w*u;line(d,[(a0,y-ht*.48),(a0+1,y-ht*.68)],gold[8 if u!=.04 else 6],3)
   line(d,[(x-w*.36,y-ht*.34),(x+w*.38,y-ht*.34)],steel[7],3)
 # Pressed tin marquee, treble-clef-like glass emblem in profile.
 x,y=2419,249;q=bez((x-56,y+27),((x-18,y+18),(x-20,y+1),(x+1,y-2)),((x+25,y-4),(x+39,y+9),(x+56,y+5)))
 line(d,q,steel[2],8);line(d,[(a,b-2)for a,b in q],bronze[9],3)
 mark=bez((x+1,y+3),((x+4,y-8),(x+20,y-23),(x+13,y-27)),((x+4,y-33),(x+1,y-15),(x+9,y)),((x+16,y+17),(x-2,y+20),(x-5,y+12)),((x-7,y+6),(x+1,y+2),(x+7,y+4)))
 line(d,mark,bronze[4],5);line(d,mark[:33],gold[10],2)
 # Public late-show poster, two silhouettes beneath a white sail. No baked text.
 for x,y,w,h in [(2267,gy(2267)-12,20,29),(2465,gy(2465)-9,24,34)]:
  fill(d,[(x,y),(x-2,y-h),(x+w-2,y-h-1),(x+w,y-1)],bronze[6]);fill(d,[(x+2,y-2),(x+2,y-h+3),(x+w-5,y-h+2),(x+w-3,y-4)],lil[4]);fill(d,[(x+5,y-9),(x+w-8,y-h+5),(x+w-8,y-11)],gold[10])
 for x,s,sg,co in [(2175,.84,1,1),(2351,.90,-1,3),(2534,.88,1,2)]:person(d,x,gy(x),s,co,'stand',sg,x%4)
def auditorium(im):
 d=ImageDraw.Draw(im);xa,xb=2772,3479;top=652;bottom=1100
 # Glazed rear plaster, fading into the purple cuts in the cavern.
 p=bez((xa,1004),((xa-1,820),(2801,702),(2879,680)),((3071,627),(3243,670),(3368,638)),((3416,624),(3453,634),(3484,653)))+[(3484,1160),(xa,1160)]
 tex(im,p,lil,lambda x,y:4.8+.83*np.sin((x+.23*y)/69)+.34*np.cos(y/34-.002*x)-1.1*((y-650)/380))
 for a in [2837,2957,3072,3209,3429]:
  q=bez((a-18,979),((a-13,893),(a-46,818),(a-4,744)),((a+13,715),(a+23,694),(a+29,661)))
  line(d,q,slate[4],9);line(d,q[:37],lil[7],3)
 # Timber panelling and faded hand-painted wall fans follow the slope of the auditorium.
 for u in range(2770,3478,38):
  l0=rooms(u);r0=rooms(u+38);fill(d,[(u,l0),(u,l0-69),(u+37,r0-69),(u+37,r0)],slate[3+(u//38)%2])
  line(d,[(u+4,l0-10),(u+4,l0-59),(u+29,r0-60)],bronze[5],2)
  line(d,[(u+9,l0-14),(u+29,r0-14),(u+30,r0-51)],slate[2],2)
 for a in (2852,3037,3137):
  b0=rooms(a)-90
  for j in range(-4,5):
   q=bez((a,b0),((a+j*2,b0-8),(a+j*7,b0-15),(a+j*6,b0-33+abs(j)*4)));line(d,q,lil[6],2)
 # Projection wall, silvered fabric has a loose pulled lower-right corner.
 xl,xr,b,t=3194,3433,899,736
 p=bez((xl,t+5),((xl+52,t+1),(xr-34,t+3),(xr,t-2)),((xr+2,t+50),(xr-3,b-38),(xr-5,b-3)),((xr-40,b+5),(xl+49,b-8),(xl+4,b)))
 tex(im,p,ice,lambda x,y:9.75+1.04*np.cos((x-3292)/80)+.40*np.cos((y+x)/49));line(d,p[:26],bronze[3],5);line(d,p[53:78],slate[5],2)
 # Screen art is old surface footage: moon over fir and a whistling train, with height-varying horizon.
 centre=(3340,785);ell(d,*centre,22,22,gold[11]);ell(d,centre[0]+8,centre[1]-5,19,17,ice[10])
 win=Image.new('RGBA',(232,155));wd=ImageDraw.Draw(win)
 for i,col in [(0,lil[8]),(1,lil[6]),(2,steel[5])]:
  xx=np.arange(0,235);edge=97+i*21+10*np.sin(xx/(35-i*5)+i*1.7)+8*np.cos(xx/(14+i*6))
  fill(wd,list(zip(xx,edge))+[(234,155),(0,155)],col)
 for k in range(16):
  xx=(k*37+19)%225;yy=134+8*math.sin(xx/17);hh=11+(k*13)%20
  fill(wd,[(xx-5,yy),(xx-3,yy-7),(xx-5,yy-6),(xx,yy-hh),(xx+2,yy-hh*.58),(xx+5,yy-5),(xx+2,yy-6),(xx+6,yy)],steel[4])
 im.alpha_composite(win,(3198,740))
 # The red velvet drops have weight and one lit curled edge. Above hangs a deep asymmetric swag.
 def curtain(x,sg,w):
  q=bez((x,722),((x+sg*11,755),(x+sg*32,793),(x+sg*28,828)),((x+sg*24,852),(x+sg*16,881),(x+sg*38,916)),((x+sg*20,924),(x+sg*17,907),(x+sg*6,919)),((x-sg*2,924),(x-sg*4,918),(x-sg*11,925)))
  poly=q+[(x-sg*w,927),(x-sg*w,718)]
  tex(im,poly,rose,lambda X,Y:3.3+1.3*np.cos((X-x+.13*(Y-720))/5)+.7*np.sin((Y+X*.33)/26));line(d,q[:42],rose[6],3)
  line(d,[(x+sg*22,831),(x+sg*2,830),(x-sg*14,824)],gold[7],3)
 curtain(3188,1,22);curtain(3441,-1,19)
 swag=bez((3174,721),((3211,746),(3226,764),(3260,757)),((3288,751),(3309,733),(3319,727)),((3360,751),(3383,761),(3418,744)),((3438,735),(3449,730),(3460,717)))
 fill(d,swag+[(3460,700),(3174,700)],rose[3]);line(d,swag,bronze[7],3)
 # Audience on a sloped floor; chair backs, arms and coats share a support rail.
 for j,x in enumerate([3029,3062,3094,3129,3163]):
  y=rooms(x)
  bench(d,x,y,.58);person(d,x-1,y,.69+(j%2)*.10,[0,3,2,1,5][j],'sun',1,j+2)
 # Slide projector: reels, shutter collar, cranked stand. The cone is cast in the air above heads.
 x,y=2898,rooms(2898);q=[(x+21,y-74),(3194,789),(3194,851)]
 pal=ramp('82788d','a59aaa','c8b4b5')
 # Expose the existing pigment to the projection so wall ribs remain visible through the light.
 lx,ty=round(q[0][0]),789;bx,by=3195,round(q[0][1])+1
 mask=Image.new('L',(bx-lx,by-ty));fill(ImageDraw.Draw(mask),[(a-lx,b-ty)for a,b in q],255)
 a=np.asarray(im.crop((lx,ty,bx,by))).copy();a[:,:,:3]=np.rint(a[:,:,:3]*.71+np.array(gold[11])*.29).astype('uint8');im.paste(Image.fromarray(a),(lx,ty),mask)
 line(d,[q[0],(q[0][0]+28,q[0][1]-11)],gold[9],1)
 curtain(3188,1,22)
 for dx,sg in [(-8,-1),(9,1)]:line(d,[(x+dx,y-60),(x+sg*19,y-3),(x+sg*25,y-2)],steel[2],4)
 fill(d,[(x-18,y-83),(x+7,y-87),(x+19,y-74),(x+13,y-58),(x-18,y-58)],steel[3]);line(d,[(x+8,y-79),(x+24,y-77),(x+24,y-70)],gold[10],4)
 for u,v,r in [(-10,-91,11),(12,-98,15)]:
  ell(d,x+u,y+v,r,r,bronze[3]);ell(d,x+u,y+v,r-2,r-2,bronze[6])
  for a in [0,2.1,4.2]:ell(d,x+u+math.cos(a)*r*.49,y+v+math.sin(a)*r*.49,r*.22,r*.22,slate[3])
 archdoor(im,2992,rooms(2992),41,68,bronze)
 # A cellist bows outside the pale screen. The cello's outline pinches between upper and lower bouts.
 x,y=3226,rooms(3226);bench(d,x-4,y,.65);person(d,x-5,y,.84,3,'cello',1,2)
 instr=bez((x+4,y-34),((x+1,y-39),(x+12,y-42),(x+14,y-34)),((x+16,y-30),(x+8,y-25),(x+15,y-20)),((x+25,y-6),(x+7,y-3),(x+1,y-9)),((x-3,y-17),(x+5,y-22),(x+3,y-28)))
 fill(d,instr,bronze[7]);line(d,instr[:24],gold[9],2);line(d,[(x+8,y-12),(x+12,y-54),(x+14,y-57)],bronze[3],3);line(d,[(x+3,y-28),(x+28,y-36)],gold[10],2);line(d,[(x+8,y-6),(x+9,y)],bronze[3],2)
 # Floor and its stage lip. Large slabs are supported by the cutaway basement.
 road=[(x,rooms(x))for x in range(2772,3482,3)]
 tex(im,road+[(3482,1160),(2772,1160)],slate,lambda X,Y:2.6+.32*np.sin((X+Y*.2)/69)+.32*np.cos(Y/33))
 line(d,road,bronze[8],3);line(d,[(x,y+7)for x,y in road],slate[2],4)
 for x in range(2800,3480,45):
  y=rooms(x)+1;line(d,[(x,y),(x+8,y+4),(x+7,y+8)],bronze[4],2)
def frontlayer(im):
 d=ImageDraw.Draw(im)
 items=[(19,-1,70,67),(325,1,35,58),(614,-1,46,65),(835,1,29,47),(1307,-1,25,41),(1943,1,31,35),(2562,1,35,39)]
 xx=np.arange(im.width);world=(xx+80)/1.4;he=np.interp(world,[u for u,v in land],[v for u,v in land])
 edge=(he-203)*1.4+203+97+4*np.sin(xx/79)
 for wx,l,h,w in items:
  cx=(wx-200)*1.4+200;edge-=66*np.exp(-((xx-cx)/(w*1.08))**2)
 edge+=np.maximum(0,xx-3600)*4.4
 contour=[(int(u),float(edge[u]))for u in range(0,im.width,3)]
 fill(d,contour+[(im.width,im.height),(0,im.height)],slate[1])
 for j,(wx,l,h,w) in enumerate(items):
  x=round((wx-200)*1.4+200);y=round((gy(wx)-203)*1.4+203+33)
  c=[mix(v,slate[1],.36)for v in jade];c0=slate[1]
  p=bez((x-w,y+10),((x-w*.78,y+3),(x-w*.43,y-6),(x-8,y-4)),((x+w*.20,y-7),(x+w*.64,y+1),(x+w,y+8)));fill(d,p+[(x+w*.48,y+14),(x,y+15),(x-w*.51,y+14)],c0)
  rr=random.Random(255+j)
  for i in range(26):
   u=x+rr.uniform(-.76,.79)*w;hh=h*rr.uniform(.27,1)*(1-.65*abs(u-x)/w);dx=hh*rr.uniform(-.83,.69);shape_leaf(d,u,y+5,dx,-hh,max(2,hh*.12),c[rr.randrange(1,7)])
def render():
 ls=backgrounds();im=ls['main'];stonepath(im);benchgarden(im);rink(im);monument(im);playhouse(im);auditorium(im)
 d=ImageDraw.Draw(im)
 for j,x in enumerate([119,271,436,574,732,808,1371,1490,1581,1765,1920,2024,2121,2610,2701]):
  for k in range(4):
   xx=x+k*4;spray(d,xx,gy(xx)+2,5,jade,.44+(j%3)*.12,xx)
 for x in [1401,1994,2675]:lampPost(d,x,gy(x),(.64 if x==1994 else .81))
 frontlayer(ls['front']);return ls
CAMS={'公园':'garden','池畔':'sun','莲岸':'water','冰场':'skates','纪念广场':'square','井灯基座':'lampfoot','铜掌':'hand','初照台':'lantern','连廊':'theatre','剧院':'foyer','露台':'look','放映机':'inside','观众席':'stalls','舞台':'stage'}
def compose(ls,n):
 x,y=pos(n);im=Image.new('RGBA',(480,270));cx,cy=N[n];chen=Image.open(BASE/'art/characters/chen/chen_oscar.png').convert('RGBA').crop((7*68,0,8*68,60))
 for k,s in S.items():
  if k=='front':
   actor=OUT/'skater_0.png'
   if actor.is_file(): im.alpha_composite(Image.open(actor).convert('RGBA'),(1068-x-30,781-y-52))
   im.alpha_composite(chen,(cx-x-28,cy-y-56))
  u,v=round(x*s),round(y*s);im.alpha_composite(ls[k].crop((u,v,u+480,v+270)))
 return im
def outfiles(ls):
 for k in S:sv(ls[k],OUT/(k+'.png'))
 book=dict(size=[W,H],spawn='garden',layers=[dict(name=k,speed=[s,s])for k,s in S.items()],nodes=N,paths=PTH,doors=[dict(at=a,to=b,entry=c)for a,b,c in [('garden','snow_spindle','park'),('square','snow_spindle','plaza'),('theatre','snow_spindle','tavern'),('foyer','snow_solarium','inside'),('inside','snow_solarium','foyer')]],effects=[])
 (OUT/'walk.json').write_text(json.dumps(book,ensure_ascii=False,indent=1))
 montage=Image.new('RGB',(480*3,270*math.ceil(len(CAMS)/3)),slate[1]);route=ls['main'].copy();d=ImageDraw.Draw(route)
 for e in PTH:line(d,e['points'],gold[12],4)
 for a,(x,y)in N.items():ell(d,x,y,6,6,rose[9])
 sv(route.resize((1392,464),Image.Resampling.NEAREST),PRE/'路线.png')
 for i,(cn,n)in enumerate(CAMS.items()):
  im=compose(ls,n);sv(im,PRE/('final_cam_'+cn+'.png'));montage.paste(im,(i%3*480,i//3*270))
  if cn=='池畔':sv(im.resize((1920,1080),Image.Resampling.NEAREST),PRE/'final_1920.png')
 sv(montage,PRE/'全区机位.png')

def promenade(im):
 d=ImageDraw.Draw(im)
 # A narrow visitor gallery crosses the two hands at a point where the old lamp is visible close-up.
 p=[(1710,451),(1790,449),(1835,453),(1865,470),(1883,493)]
 for a,b in zip(p,p[1:]):line(d,[(a[0],a[1]+4),(b[0],b[1]+4)],steel[2],8);line(d,[a,b],steel[8],2)
 for x,y in [(1711,451),(1749,450),(1789,449),(1834,453)]:
  line(d,[(x,y+3),(x,y-15),(x+1,y-18)],steel[4],3);ell(d,x+1,y-17,2,2,bronze[8])
 q=bez((1712,434),((1724,435),(1734,436),(1750,433)),((1768,434),(1773,436),(1790,432)),((1805,434),(1823,438),(1835,436)))
 line(d,q,steel[3],2)
 for x,y in [(1737,451),(1784,450),(1830,453)]:
  b=bez((x-18,y+5),((x-8,y+8),(x-4,y+19),(x+3,y+23)),((x+1,y+16),(x+5,y+8),(x+14,y+5)));fill(d,b,steel[4]);line(d,b[:17],bronze[6],2)
 # Foyers. One shutter is open, adjacent windows show rolled posters, a box office grille and a coat check.
 for x,typ in [(2190,0),(2295,1),(2367,2),(2500,3)]:
  b=gy(x)
  line(d,[(x-16,b-12),(x+16,b-12)],bronze[6],3)
  if typ==0:
   for j,h in enumerate([20,16,13,18]):
    line(d,[(x-11+6*j,b-14),(x-14+6*j,b-h-13)],lil[6+j%2],3)
  elif typ==1:
   for j in range(4):line(d,[(x-13+j*8,b-34),(x-13+j*8,b-15)],steel[6],2)
   fill(d,[(x-17,b-33),(x-7,b-44),(x+13,b-44),(x+16,b-37)],rose[4])
  elif typ==2:
   line(d,[(x-15,b-38),(x+15,b-39)],bronze[7],2)
   for k,c in enumerate([rose[4],lil[6],jade[5]]):
    u=x-9+k*9;fill(d,[(u,b-37),(u+3,b-33),(u+7,b-30),(u+5,b-15),(u-3,b-14),(u-3,b-28)],c)
  else:
   for y0,w in [(b-17,13),(b-21,10),(b-25,14)]:line(d,[(x-w,y0),(x+w,y0-1)],rose[6],3)
 # Ribbon ticket bracket and the pay window to its right.
 x,y=2430,gy(2430);p=bez((x-26,y-56),((x-27,y-69),(x-19,y-76),(x-16,y-78)))
 line(d,p,bronze[6],5);line(d,p[3:16],gold[9],2)
 for xx in [2154,2250,2386,2473,2555]:
  y0=gy(xx)-31
  q=bez((xx-2,y0+10),((xx-8,y0+5),(xx-13,y0+3),(xx-10,y0-1)));line(d,q,steel[2],3)
  ell(d,xx-10,y0-6,4,7,bronze[5]);ell(d,xx-10,y0-7,2,5,gold[11]);line(d,[(xx-14,y0-13),(xx-10,y0-15),(xx-6,y0-12)],steel[3],2)
 # Artist's film: a night train crosses the valley beneath the crescent. Wheels really rest on the trestle.
 x,y=3251,851
 q=bez((3199,863),((3226,856),(3246,854),(3276,854)),((3293,855),(3307,856),(3321,858)));line(d,q,lil[5],3)
 for u in [3216,3234,3253,3270,3294,3310]:
  z=min(q,key=lambda a:abs(a[0]-u))[1];line(d,[(u,z),(u+1,875),(u+8,869)],lil[5],2)
 for j in range(3):
  u=x-26+17*j;v=y+int(j==0)
  fill(d,[(u,v),(u+1,v-6),(u+3,v-8),(u+14,v-8),(u+15,v)],steel[3])
  for k in [3,7,11]:line(d,[(u+k,v-6),(u+k+1,v-6)],gold[10],2)
  ell(d,u+3,v+1,2,2,slate[3]);ell(d,u+12,v+1,2,2,slate[3])
 for k in range(4):
  q=bez((3352+9*k,821-k*4),((3355+9*k,818-k*4),(3356+9*k,818-k*4),(3358+9*k,819-k*4)),((3361+9*k,816-k*4),(3363+9*k,816-k*4),(3364+9*k,817-k*4)));line(d,q,lil[6])
 # The projection lens and crank, including the gate operator's turning hand.
 x,y=2898,rooms(2898)
 ell(d,x+22,y-74,4,5,bronze[3]);ell(d,x+23,y-74,2,3,gold[11])
 line(d,[(x-13,y-67),(x-21,y-64),(x-20,y-58),(x-25,y-58)],bronze[7],2)
 for dx in (-11,-5,1):line(d,[(x+dx,y-78),(x+dx+1,y-73)],steel[6],2)
 for dx in [-46,-28]:line(d,[(x+dx,y-18),(x+dx,y)],steel[3],3)
 line(d,[(x-50,y-19),(x-24,y-19)],bronze[7],4);person(d,x-36,y-21,.88,0,'stand',1,0)
 line(d,[(x-35,y-48),(x-31,y-54),(x-24,y-58)],steel[6],3);ell(d,x-24,y-58,2,2,bronze[8])

def skyline(im):
 d=ImageDraw.Draw(im);q=ramp('878295','aa9bab','c0adba','d7bfc0','e4cbc1');r=random.Random(724)
 # Airy upper city, only above the high spectator walk. The last reaches of the old aqueduct actually touch the far bank.
 bank=bez((577,282),((605,278),(612,246),(638,234)),((657,223),(668,223),(688,224)))
 fill(d,bank+[(1020,223),(1020,296),(577,296)],q[5])
 for i,(x,b,w,h) in enumerate([(671,228,83,47),(740,231,111,71),(819,225,52,78),(863,225,118,58),(956,227,76,99),(1015,232,77,47)]):
  base=bez((x-w*.6,b),((x-w*.51,b-11),(x-w*.29,b-17),(x-w*.20,b-22)),((x+w*.15,b-24),(x+w*.37,b-16),(x+w*.55,b)))
  fill(d,base+[(x+w*.49,291),(x-w*.54,292)],q[5])
  p=bez((x-w*.47,b-12),((x-w*.48,b-h*.72),(x-w*.30,b-h),(x-w*.04,b-h*.95)),((x+w*.24,b-h*.98),(x+w*.31,b-h*.77),(x+w*.45,b-17)))
  fill(d,p,q[4+i%2]);line(d,p[:29],q[8],2)
  for j in range(4):
   xx=x-w*.34+j*w*.18
   line(d,[(xx,b-20),(xx+2,b-h*.56)],q[5],3);line(d,[(xx+3,b-h*.49),(xx+5,b-h*.52)],q[10],2)
  if i%2:
   a=bez((x-w*.41,b-h*.48),((x-w*.1,b-h*.57),(x+w*.22,b-h*.54),(x+w*.39,b-h*.50)));line(d,a,q[3],3);line(d,a[:19],q[8])
   for k in [-1,1]:
    xx=x+k*9;line(d,[(xx,b-h+13),(xx+k*2,b-h-10-i*2)],q[5],2)
 for x,y in [(703,214),(781,210),(895,202)]:
  p=bez((x-25,y-2),((x-17,y-11),(x+1,y-13),(x+26,y-5)));line(d,p,q[4],4)
  for j in [-13,0,14]:line(d,[(x+j,y-6),(x+j+1,255)],q[5],3)
def second(im):
 d=ImageDraw.Draw(im);x,y=1648,436
 # Kerosene reservoir, worn thumbwheel and a tiny wick. Glass shows only short inner highlights.
 oval=bez((x-20,y-13),((x-20,y-19),(x-11,y-23),(x+1,y-22)),((x+13,y-23),(x+21,y-20),(x+22,y-12)))
 fill(d,oval+[(x+20,y-8),(x-20,y-8)],bronze[5]);line(d,oval[:31],bronze[8],2)
 ell(d,x-1,y-23,9,3,bronze[3]);line(d,[(x-1,y-24),(x-1,y-29)],bronze[2],3)
 flame=bez((x-2,y-25),((x-13,y-34),(x-6,y-38),(x-5,y-44)),((x-6,y-48),(x-3,y-54),(x+2,y-58)),((x+1,y-47),(x+10,y-42),(x+6,y-34)),((x+5,y-30),(x+2,y-27),(x-2,y-25)))
 fill(d,flame,gold[10]);line(d,flame[:12],gold[8],2)
 q=bez((x-2,y-28),((x-6,y-34),(x,y-40),(x+1,y-45)),((x+5,y-35),(x+3,y-30),(x-2,y-28)));fill(d,q,rgb('fff1bc'))
 for l0,h in [(-21,16),(-18,7),(20,11)]:line(d,[(x+l0,y-66),(x+l0-2,y-60),(x+l0-2,y-60+h)],gold[11],2 if l0==-21 else 1)
 for j,(u,v)in enumerate([(1616,428),(1679,428),(1626,359),(1669,359)]):
  ell(d,u,v,2,2,bronze[2]);ell(d,u-1,v-1,1,1,bronze[9])
 # Old offering panel sits on the wide foot, separate from its public gate.
 p=bez((1560,665),((1567,658),(1578,656),(1594,656)),((1613,657),(1645,646),(1671,647)),((1678,648),(1679,652),(1675,659)),((1642,668),(1608,677),(1562,678)))
 fill(d,p,bronze[4]);line(d,p[:45],bronze[8],2)
 for j in range(5):
  u=1571+18*j;v=670-j*2
  ell(d,u,v-4,3,3,bronze[8]);fill(d,[(u-4,v+1),(u-3,v-1),(u,v-2),(u+4,v),(u+5,v+3),(u-4,v+4)],bronze[7])
  if j<4:line(d,[(u+5,v+2),(u+13,v-3)],bronze[7],2)
 # Offerings are attached to the low tray rather than spread across the walk.
 for j,(a,b)in enumerate([(1501,gy(1501)),(1555,gy(1555)),(1719,gy(1719))]):
  for k in range(5):
   u=a+(k-2)*3;v=b-8-(k*7)%12;line(d,[(a,b-1),(u,v)],jade[4],2);c=(lil,rose,gold)[(j+k)%3]
   fill(d,[(u-4,v),(u-2,v-4),(u,v-1),(u+3,v-4),(u+3,v),(u,v+3)],c[7+k%3])
  line(d,[(a-9,b),(a+10,b-1)],bronze[5],3)
 # Slatted warm-air dryer. Drainpipe curves into the wall below the ice.
 x=877;b=gy(x)
 for u in (-23,25):
  fill(d,[(x+u-3,b),(x+u-2,b-9),(x+u+2,b-9),(x+u+5,b+1)],steel[4])
 line(d,[(x-24,b-12),(x+25,b-12)],bronze[6],4);line(d,[(x-22,b-14),(x+13,b-14)],bronze[9],2)
 pipe=bez((919,798),((910,800),(926,811),(920,816)),((916,820),(905,817),(905,826)),((904,832),(895,835),(888,834)));line(d,pipe,steel[2],5);line(d,[(a-1,v-1)for a,v in pipe[2:46]],bronze[7],2)
 # A heated glasshouse can be seen through the western trees, with an irrigation gantry inside.
def warmhouse(im):
 d=ImageDraw.Draw(im);pal=near_pal(.57)
 for u,y,w,h in [(128,432,137,83),(421,441,222,122),(987,440,254,154)]:
  arch=bez((u,y),((u+3,y-h*.72),(u+w*.26,y-h),(u+w*.51,y-h)),((u+w*.83,y-h*1.02),(u+w*.98,y-h*.54),(u+w,y)))
  for off in (1,w-1):
   line(d,[(u+off,y),(u+off,443)],pal[4],3)
   line(d,[(u+off-3,443),(u+off+4,443)],pal[5],2)
  q=bez((u+3,y-2),((u+w*.23,y-h*.50),(u+w*.43,y-h*.72),arch[35]));line(d,q,pal[7],2)
  q=bez((u+w*.17,y-h*.43),((u+w*.41,y-h*.57),(u+w*.64,y-h*.58),(u+w*.93,y-h*.34)));line(d,q,pal[4],2)
  for j in range(3):
   x=u+w*(.27+.20*j);v=y-h*(.43+.02*j);line(d,[(x,v),(x,v+7+j*2)],pal[4])
   fill(d,[(x-5,v+7+j*2),(x+6,v+7+j*2),(x+3,v+12+j*2),(x-2,v+12+j*2)],pal[4]);spray(d,x,v+8+j*2,5,pal,.29,round(x))
def extra_assets(ls):
 # Two poses of one public-rink skater. The built-in still uses the same pose at the start of the glide.
 for j in (0,1):
  a=Image.new('RGBA',(61,56));d=ImageDraw.Draw(a);person(d,30,52,.93,2,'skate',1,4)
  if j:
   line(d,[(25,31),(19,30),(13,26)],lil[6],3);line(d,[(36,43),(39,48),(44,47)],slate[3],3);line(d,[(37,50),(45,49),(48,47)],ice[9],2)
  sv(a,OUT/('skater_'+str(j)+'.png'))
 # Power blackouts leave the real suspension and the unlit glass sphere in place.
 far=ls['far'].copy();d=ImageDraw.Draw(far);x,y=262,199
 ell(d,x,y,40,40,slate[4]);ell(d,x-2,y-1,36,36,steel[4])
 for dx,dy,ww in [(-15,-15,5),(16,6,3),(-21,-2,2)]:line(d,[(x+dx,y+dy),(x+dx-2,y+dy+ww)],steel[6],2)
 for j in (-1,1):
  line(d,bez((x+j*31,y-24),((x+j*45,y-2),(x+j*40,y+33),(x+j*16,y+40))),bronze[4],2)
 cap=bez((x-46,y-12),((x-40,y-29),(x-28,y-39),(x-17,y-41)),((x-2,y-46),(x+29,y-42),(x+44,y-17)),((x+48,y-8),(x+44,y-8),(x+40,y-11)))
 fill(d,cap+[(x+22,y-26),(x+4,y-32),(x-23,y-30)],slate[4]);line(d,cap[:42],steel[6],2)
 sv(far,OUT/'far_poweroff.png')
def finish(ls):
 # Thin leaves can cross the canvas margin twice or touch a sloping bank only on the diagonal.
 # Three isolated leaf tips and the rooted ends at the two left boundaries were checked on the alpha plane.
 for k,boxes in [('mid',[(1434,616,1435,617),(464,614,464,614)]),('main',[(0,898,3,903),(0,904,0,905)]),('front',[(0,1237,14,1243)])]:
  d=ImageDraw.Draw(ls[k])
  for box in boxes:d.rectangle(box,fill=(0,0,0,0))
 skyline(ls['far']);warmhouse(ls['midfar']);promenade(ls['main']);second(ls['main']);extra_assets(ls);return ls
if __name__=='__main__':outfiles(finish(render()))
