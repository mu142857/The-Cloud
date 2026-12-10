"""雪原 · 灯骨湖。2026-12-07。选很亮稿。阴天的冷丁香从右侧冰裂穿下来，矿灯只给很小的一点暖光。
主形是被挖空的斜脉，断面卷着多次冻融的厚边。横过整座湖的冰肋既是路线，也是低洞的顶。
从远到近是冰中散光、深层洞影、采空斜墙、封冻湖、断层近肩、可走夹层和临镜冰锥。
指定 AI Oscar Python -B tools/snow_deepvein_art.py --design / --thumbs / --preview / --check。
"""
from pathlib import Path
import sys,math,json,hashlib,shutil
from random import Random
from PIL import Image,ImageDraw,ImageFont
import numpy as np
sys.path.insert(0,'/Users/jiamulin/Desktop/程序programs/AI Oscar')
import oscarkit
from oscarkit.palette import from_lch, to_lab, oklab_to_srgb
from oscarkit.checks import check_image,report
from snowfield_art import chen_frame
R=Path(__file__).resolve().parents[1];A=R/'art'/'snow_deepvein';P=A/'_preview';D=A/'_design';SC=P/'selfcheck'
W,H=7040,1260
speeds=dict(sky=0.,ridge=.06,far=.18,midfar=.38,mid=.62,main=1.,front=1.4)
def dims(k):
 s=speeds[k];return (480+math.ceil((W-480)*s),270+math.ceil((H-270)*s))
def blank(k):return Image.new('RGBA',dims(k))
def save(i,f):
 f.parent.mkdir(exist_ok=True,parents=True)
 assert f.relative_to(R).as_posix() not in json.loads((R/'art/手改清单.json').read_text())['files']
 i.save(f)
def col(l,c,h):return tuple(map(int,from_lch(l,c,h)))
def ramp(a,b,n):
 la=to_lab(a);lb=to_lab(b)
 return [tuple(map(int,c)) for c in oklab_to_srgb(np.linspace(la,lb,n))]
def mix(a,b,t):return tuple(map(int,oklab_to_srgb(np.asarray([to_lab(a)*(1-t)+to_lab(b)*t]))[0]))
def xy(p):return [(round(x),round(y)) for x,y in p]
def line(d,p,c,n=1):d.line(xy(p),fill=c,width=n)
def poly(d,p,c):d.polygon(xy(p),fill=c)
def ell(d,x,y,rx,ry,c):d.ellipse((round(x-rx),round(y-ry),round(x+rx),round(y+ry)),fill=c)
def arc(a,*runs,steps=28):
 out=[a]
 for b,c,z in runs:
  x,y=out[-1]
  for j in range(1,steps+1):
   t=j/steps;s=1-t
   out.append((s*s*s*x+3*s*s*t*b[0]+3*s*t*t*c[0]+t*t*t*z[0],s*s*s*y+3*s*s*t*b[1]+3*s*t*t*c[1]+t*t*t*z[1]))
 return out
def samp(ps,x):return np.interp(x,*np.array(ps).T)
def hgt(ps,x):return int(math.floor(float(samp(ps,x))+.5))
# Each branch is steeper than the continuation, so up and down select it in snow_spindle's directional graph.
road=[(0,404),(92,404),(200,404),(297,409),(369,428),(450,456),(500,465),(614,474),(706,503),(755,536),(840,559),(926,568),(1002,594),(1078,623),(1140,641),(1206,648),(1300,681),(1420,744),(1500,759),(1600,803),(1717,879),(1816,925),(1905,963),(1940,967),(2124,969),(2260,958),(2400,966),(2560,975),(2700,973),(2820,961),(2960,959),(3000,960),(3090,939),(3225,911),(3350,868),(3450,828),(3535,775),(3645,720),(3750,681),(3840,659),(3950,612),(4080,544),(4170,482),(4275,408),(4366,351),(4450,328),(4540,333),(4670,366),(4800,399),(4910,451),(5050,515),(5190,546),(5314,548),(5450,530),(5575,537),(5710,573),(5850,604),(5980,617),(6097,656),(6230,696),(6390,707),(6516,699),(6680,718),(6770,739),(6860,740),(6912,740),(7039,740)]
below=[(3000,960),(3065,1006),(3170,1064),(3284,1096),(3450,1110),(3550,1108),(3684,1102),(3750,1105),(3820,1105)]
above=[(4670,366),(4758,302),(4860,251),(4950,227),(5055,216),(5100,224),(5170,224)]
def gy(x):return hgt(road,x)
def roadpt(x):return x,gy(x)
keys=[('west',92),('return',500),('turn',840),('hoist',1140),('thaw',1600),('lake',1940),('needle',2400),('shore',2820),('fork',3000),('sill',3350),('vault',3750),('ice',4080),('crown',4450),('ledge',4670),('cut',5050),('hush',5450),('cave',5850),('crush',6230),('glow',6680),('east',6912)]
nodes={n:roadpt(x) for n,x in keys}
nodes.update(undercut=(3170,1064),lost=(3820,1105),flake=(4860,251),look=(5170,224))
def edge(a,b,p):
 x,x1=nodes[a][0],nodes[b][0]
 return dict(a=a,b=b,kind='walk',points=[nodes[a],*[t for t in p if x<t[0]<x1],nodes[b]])
paths=[edge(a[0],b[0],road) for a,b in zip(keys,keys[1:])]
paths.extend([edge('fork','undercut',below),edge('undercut','lost',below),edge('ledge','flake',above),edge('flake','look',above)])
def cpos(p):return max(0,min(W-480,p[0]-200)),max(0,min(H-270,p[1]-203))
cams={n:(*cpos(pt),pt) for n,pt in [('0',roadpt(200)),('300',roadpt(500)),('640',roadpt(840)),('吊运站',nodes['hoist']),('湖口',nodes['lake']),('冰湖',roadpt(2470)),('拱脚',nodes['fork']),('低洞',(3450,1110)),('旧衣',nodes['lost']),('斜脉',roadpt(3940)),('脊顶',nodes['crown']),('观冰檐',nodes['look']),('采空廊',roadpt(5490)),('东闸',nodes['east'])]}
def book():
 return dict(size=[W,H],spawn='west',nodes=nodes,paths=paths,doors=[dict(at='west',to='snow_orefold',entry='face'),dict(at='east',to='snow_orefold',entry='rift')],layers=[dict(name=k,speed=[s,s]) for k,s in speeds.items()],cameras=cams)
# Beneath the raised floor the substrate falls away. A gouged gallery remains open at the base.
bed=[p for p in road if p[0]<3000]+below+[(3960,1092),(4060,1036),(4190,944),(4247,788),(4300,643),(4380,492),(4450,328)]+[p for p in road if p[0]>4450]
belly=[(3000,960),(3090,964),(3230,956),(3400,936),(3580,883),(3715,822),(3810,788),(3900,775),(3960,791),(4060,911),(4130,974),(4190,964),(4340,791),(4450,328)]
wing=above+[(5201,236),(5150,268),(5040,298),(4900,327),(4780,346),(4670,366)]
roof=[(0,288),(150,218),(375,247),(480,218),(650,242),(865,340),(1050,336),(1200,370),(1340,460),(1520,516),(1730,516),(1990,432),(2350,422),(2800,410),(3130,515),(3310,503),(3520,406),(3920,216),(4300,71),(4620,106),(4820,42),(5170,20),(5500,215),(5720,294),(5950,392),(6190,466),(6450,388),(6670,474),(6810,523),(7040,599)]
# The initial diagram is kept in _design/布局_初版.png. R1 separates the functions of the gear and its anchors.
parts=[
 ('西闸洞',2,304,181,106,'工班入口，岩斗包住四道铁拱及门槛，外圈切面结冰'),
 ('内门扇',71,342,44,62,'斜开的铁合页门，嵌在第二圈内，露出深处的返矿通道'),
 ('归灯龛',223,358,68,52,'交班工人还灯的开口龛，旧轨顶盖咬进两根门柱，柱脚有卡钉'),
 ('左压顶',223,358,30,12,'铆在铁柱上的破轨'),('右压顶',251,358,38,13,'右边折向旧支柱，表面挂冰'),
 ('灯钩与凭条',233,372,46,23,'铜灯和一张未领走的还灯条压在槽边，余下的钩空着'),
 ('西锚',792,536,32,19,'埋入坡面的一对短钢桩夹着回索盘'),('回索',805,477,311,81,'钢缆承接矿斗，顶端搭上轮槽'),
 ('矿斗',965,545,64,40,'两只旧铁挂耳贴合上索，铆钉压板，磨光的倾倒唇'),
 ('吊站',1013,471,242,187,'废吊站嵌进岩基，无人居住。二层轮槽和三角支台压住底层称量室'),
 ('左斜腿',1053,498,74,122,'压实砂石下垫一块铸铁靴，顶端与轮轴架扣接'),
 ('主立柱',1134,496,32,154,'厚铸铁，脚下入独立沉台，压着机房'),('东侧斜撑',1147,513,61,137,'落入右侧铁靴，托住轮轴'),
 ('横枕',1037,552,193,23,'铸铁腹梁，两端有木塞，穿销联结三脚'),('轮槽',1095,471,71,71,'七辐轮、铁箍和棕色铜轴套，磨痕在倒矿侧'),
 ('磅房',1109,578,108,72,'夜班一人称矿，弧形旧轨顶棚压入桥墩，单一称量窗避开主柱'),
 ('磅窗',1121,593,67,33,'一整扇破旧弧面玻璃，共用一副窗框，导轨阻冰'),
 ('回缆落座',1142,475,210,237,'轮顶回落到东坡凹槽，坡脚钢锚固着下盘'),
 ('封冻湖岸',1800,922,1200,60,'多个岩滩从水中探出，平水面映出对岸冰肋'),
 ('测深座',2365,927,27,42,'断冰前的三条水位刻痕，铁杆落在基石孔中'),
 ('灯骨脊',3000,328,1451,647,'工人按硬矿留下连续桥面，顶端合入右肩，下面被湖蚀成拱'),
 ('冰肋下缘',3210,780,767,196,'不同冰期的悬垂冰管，从有层理的湿壳生长'),
 ('低岸',3000,960,821,151,'低路绕到洞后，旧班组把物品收在背风的顶层冰壳下'),
 ('旧衣架',3711,1041,127,68,'两只旧雪橇靴撑起的原木架，无人居住。压在石窝之间'),
 ('挂衣绳',3719,1049,113,12,'压绳夹扣在两端木撑，从梁向下垂落'),
 ('双衣与手套',3736,1054,73,41,'棉衣用旧布补肩，短外套塞着手套，潮气压下一只衣角'),
 ('橇枕与旧灯',3718,1070,115,23,'用下横档托起油灯，另一盏已经熄了，地面有压痕'),
 ('观冰檐',4670,216,532,151,'上行至不稳定的残余硬壳，回身可见弧形回折面，上方望见悬索'),
 ('采空廊',5360,513,1250,208,'干冷矿槽过渡回有坡度的埋矿带，古老的采矿钉留在坡上'),
 ('暖矿排水',6822,645,52,95,'半埋在坡里的暖铜槽沿闸外的冻岩弯回来'),
 ('东闸',6820,640,183,108,'通往现役裂隙的排水口。右侧钢门未闭，水迹被脚步磨掉'),
]
def annotate(bg):
 d=ImageDraw.Draw(bg);font=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',13)
 rows=['# 灯骨湖 · 美术构件和接口','原始区域设计和六关布局先于绘画。首次放大检查时，原图只标出了整体构架，此表和分件引线在第一轮改画前补录。坐标为左上角与近似包络。','','|构件|x, y|包络|用途和材质、连接|','|---|---|---|---|']
 slots={}
 for j,(name,x,y,w,h,why) in enumerate(parts):
  rows.append(f'|{name}|{x}, {y}|{w} × {h}|{why}|')
  a=x+w//2;b=y+h//2;ix=round(a/500);rank=slots.get(ix,0);slots[ix]=rank+1
  u=max(14,min(W-146,ix*500-180+125*(rank%3)));v=max(15,min(H-23,[35,184,336,323,590,459,504,769,425,57,43,324,441,391,370][ix]+(rank//3)*39))
  if w<400:d.rectangle((x,y,x+w,y+h),outline='#e49097' if j%2 else '#7ed1d2',width=2)
  d.line((u+5,v+16,a,b),fill='#e2d5d0');ell(d,a,b,3,3,'#ffdf87')
  d.text((u,v),name,font=font,fill='white',stroke_width=2,stroke_fill='#282842')
 rows+=['','## 后层附着','|构件|所在层坐标|包络|用途和材质、连接|','|---|---|---|---|','|冰肋的对岸断端|midfar (887,258)|668 × 175|冻在岸台里的卷边夹层，直接照入 y=427 的反射面。|','|采空索道|mid (2910,75)|812 × 225|从观冰檐上能看到的旧采区。西侧钢锚扎入背坡，东侧搭在入壁轮座里。倒挂的余料斗系在双索之间。|','|旧衣洞对岸|mid (2160,580)|630 × 238|留有凿痕的低岸，守在废置的工人营地背后。|']
 (D/'设计.md').write_text(chr(10).join(rows)+chr(10))
 save(bg,D/'布局.png')
def design():
 bg=Image.new('RGB',(W,H),'#c1b7c8');d=ImageDraw.Draw(bg)
 poly(d,roof+[(W,0),(0,0)],'#675f78')
 poly(d,bed+[(W,H),(0,H)],'#494462')
 poly(d,[(x,y) for x,y in road if 3000<=x<=4450]+belly[::-1],'#7f8fae')
 poly(d,wing,'#7f8fae')
 for a,b,w,h in [(42,404,100,102),(226,406,65,48),(1022,641,236,173),(2365,964,27,39),(3722,1105,117,65),(6863,740,98,89)]:
  poly(d,[(a,b),(a+3,b-h*.73),(a+w*.37,b-h),(a+w*.88,b-h*.8),(a+w,b)],'#846265')
 for i,p in enumerate(paths):line(d,p['points'],'#ffe5ae' if i<19 else '#e3f5cf',5)
 for x,y in nodes.values():ell(d,x,y,6,6,'#efe0ca')
 save(bg,D/'布局.png');save(bg.resize((1760,315),Image.Resampling.NEAREST),D/'布局缩小.png')
 (A/'walk.json').write_text(json.dumps(book(),ensure_ascii=False,indent=2)+'\n')
 p=json.loads((A/'walk.json').read_text());yy=[y for pp in p['paths'] for x,y in pp['points']]
 assert max(yy)-min(yy)>=540 and len(p['doors'])==2
 length=lambda q:sum(math.dist(a,b) for a,b in zip(q,q[1:]))
 (D/'关卡.md').write_text(f"""# 灯骨湖 · 原尺寸布局验算

1. 由 walk.json 全部折点读得最高 y={min(yy)}，最低 y={max(yy)}，落差 {max(yy)-min(yy)}。两门水平相隔 6820，主路实长 {sum(length(p['points']) for p in paths[:19]):.1f}，主路自身 y=328..975。
2. 近岸拱脊 x=3000..4450，路面 y=328..960，向下的厚足延到 y=974。仅可走部分已有 1450×646。晨露出的身高约 51，拱长约 28 人。
3. 对岸浅骨从湖口镜头 (1740,764) 的 midfar 望见，主层近岸脚在 (2800,757)，顶为 (4250,125)。吊运站第一处指定观察位 (640,356) 的 main，脚下 (940,438)。
4. 西口至 1140 有收灯龛与吊站。1140..1940 坡下露出冰穹。1940..3000 湖岸平展。3000..4450 顺夹层攀升并有低洞。4450..5450 两条路分开，5450..6912 矿槽过渡到余热闸。
5. 吊站 236×173 与测深座 27×39 相差 {236*173/27/39:.1f} 倍，另有 65×48、117×65、98×89。分别是高台、下降坡、湖滩、拱底及东端洼地，轮廓与用途均不同。
6. 3000→4450 攀升 632，越过完整冰脊，看到采空口。4670→5170 的观冰檐最高处另升 150，能俯看下一重开掘台。3000 向下有旧衣洞，必须从实路返回。主路一直可按右，岔路先按下或上再按右，按左折回。
""")
if __name__=='__main__':
 for f in (D,P):f.mkdir(parents=True,exist_ok=True);(f/'.gdignore').touch(exist_ok=True)
 if '--design' in sys.argv:design();sys.exit()
 if '--annotate' in sys.argv:
  if not (D/'布局_初版.png').exists():shutil.copy2(D/'布局.png',D/'布局_初版.png')
  annotate(Image.open(D/'布局_初版.png').convert('RGB'));sys.exit()
def sketch(bright):
 # Quick colour studies on the lakeshore. The arch is deliberately simplified to one continuous outer mass.
 b=.072 if bright else -.035
 t=[col(.22+i*.071+b,.035+(.018 if i in [4,5,6] else 0),269+i*5) for i in range(9)]
 i=Image.new('RGBA',(480,270),t[8]);d=ImageDraw.Draw(i)
 for j in range(4):
  p=[(x,42+20*j-26*math.cos(x/89+j)-37*math.sin(x*.022+j*.57)) for x in range(-1,484,9)]
  poly(d,p+[(482,-1),(-1,-1)],t[7-j])
 for j,x in enumerate((-12,89,169,370,435)):
  h=[82,55,32,51,101][j];poly(d,[(x-61,145),(x-23,123),(x,145-h),(x+9,153-h),(x+56,145)],t[6])
 poly(d,[(0,143),(479,143),(479,269),(0,269)],t[5]);d.line((84,143,402,143),fill=t[7])
 top=arc((63,143),((152,149),(219,44),(411,39)))
 low=arc((411,62),((214,66),(227,141),(199,143)))
 poly(d,top+low,t[3]);line(d,top[3:24],t[7],3)
 for x,y,h in [(271,86,25),(283,80,46),(309,77,21),(320,75,14),(353,67,34)]:
  poly(d,[(x-9,y-5),(x+3,y-11),(x,y+h)],t[6])
 for x,y,w in [(281,150,63),(120,171,43),(342,178,72),(222,166,73),(320,190,158)]:
  line(d,[(x-w//2,y),(x+w//2,y)],t[6],2)
 poly(d,[(0,180),(94,197),(185,203),(271,203),(398,182),(480,171),(480,270),(0,270)],t[1])
 poly(d,[(0,178),(120,198),(200,201),(270,201),(401,179),(480,170),(480,183),(250,211),(143,207),(0,185)],t[5])
 poly(d,[(347,190),(366,160),(375,176),(403,135),(401,168),(426,157),(413,190)],t[3])
 i.alpha_composite(Image.fromarray(chen_frame(7)),(172,147))
 return i.convert('RGB')
if __name__=='__main__' and '--thumbs' in sys.argv:
 for key in ('mid','bright'):save(sketch(key=='bright'),P/'thumbs'/('thumb_'+key+'.png'))
 sys.exit()

# Chosen after the two independent lake studies. Ice inherits snowfield day: pale lilac above a dark indigo bed.
rock=ramp(col(.198,.046,271),col(.683,.048,323),13)
lith=ramp(col(.250,.045,275),col(.846,.035,326),16)
cold=ramp(col(.274,.062,274),col(.896,.025,279),17)
ice=ramp(col(.397,.073,282),col(.937,.025,306),17)
mineral=ramp(col(.304,.074,277),col(.839,.057,246),15)
ore=ramp(col(.251,.045,285),col(.70,.061,28),12)
wood=ramp(col(.235,.036,279),col(.658,.048,19),12)
gold=ramp(col(.366,.054,13),col(.844,.099,75),10)
steel=ramp(col(.204,.048,266),col(.668,.035,251),12)
def vals(arr,p):
 return np.array(p,dtype=np.uint8)[np.clip(np.rint(arr).astype('i2'),0,len(p)-1)]
def field(w,h,xstep,ystep,seed):
 rng=np.random.default_rng(seed)
 arr=rng.integers(0,256,(max(2,round(h/ystep)),max(2,round(w/xstep))),np.uint8)
 return np.asarray(Image.fromarray(arr).resize((w,h),Image.Resampling.BICUBIC),dtype='f')/127.5-1
def continuous(x,y,dx,dy,seed):
 # Coarse continuous lattice sampled in world coordinates so adjacent working buffers share their boundary.
 grid=np.random.default_rng(seed).uniform(-1,1,(263,607)).astype('f')
 u=x/dx;v=y/dy;i=np.floor(u).astype(int);j=np.floor(v).astype(int);a=u-i;b=v-j
 a=(a*a*(3-2*a)).astype('f');b=(b*b*(3-2*b)).astype('f');i%=605;j%=261
 return (1-b)*((1-a)*grid[j,i]+a*grid[j,i+1])+b*((1-a)*grid[j+1,i]+a*grid[j+1,i+1])
def drift(n,scale,amp,seed):return field(n,1,scale,1,seed)[0]*amp
def trace(fun,x1,x2):return [(x,round(fun(x))) for x in range(x1,x2+1)]
def shell(im,pts,c,direction=1):
 d=ImageDraw.Draw(im);b=im.height if direction==1 else 0
 poly(d,list(pts)+[(pts[-1][0],b),(pts[0][0],b)],c)
def paint(im,pts,pal,mode,seed,extra=0):
 # Localised material. Soft shear in the long fissures, scooped fracture planes and the underside of old compacted snow.
 pts=xy(pts);x0=max(0,min(x for x,y in pts)-1);y0=max(0,min(y for x,y in pts)-1);w=min(im.width,max(x for x,y in pts)+2)-x0;h=min(im.height,max(y for x,y in pts)+2)-y0
 if min(w,h)<1:return
 a=Image.new('L',(w,h));poly(ImageDraw.Draw(a),[(x-x0,y-y0) for x,y in pts],255)
 # Work stripwise for large exposed surfaces.
 for xa in range(0,w,680):
  length=min(w-xa,680);sx=x0+xa
  m=np.asarray(a.crop((xa,0,xa+length,h)))>0
  if not m.any():continue
  yy,xx=np.ogrid[:h,:length];x=(xx+sx).astype('f');y=(yy+y0).astype('f')
  k=seed
  # Analytic fields remain continuous at a tile edge. The fine colour changes are restricted to areas of broken stone.
  A0=np.sin(x*.027+y*.017+seed);A1=np.cos(x*.012-y*.039+seed*.56)
  z=x+.24*y+10*A1+3*np.sin(y*.081+x*.063);g=y+.19*x+9*A0+3*np.sin(x*.061)
  grain=continuous(x,y,9,14,k);pool=continuous(x,y,41,67,k+34)
  if mode=='rock':
   val=4.65+1.17*A1+.9*A0+.87*pool+.30*grain+np.sin(g/7)*.29
   val+=np.where((g%33)<2.3,-.42,0)+np.where((z%62)<7,.68,0)
  elif mode=='ice':
   val=8.46+1.30*A1+.54*A0+1.08*pool+.39*grain
   u=(z+2.2*grain+1.4*pool)%34;val+=np.where(u<3.5,1.2,np.where(u<9,-.2,-.89))
  elif mode=='wall':
   val=6.9+1.04*A0+1.42*A1+1.16*pool+.27*grain-.41*np.sin(g/9)
  else:
   val=5.1+1.32*pool+.5*A0+.5*A1+.29*grain-.43*np.sin(z/13)
  if len(pal)!=13:val*=len(pal)/13
  q=np.empty((h,length,4),'u1');q[:,:,:3]=vals(val+extra,pal);q[:,:,3]=m*255
  im.alpha_composite(Image.fromarray(q),(sx,y0))
def hillside(im,profiles,colors,seed,roof=False):
 rng=Random(seed);w,h=im.size;x=np.arange(w);b=0 if roof else h
 for j,p in enumerate(profiles):
  n=samp(p,x)+drift(w,38,9,seed+3*j)+drift(w,9,2.7,seed+3*j+1)
  shell(im,list(zip(x,n)),colors[j],-1 if roof else 1)
def mist():
 i=blank('sky');w,h=i.size;y,x=np.mgrid[:h,:w]
 z=.42+.22*np.sin(x*.007-1.46)+.15*np.cos(y*.024-2.7)+.15*field(w,h,134,88,127)+.032*field(w,h,27,23,6)
 c=ramp(col(.646,.047,286),col(.977,.025,333),32)
 return Image.fromarray(vals(z*29+2,c)).convert('RGBA')
def firstice(im):
 w,h=im.size;r=Random(391);d=ImageDraw.Draw(im)
 # Deepest caves are holes between massive unsupported-in-view vaults, anchored above and below the frame.
 v=ramp(col(.682,.046,287),col(.925,.032,323),9)
 hillside(im,[[(-2,95),(111,141),(238,64),(304,96),(401,27),(505,55),(624,150),(760,103),(900,67)],[(-1,49),(92,117),(167,54),(266,72),(370,7),(470,24),(632,83),(830,58),(900,39)]],[v[5],v[3]],27,True)
 for x,y,w0 in [(87,96,57),(148,65,22),(254,82,34),(509,49,54),(600,89,42),(707,92,29),(790,67,24)]:
  p=arc((x-w0,-4),((x-w0*.6,74),(x-10,y-10),(x,181)),((x+4,230),(x-26,273),(x-53,h)))+[(x+w0+37,h)]
  p+=arc((x+w0+37,h),((x+13,219),(x+8,179),(x+19,119)),((x+30,60),(x+w0+22,48),(x+w0+40,-4)))
  poly(d,p,v[4]);line(d,p[11:32],v[5],3)
 hillside(im,[[(-1,133),(112,98),(206,184),(302,247),(390,149),(490,191),(600,136),(730,163),(880,98)],[(-1,196),(186,156),(215,255),(352,197),(480,240),(585,172),(710,220),(880,200)]],[v[5],v[2]],440)
def taper(d,pts,widths,c,hi=None):
 for j,(a,b) in enumerate(zip(pts,pts[1:])):
  xx,yy=a;dx=b[0]-xx;dy=b[1]-yy;l=max(.01,math.hypot(dx,dy));nx,ny=dy/l,-dx/l
  w1=widths[j]*.5;w2=widths[j+1]*.5
  p=[(xx-nx*w1,yy-ny*w1),(xx+nx*w1,yy+ny*w1),(b[0]+nx*w2,b[1]+ny*w2),(b[0]-nx*w2,b[1]-ny*w2)]
  poly(d,p,c)
  if hi:line(d,p[1:3],hi)
def pendant(d,x,y,h,w,pal,seed):
 # Dissolved bases spread, the ends pinch in two steps. Never leave a loose ice flake below the tip.
 r=Random(seed);sl=r.uniform(-.12,.125)*h
 p=[(x-w*.65,y-2),(x+w*.55,y-3),(x+w*.38,y+.14*h),(x+w*.24+sl*.54,y+.59*h),(x+w*.09+sl*.85,y+h*.9),(x+sl,y+h),(x+sl*.72-w*.13,y+h*.75),(x-w*.37+sl*.3,y+h*.28)]
 poly(d,p,pal[2]);poly(d,[p[1],p[2],p[3],p[5],(x+sl*.52,y+h*.42),(x+w*.11,y)],pal[4])
 poly(d,[p[0],(x-w*.2,y),(x-w*.12+sl*.4,y+h*.39),p[-2],p[-1]],pal[1])
 if w>=9:line(d,[(x+1,y+h*.12),(x+sl*.42,y+h*.47),(x+sl*.59,y+h*.58)],pal[3])
def tooth(d,x,y,h,w,dx,pal,r):
 # Asymmetrically split prismatic blade with one milky cleaved tip.
 a=(x-w*.57,y+3);b=(x-w*.49+dx*.59,y-h*.62);t=(x+dx,y-h);u=(x+w*.35+dx*.76,y-h*.75);z=(x+w*.61,y+4);k=(x+dx*.61+w*.09,y-h*.60);lo=(x+w*.15,y+2)
 poly(d,[a,b,t,u,z],pal[2]);line(d,[b,t,u],pal[3]);poly(d,[a,b,k,lo],pal[1]);poly(d,[t,k,b],pal[3]);poly(d,[t,u,k],pal[5]);poly(d,[k,u,z,lo],pal[3])
 if h>29:
  mid0=(x+dx*.43+w*.11,y-h*.51)
  poly(d,[mid0,(x+dx*.57+w*.25,y-h*.47),(x+dx*.39+w*.22,y-h*.31),(x+dx*.42+w*.10,y-h*.39)],pal[4])
  line(d,[k,(x+dx*.3+w*.10,y-h*.34),(x+w*.13,y-h*.16)],pal[4],max(1,int(w*.05)))
  poly(d,[(x-w*.23+dx*.34,y-h*.39),(x-w*.04+dx*.24,y-h*.21),(x-w*.16+dx*.43,y-h*.44)],pal[2])
def cluster(d,x,y,h,seed,pal=None):
 r=Random(seed);ps=pal or [mineral[k] for k in [1,4,6,8,11,13]]
 buds=r.randrange(3,7)
 for j in range(buds):
  f=r.uniform(-.47,.48);l=h*r.uniform(.31,.97)*(1-abs(f)*.88)
  tooth(d,x+h*f*.58,y,max(5,l),max(4,l*r.uniform(.23,.55)),f*h*.66+r.uniform(-.12,.16)*h,ps,r)
 if h>24:tooth(d,x,y,h,h*.26,h*r.uniform(.00,.24),ps,r)
def farwall(im):
 w,h=im.size;d=ImageDraw.Draw(im)
 pal=ramp(col(.552,.057,280),col(.832,.042,318),10)
 hillside(im,[[(-5,83),(113,74),(172,120),(260,126),(360,172),(445,109),(571,132),(660,82),(749,94),(882,64),(961,19),(1099,90),(1205,77),(1316,125),(1544,149),(1710,74)]],[pal[6]],368,True)
 for j,(x,wt,y,sag) in enumerate([(18,76,188,26),(164,57,232,-22),(292,34,257,4),(428,58,295,-42),(614,49,301,24),(721,32,287,-17),(852,107,270,-47),(1108,51,234,36),(1242,74,265,-27),(1456,64,278,15),(1619,90,289,-24)]):
  p=arc((x-wt*1.57,-2),((x-wt*1.9,48),(x-wt*.54,87),(x-wt*.36+sag,146)),((x-wt*.29+sag,197),(x-wt*.79,y-38),(x-wt*1.3,y+54)))
  b=arc((x+wt*1.12,y+54),((x+wt*.75,y-31),(x+wt*.25+sag,182),(x+wt*.24+sag,142)),((x+wt*.17+sag,110),(x+wt*1.5,61),(x+wt*1.68,-2)))
  poly(d,p+[(x-wt*2.6,h),(x+wt*1.91,h)]+b,pal[(j*5)%3+2]);line(d,b[10:44],pal[6],4)
  for dx in [-wt*.2,wt*.15]:
   q=arc((x+dx+sag*.41,63),((x+dx+sag*1.59,120),(x+dx+sag*.49,176),(x+dx+sag*.7,201)))
   taper(d,q,[3*math.sin(j/28*math.pi)+.25 for j in range(29)],pal[4])
 hillside(im,[[(-1,211),(180,193),(360,236),(510,297),(706,271),(929,247),(1035,208),(1132,189),(1320,246),(1665,209)]],[pal[4]],155)
 # Long abandoned stopes in the right flank, one free face facing the pale ice.
 for x,y,w0 in [(53,191,123),(209,207,98),(708,249,85),(971,179,118),(1195,213,197),(1400,243,107)]:
  pp=arc((x,y+17),((x+19,y+1),(x+w0*.25,y),(x+w0*.46,y-1)),((x+w0*.66,y-1),(x+w0*.9,y-12),(x+w0,y-21)))
  shoulder=arc(pp[-1],((x+w0+12,y+9),(x+w0+23,y+34),(x+w0+82,y+53)))
  foot=arc((x-36,y+55),((x-17,y+33),(x-22,y+44),pp[0]))
  poly(d,pp+shoulder+[(x+w0+106,h),(x-105,h)]+foot,pal[3]);line(d,pp[5:51],pal[6],2)
  for i in range(2):
   a=x+w0*(i*.36+.12);b=y+10-i*3;wr=w0*(.27+.09*i)
   cut=arc((a-14,b+10),((a+1,b+6),(a-2,b-4),(a+13,b-3)),((a+wr*.84,b-5),(a+wr,b-14),(a+wr,b+5)))
   poly(d,cut,pal[2-i%2]);line(d,cut[12:37],pal[4],2)
   line(d,[(a+1,b+11),(a+wr*.52,b+8),(a+wr+14,b+7)],pal[4],2)
def ice_lake(im):
 w,h=im.size;d=ImageDraw.Draw(im);r=Random(871);lake=427
 ver=ramp(col(.412,.065,277),col(.846,.051,305),12);chine=ramp(col(.491,.082,270),col(.920,.035,295),10)
 def sl(x):return (x-200)*.38+200
 linepts=[(round(sl(x)),round((y-203)*.38+168)) for x,y in bed]
 val=np.round(samp(linepts,np.arange(w))+drift(w,19,13,418)+drift(w,6,2.4,991)).astype(int)
 rampin=np.clip(np.minimum((np.arange(w)-617)/194,(1827-np.arange(w))/199),0,1)
 val=np.rint(val+np.maximum(0,lake+4-val)*rampin).astype(int)
 # A distant mixed ridge, with a continuous base below the water, under the later reflections.
 a=[(x,max(0,y)) for x,y in enumerate(val)]
 shell(im,a,ver[5])
 for u,v in [(9,593),(1591,2311),(2377,w-1)]:
  l=a[u:v]
  paint(im,l+[(v-1,h),(u,h)],ver,'wall',334+u,-.5)
  for t in [6,13,36,50]:
   p0=[(x,y+t+7*math.sin(.04*x+t*.24)) for x,y in l if x>u+39 and x<v-29]
   p0=[(x,max(y,val[x]+2)) for x,y in p0]
   taper(d,p0,[.1+(1+t%5)*math.sin(j/len(p0)*math.pi) for j in range(len(p0))],ver[5+t%4])
 q=[(x,y-1) for x,y in a];line(d,q,ver[7],3)
 for j,(x,wd,ht) in enumerate([(15,111,105),(287,94,126),(501,158,86),(715,189,136),(840,131,75),(1125,140,45),(1447,150,98),(1610,103,68),(1730,140,133),(2120,118,138),(2290,171,120),(2700,210,153)]):
  y=int(val[x]+10);ht=ht*.54 if x in (2120,2290) else ht;p=arc((x-wd,y+12),((x-wd*.22,y-14),(x-wd*.57,y-ht*.94),(x-wd*.10,y-ht)),((x+wd*.10,y-ht+8),(x+wd*.21,y-ht*.37),(x+wd*.39,y-ht*.36)),((x+wd*.87,y-ht*.39),(x+wd*.58,y),(x+wd,y+10)))
  flank=arc(p[-1],((x+wd*1.18,y+21),(x+wd*1.42,y+26),(x+wd*1.71,y+87)))
  paint(im,p+flank+[(x+2*wd,h),(x-wd*1.7,h),(x-wd*1.22,y+31)],ver,'wall',326+j,-2.3+j%3)
  for off in range(3):
   u=24+off*4;cut=[(aa-3*off,bb+17+9*off) for aa,bb in p[u:u+27]]
   taper(d,cut,[2.5*math.sin(t*.12)+.1 for t in range(len(cut))],ver[5+off%2])
  line(d,p[30:58],ver[7],3)
  for m in range(3):
   xx=x+r.randint(-wd//2,wd//2);yy=y-r.randrange(10,32);cluster(d,xx,y+4,r.randint(32,90),j*13+m,[ver[u] for u in [0,3,4,6,7,8]])
 # Windows through the far side of the seam. The pearly rim is widest above the fracture.
 crest=arc((871,432),((944,417),(960,396),(1037,368)),((1104,345),(1157,300),(1215,308)),((1290,316),(1359,342),(1405,383)),((1440,416),(1482,416),(1555,430)))
 soffit=arc((1381,432),((1345,409),(1323,366),(1254,359)),((1191,347),(1151,375),(1111,397)),((1079,410),(1074,428),(1053,433)))
 # The back of the bed is illuminated through webbed ice. Dye remains only on coarse strata near the two banks.
 slit=arc((1031,428),((1076,379),(1217,314),(1293,351)),((1333,375),(1354,412),(1397,435)))
 halo=ramp(col(.747,.050,279),col(.954,.031,321),14)
 paint(im,slit+[(1400,460),(1012,448)],halo,'ice',725,-1.35)
 for n,(x,y,ht,wd) in enumerate([(1110,424,19,29),(1150,438,43,31),(1153,440,20,82),(1341,436,56,28),(1302,438,26,24)]):
  tooth(d,x,y,ht,wd,4+7*n,[halo[v] for v in [0,1,3,5,8,11]],r)
 for h0,c in [(21,halo[4]),(14,halo[1]),(8,halo[0])]:
  pp=arc((1087,433),((1183,425-h0),(1213,432+h0*.61),(1251,428-h0*.37)),((1333,428-h0),(1369,430-h0*.2),(1396,434)))
  poly(d,pp+[(1403,452),(1028,452)],c)
 p=crest+soffit
 paint(im,p,ver,'rock',714,-.32)
 middle=arc((934,421),((1027,376),(1056,384),(1167,334)),((1232,309),(1350,367),(1401,405)))
 taper(d,middle,[1+9*math.sin(k/56*math.pi) for k in range(57)],chine[4]);line(d,middle[9:39],chine[6],3)
 for start,stop,off,width,k in [(13,40,6,4,5),(29,69,11,5,4),(56,83,6,4,8),(41,62,7,3,8),(72,94,15,4,5),(9,21,4,1,9)]:
  pp=[(x,y+off+1.6*math.sin(x*.083)) for x,y in crest[start:stop]]
  taper(d,pp,[.1+width*math.sin(t/(len(pp)-1)*math.pi) for t in range(len(pp))],chine[k])
 for k,h0,w0 in [(7,16,8),(11,26,16),(15,21,12),(18,37,21),(22,51,20),(25,29,21),(29,36,12),(35,24,12),(39,39,18),(46,20,13),(54,18,8),(60,17,8)]:
  x,y=soffit[k];pendant(d,x,y-6,h0,w0,[chine[v] for v in [0,2,4,6,7]],96+k)
 for i,j,w0,cv in [(10,46,3,7),(29,58,2,9),(59,78,3,8),(88,120,1,6)]:
  line(d,crest[i:j],chine[cv],w0)
 for j in [11,14,39,41,62,70,86]:
  x,y=crest[j];cluster(d,x,y+6,r.choice([16,23,39,49]),j,[chine[u] for u in (1,2,4,5,6,8)])
 # Frosted lake. Opaque only below the common level. Submerged shore on either side conceals both ends.
 x0=716;x1=1696;wid=x1-x0;hh=h-lake
 ref=np.asarray(im.crop((x0,0,x1,lake)));yy,xx=np.mgrid[:hh,:wid]
 mist=field(wid,hh,50,8,480);g=field(wid,hh,26,2.5,488)
 idx=np.clip(np.rint(xx+g*(2+.37*yy)+mist*4).astype(int),0,wid-1);idy=np.clip(lake-1-np.rint(yy*2.04+g*1.35).astype(int),0,lake-1)
 refl=ref[idy,idx]
 pal=ramp(col(.428,.059,274),col(.904,.038,313),23)
 refltone=16-yy*.114+1.4*mist+1.7*g+1.9*np.sin(xx/92)+1.22*np.cos(yy*.31+.003*xx)
 gleam=vals(refltone,pal);mask=refl[:,:,3]>0;amt=(mask*np.clip(np.rint((.57-.006*yy+.12*mist+.18*g)*8)/8,0,.62))[...,None]
 buf=np.rint(refl[:,:,:3]*amt+gleam*(1-amt)).astype('u1')
 im.paste(Image.fromarray(buf),(x0,lake))
 for j in range(119):
  x=r.randint(737,1668);y=lake+r.randint(1,86);width=r.choice([3,5,7,11,21])
  line(d,[(x-width,y),(x+width,y)],pal[r.choice([11,13,15,17,18,19])])
 for x,y,w0 in [(906,453,74),(999,470,64),(1133,440,49),(1281,463,69),(1444,442,143)]:
  p=[(x-w0,y+4),(x-w0//3,y+1),(x,y+3),(x+w0*.5,y-4),(x+w0*.85,y-1)]
  line(d,p,chine[6]);line(d,p[2:],chine[7]);line(d,[p[2],(x+9,y+7),(x+23,y+9)],chine[4])
 # Far edge of the basin is stone at both ends. A long gentle shore folds in over the rectangular water mask.
 for x,sg in [(718,1),(1693,-1)]:
  e=[(x+sg*a,lake+b) for a,b in [(-85,-74),(-10,-62),(17,-34),(43,-31),(63,-18),(96,-7),(120,-3),(133,2),(121,4),(75,5),(74,8),(19,11),(24,19),(95,26),(120,35),(114,41),(129,53),(173,73),(196,h-lake),(-86,h-lake)]]
  paint(im,e,ver,'rock',x,1)
  line(d,e[2:5],chine[6],2)
  for pos,wi,h0 in [(59,43,32),(77,34,22),(102,32,14),(136,24,6)]:
   boulder(d,x+pos*sg,lake+1,wi,h0,2,x+pos,ver)
  for pos,depth,wi in [(69,4,78),(96,10,43),(144,6,21),(115,26,41),(138,29,22)]:
   q=[(x+sg*pos,lake+depth),(x+sg*(pos+wi*.64),lake+depth+1),(x+sg*(pos+wi),lake+depth)]
   line(d,q,chine[7 if depth<15 else 5],1)
def arch_wall(im):
 w,h=im.size;d=ImageDraw.Draw(im);r=Random(739)
 # The middle walls are taller in narrow adits. In the lake basin they lift entirely out of the central sightline.
 raw=[(-2,156),(122,135),(284,199),(468,203),(558,163),(730,284),(865,274),(978,371),(1125,380),(1250,345),(1530,283),(1810,304),(2010,381),(2200,312),(2390,196),(2580,134),(2730,40),(3000,7),(3210,-16),(3360,102),(3630,201),(3911,318),(4100,297),(4320,356),(4590,378)]
 x=np.arange(w);linearr=np.rint(samp(raw,x)+drift(w,72,26,756)+drift(w,17,8,953)+drift(w,6,1.7,72)).astype(int)
 top=list(zip(x,linearr));cl=ramp(col(.386,.054,279),col(.707,.052,314),13)
 paint(im,top+[(w,-3),(-1,-3)],cl,'wall',556,-1)
 for j in range(0,w,25):
  if r.random()<.53:continue
  for k in range(r.randrange(3,9)):
   xx=j+r.randint(0,39)
   if xx>=w:continue
   y=int(linearr[xx]);ht=r.randint(18,58)
   pendant(d,xx,y-12,ht,r.randint(5,18),[cl[i] for i in [1,4,6,7,9]],3*xx)
 # Eroded columns with different clearances and a polished lip where the recess opens into daylight.
 for j,(x,rad,dx,base) in enumerate([(3,156,38,385),(362,66,-72,418),(657,111,-65,500),(946,105,71,615),(1184,95,-65,707),(2087,83,44,751),(2700,82,37,682),(2877,149,-66,568),(3298,79,47,452),(3790,101,15,643),(4084,96,-32,664),(4496,160,-33,695)]):
  y=int(linearr[x])-60;top0=min(-3,y-36)
  a=arc((x-rad*1.43,top0),((x-rad*1.14,y+85),(x+dx-rad*.46,y+47),(x+dx-rad*.34,y+(base-y)*.47)),((x+dx-rad*.32,base-30),(x-rad*.96,base-16),(x-rad*1.24,base+6)))
  b=arc((x+rad*1.53,base+17),((x+rad*.36,base-51),(x+dx+rad*.18,base-70),(x+dx+rad*.46,y+(base-y)*.48)),((x+dx+rad*.78,y+31),(x+rad*1.82,y+53),(x+rad*1.9,top0)))
  paint(im,a+[(x-rad*1.94,base+124),(x-rad*1.89,h),(x+rad*2.13,h),(x+rad*1.08,base+85)]+b,cl,'wall',559+j,-1.58)
  taper(d,b[5:42],[1+4*math.sin(k/36*math.pi) for k in range(37)],cl[8]);line(d,b[13:29],cl[10])
  for k in (1,2):
   q=[(u-rad*.14*k+3*math.sin(v/16+x),v-10-3*k) for u,v in b[12+k:32+k]]
   taper(d,q,[2+4*math.sin(z/19*math.pi) for z in range(20)],cl[6-k])
 # Narrow slice rather than a full wall behind the lower campsite.
 for x,y,ww,hh in [(269,298,91,43),(477,404,129,39),(842,459,143,51),(2774,378,102,40),(3240,344,150,65),(3497,393,211,53),(3730,423,158,51),(4059,496,142,67)]:
  p=arc((x-72,y+hh+51),((x+10,y+hh),(x+8,y+15),(x+30,y+8)),((x+ww*.62,y-9),(x+ww*.86,y+11),(x+ww+27,y+hh+4)),((x+ww+45,y+hh+21),(x+ww+59,y+hh+75),(x+ww+124,y+hh+84)))
  paint(im,p+[(x+ww+219,h),(x-219,h)],cl,'wall',x,-1.39);line(d,p[16:42],cl[8],2)
  y+=hh;ct=arc((x+2,y+5),((x+ww*.27,y-30),(x+ww*.42,y-11),(x+ww*.58,y-18)),((x+ww*.81,y-24),(x+ww*.74,y-28),(x+ww*.93,y+1)))
  poly(d,ct+[(x+ww*.64,y+4),(x+ww*.22,y+2)],cl[2]);line(d,ct[11:32],cl[7],2)
  for frac in [.28,.59,.78]:
   u=x+ww*frac
   line(d,[(u+4,hgt(ct,u+4)),(u,y+3)],cl[4],5)
  line(d,[(x-3,y+6),(x+ww*.37,y+5),(x+ww*.95,y+4)],cl[7],3)
  line(d,[(x+17,y+4),(x+ww*.24,y+4)],gold[4])
 for x,y,w0 in [(201,379,173),(601,492,156),(1022,606,230),(1256,710,186),(1850,750,124),(2508,789,153),(2852,461,203),(3240,416,213),(3724,494,187),(4276,601,289)]:
  q=arc((x-w0,y+50),((x-w0*.47,y+36),(x-w0*.32,y-50),(x-20,y-25)),((x+37,y-14),(x+w0*.64,y-9),(x+w0,y+28)))
  paint(im,q+[(x+w0*2.4,h),(x-w0*2,h)],cl,'wall',x,-1.79);line(d,q[24:46],cl[7],4)
  for k in range(4):
   xx,yy=q[r.randint(18,43)];cluster(d,xx,yy+7,r.randrange(15,57),x+k,[cl[v] for v in [1,3,5,7,8,10]])
 # A high saddle and a low one. The ore ropes are visible from the ice lip, vanishing into the right gallery.
 p=arc((2921,68),((3089,119),(3303,153),(3466,137)),((3542,141),(3658,126),(3728,76)))
 for off in [0,8]:
  line(d,[(x,y+off) for x,y in p],cl[2],2)
 for x in [2921,3728]:
  y=hgt(p,x);dirn=-1 if x<3100 else 1
  A0=(x-9,y-6);B0=(x+dirn*17,y+68);C0=(x+dirn*63,y+111)
  line(d,[A0,B0,C0],cl[2],9);line(d,[A0,B0],cl[6],2)
  line(d,[(x+dirn*41,y+67),B0,(x+dirn*48,y+77)],cl[2],5)
  boulder(d,*C0,42,31,2,x,cl)
  line(d,[(x-11,y-2),(x-53,y+140)],cl[3],7)
  for v,k in [(12,2),(7,5),(3,2)]:ell(d,x,y+3,v,v,cl[k])
 for x0,ww,hh in [(3044,30,14),(3193,37,24),(3250,23,17),(3460,33,26),(3627,32,18)]:
  yt=hgt(p,x0);b=yt+29
  for xx in [x0-5,x0+6]:
   line(d,[(xx,hgt(p,xx)),(xx,b)],cl[3],2);ell(d,xx,hgt(p,xx),3,3,cl[2])
  tilt=(x0%5)-2
  z=arc((x0-ww/2,b+tilt),((x0-ww*.37,b+hh*.94),(x0+ww*.29,b+hh*1.24),(x0+ww*.5,b-tilt-1)))
  poly(d,z,cl[2]);line(d,z[12:26],cl[4],2);line(d,[z[0],z[-1]],cl[5],3)
  line(d,[(x0-ww*.26,b+1),(x0-ww*.09,b+hh*.65),(x0+ww*.06,b+hh*.69)],cl[4],2)
  line(d,[(x0+ww*.29,b+1),(x0+ww*.14,b+hh*.45)],cl[3],3)
  for xx in (x0-5,x0+6):
   ell(d,xx,hgt(p,xx),1,1,cl[8])
   line(d,[(xx+1,hgt(p,xx)+2),(xx+1,b-2)],cl[6])
  for j in range(3):
   xb=x0+(j-1)*ww*.2
   boulder(d,xb,b,ww*.29,3+(j+x0)%5,3,x0+j,cl)
  line(d,[z[0],(x0,b-1),z[-1]],cl[8],2)
  line(d,z[17:25],cl[6],2)
  if x0%2:line(d,[z[0],(x0-ww*.16,b-4),(x0+4,b-6),z[-1]],cl[4],2)
 # Mine cuts strip the centre out of a folded shelf of ice.
 for x,y,w0 in [(3365,384,123),(3517,397,118),(3644,406,153)]:
  seam=arc((x-28,y+54),((x+26,y+50),(x+31,y+10),(x+64,y+9)),((x+w0*.89,y+2),(x+w0,y-23),(x+w0+41,y-21)))
  paint(im,seam+[(x+w0+64,y+14),(x+w0+100,y+95),(x+w0*1.8,h),(x-124,h)],cl,'rock',x,.45)
  taper(d,seam,[1+6*math.sin(t/56*math.pi) for t in range(57)],cl[7]);line(d,seam[27:43],cl[9],2)
  for off in [12,21,31]:
   line(d,[(u+off//4,v+off+2*math.sin(u*.06)) for u,v in seam[10:36+off//3]],cl[(off//6)%3+3],2)
  for u in [x+24,x+42,x+83]:
   yy=hgt(seam,u);taper(d,[(u,yy+5),(u+3,yy+22),(u-7,yy+38)],[4,3,0],cl[2])
def relief_strip(im,x0,top,bot,pal,seed,style='floor'):
 # Sheared lenticular bands. The top four pixels are always drawn against the same path that the player walks.
 top=np.asarray(top,'f');bot=np.asarray(bot,'f')
 for j in range(0,len(top),480):
  tt=top[j:j+480];bb=bot[j:j+480];z0=max(0,int(min(tt))-1);z1=min(im.height,int(max(bb))+3)
  if z1<=z0:continue
  h=z1-z0;w=len(tt);y=np.arange(z0,z1,dtype='f')[:,None];x=np.arange(x0+j,x0+j+w,dtype='f')[None,:]
  a=y-tt;b=bb-y;rel=np.clip(a/np.maximum(1,bb-tt),0,1)
  deep=continuous(x,y,61,22,seed);grain=continuous(x,y,15,6,seed+35)
  melt=y+.27*x+6*np.sin(x/41.)+11*np.cos(x/83.+y/71)+1.3*grain
  zz=np.sin(melt/13)+np.sin(melt/6.3+.16*np.sin(x/19))*0.4
  contact=2.4*np.exp(-np.maximum(0,a)/9.3)
  if style=='arch':
   m=x+.028*y+4*np.sin(.1*y)+.14*y*np.cos(.034*x);v=5.76+.8*deep+.38*grain+.54*zz+.67*np.cos(m/22)
   v+=contact+1.7*(b<6)+1.36*np.sin(np.clip(rel*3.3,0,math.pi))+.42*np.sin((a+deep*6)/7)
   seam=(a+3*grain+9*deep+x*.107+11*np.sin(x*.008+y*.011))%52
   v+=np.where(seam<2,1.5,np.where(seam<6,.62,np.where(seam>48,-.93,0)))
  elif style=='roof':
   v=3.3+.91*deep+.34*grain+.63*zz+.56*np.sin(x*.027+.03*y)+np.exp(-np.maximum(b,0)/26)*1.9
   v+=(b<3)*1.1
  elif style=='front':v=.9+.53*deep+.19*grain+.33*zz+.7*np.exp(-np.maximum(a,0)/8)
  else:
   v=3.1+.77*deep+.41*grain+.61*zz+contact+.62*np.sin(x/85.+.026*y)-np.clip(a/72,0,1)*.9
   v-=.82*((melt%31<2)&(deep<.33))
   v+=1.5*(a<5)+1.75*(a<2)
   split=melt+3*deep+2*grain
   v+=np.where((split%38<5)&(deep>-.18),.7,0)-np.where((split%38<1.9)&(deep>-.28),1.35,0)
  rgba=np.empty((h,w,4),'u1');rgba[:,:,:3]=vals(v,pal);rgba[:,:,3]=((a>=-.16)&(b>=-.15))*255
  im.alpha_composite(Image.fromarray(rgba),(x0+j,z0))
def boulder(d,x,y,w,h,k,seed,cs=rock):
 r=Random(seed);w0=r.uniform(.13,.50);w1=r.uniform(.1,.48)
 p=[(x-w*.58,y+2),(x-w*.43,y-h*.64),(x-w0*w*.61,y-h*.89),(x+.09*w,y-h),(x+w1*w,y-h*.64),(x+w*.51,y+1),(x+w*.23,y+3)]
 poly(d,p,cs[k]);poly(d,[p[0],p[1],p[2],(x+w*.03,y-h*.62),(x-.07*w,y-1)],cs[k+1])
 poly(d,[p[3],p[4],p[5],(x+w*.22,y-2),(x+w*.12,y-.48*h)],cs[k+2])
 poly(d,[p[2],p[3],p[4],(x+w*.04,y-h*.64)],cs[k+3])
 if w>22:line(d,p[2:5],cs[k+4],2)
def shellcap(d,points,base,seed,low=False):
 x=np.arange(points[0][0],points[-1][0]+1);Y=np.rint(samp(points,x));r=Random(seed)
 depth=4+drift(len(x),33,2.7,seed)+drift(len(x),9,1.1,seed+2)
 c=(cold if low else lith)
 poly(d,list(zip(x,Y))+list(zip(x[::-1],(Y+depth+3)[::-1])),c[7])
 poly(d,list(zip(x,Y))+list(zip(x[::-1],(Y+depth)[::-1])),c[10])
 for j in range(12,len(x)-64,26):
  n=r.choice([7,11,29,53]);skip=r.choice([1,3,4]);dip=r.randint(1,7)
  pts=list(zip(x[j:j+n],Y[j:j+n]+depth[j:j+n]+skip))
  widths=[max(.15,math.sin(a/max(1,n-1)*math.pi)*dip) for a in range(n)]
  taper(d,pts,widths,c[r.choice([5,7,8,9])])
  if j%3==0:
   p=[(x[j],Y[j]+2),(x[j]+3,Y[j]+5),(x[j]+8,Y[j]+8),(x[j]+11,Y[j]+8)]
   line(d,p,c[6]);line(d,p[:2],c[12])
 for j in range(0,len(x)-15,14):
  n0=r.randint(7,42);k=r.choice([10,11,12,13])
  line(d,list(zip(x[j:j+n0],Y[j:j+n0])),c[k],r.choice((1,1,2)))
def main_terrain(im):
 d=ImageDraw.Draw(im);r=Random(2504);x=np.arange(W)
 top=np.rint(samp(bed,x));jt=np.rint(samp(roof,x)+drift(W,46,14,716)+drift(W,14,5.8,92)+drift(W,5,1.87,372))
 relief_strip(im,0,np.zeros(W),jt,rock,91,'roof')
 for x0 in range(20,W-12,37):
  if r.random()<.32:continue
  gt=int(jt[x0]);sz=r.randint(12,67)
  for i in range(r.randint(2,8)):
   x1=min(W-1,max(0,x0+r.randint(-33,29)));y1=jt[x1]
   if gy(x1)-y1<135:continue
   pendant(d,x1,y1-9,sz*r.uniform(.42,1.2),r.randint(6,21),[cold[k] for k in [3,5,6,8,10]],x1+x0)
 # Exposed seams stand up out of both shores. The terrain buries the roots later.
 for xx,ht in [(40,62),(286,37),(393,73),(615,43),(850,62),(1298,84),(1530,38),(1789,70),(2140,35),(2651,79),(2732,40),(2947,20),(3196,44),(3492,73),(3602,26),(3977,53),(4030,86),(4319,58),(4604,42),(4723,34),(4991,89),(5056,47),(5517,63),(5583,39),(5884,35),(6087,79),(6411,56),(6613,36)]:
  y=gy(xx);cluster(d,xx,y+9,ht,xx)
  for j in range(r.randint(3,8)):
   xx1=xx+r.randint(-44,44);yy=gy(xx1);boulder(d,xx1,yy+5,r.randrange(12,35),r.randrange(8,23),2,xx+j)
 for xx in range(18,W-30,19):
  if 3000<xx<4450 or 2050<xx<2380 or 4540<xx<4810 or r.random()<.43:continue
  boulder(d,xx,gy(xx)+3,r.randrange(7,29),r.randrange(4,16),r.randrange(1,4),xx)
 relief_strip(im,0,top,np.full(W,H),rock,157)
 shellcap(d,bed,0,889)
 # The vein runs deep into the high shoulder. The underside is cut by a glacial scoop only in the lower gallery.
 ax=np.arange(3000,4451);t=np.rint(samp(road,ax));bt=np.maximum(t,np.rint(samp(belly,ax)+drift(len(ax),32,6,921)+drift(len(ax),7,1.7,438)))
 bt[:28]=np.maximum(t[:28],np.rint(samp(belly,ax[:28])));bt[-1]=t[-1]
 relief_strip(im,3000,t,bt,cold,238,'arch')
 for xx in (3215,3260,3300,3424,3460,3585,3612,3620,3630,3750,3817,3890,3990):
  for j in range(r.randint(4,12)):
   x1=xx+r.randint(-27,31);yy=bt[x1-3000]
   pendant(d,x1,yy-9,r.randrange(19,84),r.randrange(7,23),[ice[k] for k in [2,5,7,10,12]],j*973+xx)
 archp=[p for p in road if 3000<=p[0]<=4450]
 shellcap(d,archp,0,658,True)
 # Long crystalline veins emerge and dip under the walking ledge. The copper peg sockets are cut into the bright crystal.
 for xx,l,k in [(3118,128,7),(3399,107,9),(3590,276,8),(3890,265,9),(4120,172,7),(4258,164,9)]:
  xs=np.arange(xx,xx+l);ys=samp(road,xs)+17+7*np.sin(xs/38)+3*np.cos(xs/15)
  ys=np.minimum(ys,samp(belly,xs)-6)
  for ww,cc in [(7,cold[k-2]),(3,ice[k]),(1,ice[k+2])]:
   line(d,list(zip(xs,ys)),cc,ww)
 # Thin translucent plates track the geological joint and finally expire inside darker bedrock.
 for xx,length,lift,turn,base0 in [(3165,126,13,.12,7),(3310,185,32,.08,10),(3440,176,17,.14,9),(3594,218,32,.16,12),(3651,310,87,-.02,10),(3864,217,61,.29,11),(3901,183,27,.18,9),(4082,257,31,.19,10),(4138,201,124,-.14,8),(4248,177,76,-.25,9),(4375,178,29,.05,7)]:
  p=[];v=[]
  for u in range(0,length+1,3):
   x=xx+u;y=gy(x);e=y+lift+u*turn+5*math.sin(x/17)+5*math.cos(x*.07)
   if x<=4450:e=min(bt[x-3000]-3,max(y+8,e))
   else:e=y+9+.08*u+3*math.sin(x*.09)
   p.append((x,e));v.append(.1+4*math.sin(u/length*math.pi))
  taper(d,p,[t*2.4 for t in v],cold[base0-3]);taper(d,p,v,cold[base0])
  line(d,p[len(p)//3:len(p)//2],ice[min(base0+2,15)])
  xx,yy=p[len(p)//3]
  trace0=[(xx-2,yy),(xx+5,yy+5),(xx+6,yy+13),(xx+12,yy+16),(xx+24,yy+15)]
  taper(d,trace0,[1,2,3,1,.2],cold[4],cold[8])
 # Blind ledge over the last stopes. Its lip folds back into the knuckle at the fork.
 paint(im,wing,cold,'ice',227,-3);shellcap(d,above,0,228,True)
 # The thin upper lip knits into a second web running down inside the fractured shoulder.
 foot=arc((4656,363),((4693,364),(4748,319),(4793,300)),((4794,328),(4767,349),(4743,353)),((4722,358),(4701,372),(4691,383)))
 paint(im,foot,cold,'ice',551,-4.2)
 line(d,foot[9:30],cold[11],3)
 shellcap(d,above,0,228,True)
 for xx in [4860,4877,4910,4973,5135,5153]:
  yy=hgt([(4670,366),(4780,346),(4900,327),(5040,298),(5150,268),(5201,236)],xx)
  pendant(d,xx,yy-5,r.randrange(16,58),r.randint(6,23),[ice[k] for k in [2,4,6,9,11]],xx)
 for j in range(120):
  xx=r.randint(42,W-80);yy=gy(xx)+r.randrange(13,48)
  if 3000<xx<4450 or 4630<xx<5150:continue
  k=r.randint(3,5);p=[(xx,yy),(xx-4,yy+5),(xx+1,yy+12),(xx-6,yy+19)]
  line(d,p,rock[1]);line(d,[(a+1,b) for a,b in p[:2]],rock[k])
def lamp(d,x,y,t=1):
 ell(d,x,y,6*t,7*t,wood[3]);ell(d,x,y,4*t,5*t,gold[3]);ell(d,x,y,2*t,3*t,gold[7]);line(d,[(x-3*t,y-4*t),(x+3*t,y-4*t)],steel[2],2)
def joint(d,x,y,s=1):
 ell(d,x,y+1,2.6*s,2.7*s,steel[3]);ell(d,x,y,2*s,2*s,wood[6]);line(d,[(x,y-s),(x+s,y-s)],lith[13])
def beam(d,a,b,n,cs=steel):
 # A rolled flange has a sky-facing bevel and one shadow under its lip.
 dx,dy=b[0]-a[0],b[1]-a[1];q=max(1,math.hypot(dx,dy))
 nx,ny=dy/q,-dx/q
 if nx*.65-ny<0:nx=-nx;ny=-ny
 def at(t,v):return (a[0]+dx*t+nx*v*n,a[1]+dy*t+ny*v*n)
 for bot,top,k in [(-.5,.5,3),(-.27,.5,5),(.22,.48,7)]:
  poly(d,[at(0,bot),at(1,bot),at(1,top),at(0,top)],cs[k])
 line(d,[at(.07,.47),at(.37,.47)],cs[9])
 if n>=8:poly(d,[at(.41,.24),at(.69,.24),at(.66,.08),at(.52,.13)],cs[6])
def cast_light(im,x,y,rx,ry,colour,power,lean=0):
 x0=max(0,int(x-rx-abs(lean*ry)));x1=min(im.width,int(x+rx+abs(lean*ry)+1))
 y0=max(0,int(y-ry));y1=min(im.height,int(y+ry+1))
 a=np.array(im.crop((x0,y0,x1,y1)));yy,xx=np.ogrid[y0:y1,x0:x1]
 u=np.sqrt(((xx-x+lean*(yy-y))/rx)**2+((yy-y)/ry)**2)
 v=(np.round(18*np.maximum(0,1-u)**1.7)/18*power*(a[:,:,3]>0))[...,None]
 a[:,:,:3]=np.round(a[:,:,:3]*(1-v)+np.asarray(colour)*v)
 im.paste(Image.fromarray(a),(x0,y0))
def lamplight(im,x,y,r):
 cast_light(im,x,y,r,.89*r,(255,152,91),.39)
 cast_light(im,x,y,r*.4,r*.44,(255,189,99),.58)
 d=ImageDraw.Draw(im);ell(d,x,y,2,3,gold[9]);line(d,[(x,y-2),(x,y+1)],(255,245,192),2)
def seat(im,x,y,east):
 # One side of each gate continues into an overhanging quarried buttress.
 d=ImageDraw.Draw(im);sg=1 if east else -1
 def local(ps):return [(x+sg*u,y-v)for u,v in ps]
 rim=local([(12,78),(21,88),(25,102),(46,108),(61,134),(81,141),(97,158),(118,164),(166,184),(166,-10),(72,-2),(46,25),(39,50)])
 paint(im,rim,rock,'rock',x+238,-1.6)
 for bl,k in [([(16,83),(37,86),(60,120),(74,129),(59,106),(38,78),(29,56)],5), ([(46,38),(63,82),(101,103),(74,79),(64,45),(58,22)],3), ([(49,9),(82,55),(101,58),(131,82),(99,49),(88,27)],6)]:
  a=local(bl);poly(d,a,rock[k]);line(d,a[:3],lith[k+3],2)
 for u,v,h,w in [(73,62,41,12),(61,52,27,9),(67,56,20,5),(82,66,30,6)]:
  pendant(d,x+sg*u,y-v,h,w,[cold[k] for k in [2,4,6,8,10]],x+u)
 for j in range(3):
  path=local([(7+3*j,76-j*5),(19+3*j,72-j*5),(30+3*j,60-j*5),(31+3*j,46-j*5)])
  taper(d,path,[1,4,3,1],steel[6-j],steel[8-j])
 for u in (-68,-60,-40,38,51,74,91,97,114):
  xx=x+sg*u;hh=(11+u%13 if u<0 else 12+u//4)
  boulder(d,xx,gy(xx)+2,hh*1.5,hh,2,xx+24)
 for u,v in [(-37,5),(-28,3),(26,2),(39,7),(50,4),(86,4)]:
  xx=x+sg*u;boulder(d,xx,gy(xx)+3,13,v+3,4,xx+25,cold)
 for j in range(4):
  yy=y-2-j*3;line(d,[(x-19+j*3,yy),(x+11-j,yy)],steel[6-j],2)
 line(d,local([(-11,13),(-10,36),(-7,41)]),wood[7],2)
 line(d,local([(-10,35),(-10,19)]),gold[7])
 cast_light(im,x-sg*7,y-23,18,32,(228,134,85),.31)
 cast_light(im,x-sg*19,y+1,37,7,(255,196,128),.49)
 lamplight(im,x-sg*37,y-43,32)
def portal(im,x,y,east):
 d=ImageDraw.Draw(im);sg=-1 if east else 1
 p=arc((x-92,y+13),((x-74,y-32),(x-56,y-77),(x-19,y-92)),((x+27,y-113),(x+67,y-68),(x+91,y+8)))
 paint(im,p,rock,'rock',x,-.75)
 for off,red in [(40,3),(34,5),(29,1),(24,0)]:
  u=off;door=arc((x-u,y),((x-u+2,y-28),(x-u-1,y-71-u*.13),(x-6,y-70-u*.21)),((x+u-3,y-77-u*.2),(x+u+1,y-42),(x+u,y)))
  poly(d,door,steel[red])
  if red==5:line(d,door[5:43],steel[8],3)
 # Receding arch and the return-side iron leaf in its rock socket.
 inset=arc((x-22,y-4),((x-22,y-72),(x+18,y-73),(x+20,y-1)))
 poly(d,inset,rock[3]);line(d,inset[2:23],steel[5],2)
 inner=arc((x-19,y),((x-19,y-63),(x+12,y-69),(x+16,y)))
 poly(d,inner,steel[0]);line(d,inner[8:15],cold[5])
 leaf=[(x+sg*k,y-z) for k,z in [(9,0),(9,49),(15,47),(21,37),(23,1)]]
 poly(d,leaf,steel[3]);line(d,leaf[1:4],steel[6],2)
 for off in [10,33]:line(d,[(x+10*sg,y-off),(x+21*sg,y-off-1)],steel[6],2)
 line(d,[(x-15,y-8),(x-5,y-9),(x+11,y-7)],cold[4],3)
 for a0 in [x-29,x+28]:
  beam(d,(a0,y-10),(a0+sg,y-52),6);joint(d,a0,y-9)
 line(d,[(x-29,y),(x+30,y)],steel[7],3)
 # The three-wedge insignia is cut away at the toe on the waste side.
 poly(d,[(x-9,y-68),(x,y-75),(x+10,y-67),(x+3,y-67),(x,y-70),(x-3,y-67)],gold[6] if east else cold[11])
 for sign,dx in [(-1,43),(1,38)]:
  a=x+sign*dx;b=gy(a);boulder(d,a,b+1,27,16,2,a)
  boulder(d,a+sign*15,gy(a+sign*15),22,24,3,a+2)
  beam(d,(x+sign*31,y-29),(a,b-3),5);joint(d,a,b-5)
  t=[(x+sign*w,y-v) for w,v in ((30,63),(48,72),(57,65),(64,43),(61,37),(73,19))]
  taper(d,t,[1,4,5,3,5,.6],rock[5],rock[7])
 shellcap(d,[(x-53,gy(x-53)),(x,gy(x)),(x+57,gy(x+57))],0,x)
 if east:
  p=[(x-90,y-1),(x-70,y-32),(x-65,y-55),(x-49,y-73),(x-54,y-93)]
  bedrock=arc((x-103,y+1),((x-100,y-38),(x-98,y-44),(x-85,y-56)),((x-76,y-63),(x-84,y-86),(x-58,y-97)),((x-41,y-96),(x-34,y-83),(x-24,y-79)))
  paint(im,bedrock+[(x-44,y-24),(x-69,y+1)],rock,'rock',763,-.6)
  line(d,bedrock[23:46],rock[6],2)
  boulder(d,x-53,y-72,34,28,2,1467)
  boulder(d,x-83,y-49,24,23,3,1745)
  line(d,p,ore[5],8);line(d,p[:-1],gold[5],3);line(d,[(x-66,y-44),(x-78,y-49),(x-87,y-65)],gold[3],2)
  for w,z in [(58,86),(59,66),(69,39),(80,19)]:
   beam(d,(x-w-4,y-z-3),(x-w+4,y-z+3),5);joint(d,x-w+3,y-z+2)
  line(d,[(x-56,y-79),(x-49,y-80),(x-44,y-79)],cold[8],2)
 # The cast bracket and the glass sit in front of the wall and of the return pipe.
 beam(d,(x+sg*29,y-36),(x+sg*37,y-42),3);lamp(d,x+sg*37,y-43)
 for w in [-52,-41,48,56,63]:
  xx=x+w;yy=gy(xx);boulder(d,xx,yy+2,20 if w%2 else 12,6+abs(w)%8,2,xx)
 seat(im,x,y,east)
def booth(im):
 d=ImageDraw.Draw(im);x=227;y=gy(253)
 poly(d,[(x-3,y),(x+6,y-39),(x+24,y-47),(x+57,y-42),(x+63,y)],wood[3])
 beam(d,(x-4,y-39),(x+24,y-48),6);beam(d,(x+24,y-48),(x+62,y-39),6)
 poly(d,[(x+7,y-34),(x+52,y-34),(x+53,y-11),(x+6,y-10)],steel[1])
 for jj in range(5):
  u=x+12+jj*9;line(d,[(u,y-33),(u,y-27)],wood[6],2)
  if jj in (0,3):lamp(d,u,y-23,.72)
 beam(d,(x+3,y-11),(x+56,y-12),4,wood)
 for xx in (x+2,x+58):beam(d,(xx,y-38),(xx,gy(xx)),5);joint(d,xx,y-11)
 # One return stub, a bent name plate and two missing lamp hooks.
 pts=[(x+37,y-15),(x+47,y-17),(x+48,y-6),(x+46,y-4),(x+38,y-5)]
 poly(d,pts,lith[12]);line(d,[(x+40,y-12),(x+45,y-13)],wood[6]);line(d,[(x+41,y-9),(x+45,y-9)],wood[6])
 for loc in (x+3,x+58):
  boulder(d,loc,gy(loc)+2,15,5,1,loc);joint(d,loc,gy(loc)-4)
 for u in [x+21,x+30,x+48]:
  line(d,[(u,y-27),(u-2,y-25),(u-1,y-24),(u+1,y-24)],steel[8])
 line(d,[(x+5,y-41),(x+23,y-46),(x+28,y-45)],cold[9],2)
def hauling(i):
 d=ImageDraw.Draw(i)
 # The two trusses are seen through the open web of the sheave.
 for a,b,n in [((1054,609),(1124,506),12),((1211,648),(1134,506),14),((1080,625),(1133,510),7),((1143,640),(1131,505),10),
               ((1077,575),(1127,592),6),((1133,611),(1184,562),7),((1104,533),(1168,566),5)]:beam(d,a,b,n)
 for x in (802,812):beam(d,(x,gy(x)),(x+3,538),7)
 beam(d,(792,540),(823,540),7);joint(d,808,541)
 cable=arc((804,540),((925,542),(1018,493),(1120,471)),steps=95)
 loss=arc((1145,473),((1234,510),(1291,609),(1348,682)),steps=64)
 for c in (cable,loss):
  line(d,c,steel[3],3);line(d,[(a,b-1) for a,b in c],steel[8]);line(d,[(a,b-1)for a,b in c[13:30]],ice[10])
 beam(d,(1348,gy(1348)),(1348,680),9);joint(d,1348,681)
 beam(d,(1333,gy(1333)),(1348,682),5)
 for xx in (1340,1353,1359):boulder(d,xx,gy(xx)+3,24,15,3,xx)
 # Spokes widen only at their bearing. The voids really expose the layers behind.
 def polar(a,r):return (1130+r*math.cos(a),506+r*math.sin(a))
 for j in range(8):
  a=math.tau*(j+.32)/8
  p=[polar(a+z,r) for r,z in [(7,-.45),(24,-.074),(31,-.12),(31,.12),(25,.08),(7,.48)]]
  poly(d,p,steel[5]);line(d,p[:3],steel[8]);line(d,p[3:],steel[3])
 for r,n,k in [(36,8,4),(35,3,7),(31,2,3)]:
  d.ellipse((1130-r,506-r,1130+r,506+r),outline=steel[k],width=n)
 for start,stop,r,c,n in [(3.44,5.84,36,cold[11],2),(4.74,5.42,36,ice[14],2),(.3,1.79,29,steel[9],1),(1.75,2.61,33,wood[6],2),(3.9,4.72,32,wood[8],1)]:
  line(d,[polar(a,r)for a in np.linspace(start,stop,54)],c,n)
 for j in range(8):joint(d,*polar(math.tau*(j+.32)/8,32),.74)
 for r,k in [(12,3),(10,7),(8,5),(5,2),(3,6)]:ell(d,1130,506,r,r,wood[k])
 line(d,[(1128,496),(1134,496),(1137,499)],gold[6],2)
 # Riveted landing between foundations and pulley. Drainage freezes under the projecting nose.
 p=[(1051,560),(1062,558),(1095,557),(1154,558),(1187,557),(1202,561),(1198,570),(1183,575),(1170,588),(1160,586),(1172,568),(1096,567),(1078,581),(1074,570),(1054,568)]
 poly(d,p,steel[4]);line(d,p[:6],steel[8],3);line(d,p[1:3],ice[12],2)
 for a,b in [(1052,1082),(1084,1112),(1114,1150),(1152,1186),(1188,1199)]:beam(d,(a,563),(b,563),5)
 for x,y in [(1085,564),(1136,564),(1167,564),(1192,564)]:joint(d,x,y)
 for x,h in [(1058,10),(1062,17),(1066,9),(1190,14),(1194,23),(1197,11)]:
  pendant(d,x,567,h,4,[cold[k]for k in (3,6,8,10,12)],x)
 # Trolley wheels ride the cable. The bucket pivots on a yoke, above a cast-in wear plate.
 for xx in [980,1014]:
  yy=hgt(cable,xx);beam(d,(xx,yy),(993,552),3);joint(d,xx,yy,1.4)
 beam(d,(980,hgt(cable,980)+2),(1014,hgt(cable,1014)+2),3)
 for x,y,w,h in [(980,549,14,7),(1007,548,20,12),(990,550,19,16),(998,549,14,10)]:boulder(d,x,y,w,h,3,x,cold)
 p=arc((968,549),((988,550),(1005,546),(1021,544)),((1018,574),(993,586),(975,569)))
 poly(d,p,steel[3]);line(d,p[:29],steel[7],4);line(d,p[28:46],steel[6],3)
 poly(d,[(974,554),(1015,550),(1008,564),(995,574),(979,567)],steel[5])
 for u in (978,1006,1014):
  line(d,[(u,553-(u-978)*.1),((u+995)/2,570)],wood[4],3)
  line(d,[(u+1,552-(u-978)*.1),((u+995)/2+1,568)],wood[8])
 joint(d,993,552,1.5);line(d,[(1004,546),(1017,544),(1020,545)],ice[12],2)
 # The scale room is excavated in the shoulder. Upper blocks wrap a recessed, lit bay.
 bank=[(1034,608),(1051,597),(1064,597),(1090,579),(1117,584),(1147,569),(1167,571),(1194,580),(1207,581),(1223,597),(1239,602),(1243,618),(1270,640),(1296,681)]
 paint(i,bank+[(1251,669),(1204,653),(1140,644),(1052,619)],rock,'rock',532,-.7)
 for x,y,w,h in [(1237,654,61,44),(1252,664,48,36),(1269,671,41,22),(1093,630,44,33),(1063,617,45,19),(1222,615,35,22)]:boulder(d,x,y,w,h,2,x)
 for j,(x,y)in enumerate([(1058,605),(1205,639)]):
  beam(d,(x-12,y+4),(x+13,y+6),10)
  beam(d,(x-7,y-8),(x+7,y-6),5);joint(d,x,y)
 arch=arc((1101,630),((1104,584),(1138,568),(1177,579)),((1200,584),(1213,610),(1213,648)))
 poly(d,arch,steel[3]);line(d,arch[:48],wood[5],7);line(d,arch[10:36],wood[8],2)
 for idx in (7,13,20,27,34,41):
  x,y=arch[idx];line(d,[(x,y),(x+.15*(1155-x),y+.15*(634-y))],wood[3],2)
 win=arc((1117,621),((1117,582),(1194,568),(1197,621)),steps=80)
 poly(d,win,wood[3]);line(d,win,steel[7],3)
 pane=arc((1121,618),((1123,585),(1189,575),(1192,618)),steps=80)
 poly(d,pane,ore[6])
 for u,v in pane:
  if u<1192:line(d,[(u,v),(u,617)],gold[round(3+4*math.exp(-((u-1177)/17)**2))])
 line(d,[(1126,607),(1190,607)],wood[4],2)
 for u in (1133,1152,1184):beam(d,(u,hgt(pane,u)-1),(u,619),3,wood)
 for n in range(3):line(d,[(1129+n,601+n),(1133+n,597+n)],lith[12])
 line(d,[(1175,592),(1175,602)],wood[3]);lamp(d,1175,607,.85)
 for u,v,h in [(1139,618,6),(1144,618,9),(1150,618,4),(1187,618,6)]:beam(d,(u,v),(u,v-h),4,wood)
 beam(d,(1111,622),(1201,622),7,wood)
 for u in (1121,1153,1186):beam(d,(u+7,624),(u,632),4)
 line(d,[(1115,618),(1138,618),(1144,619)],cold[10],2)
 for u in (1159,1162,1168,1171,1176,1179):line(d,[(u,619),(u+2,619)],gold[8])
 for x,y,h in [(1090,601,28),(1115,591,18),(1190,591,15),(1216,596,27),(1224,597,17)]:
  line(d,[(x-8,y+1),(x-1,y-3),(x+4,y-3),(x+10,y)],cold[9],3)
  pendant(d,x+4,y,h,5,[cold[k]for k in (3,4,7,9,11)],x)
 for x,w,h in [(1051,19,6),(1071,23,13),(1100,28,19),(1111,20,9),(1204,38,18),(1225,35,30),(1239,29,17),(1286,32,13)]:boulder(d,x,gy(x)+3,w,h,2,x)
 shellcap(d,[(x,gy(x)) for x in range(1006,1298)],0,817)
 cast_light(i,1167,622,66,47,(238,145,87),.38,.45)
 cast_light(i,1158,643,55,9,(255,191,129),.65)
 lamplight(i,1175,607,28)
def relic(i):
 d=ImageDraw.Draw(i);r=Random(1850)
 # Both salvaged sled runners are mortised into the floor. The second lamp ran out before the camp did.
 for x,a in [(3724,-1),(3825,1)]:
  beam(d,(x,1105),(x+6*a,1049),7,wood);beam(d,(x,1099),(x+15*a,1085),5,wood);joint(d,x,1099)
 q=arc((3711,1045),((3740,1049),(3793,1041),(3837,1043)))
 line(d,q,wood[5],6);line(d,q[4:26],wood[7],2)
 line(d,arc((3719,1050),((3758,1064),(3798,1058),(3831,1049))),steel[5],2)
 beam(d,(3720,1086),(3828,1089),6,wood)
 line(d,[(3730,1053),(3730,1071)],wood[6],2)
 for x,y in [(3750,1057),(3779,1057)]:
  p=[(x-5,y),(x+3,y),(x+10,y+4),(x+13,y+20),(x+9,y+22),(x+5,y+17),(x+5,y+36),(x,y+38),(x-7,y+37),(x-8,y+14),(x-12,y+20),(x-16,y+19),(x-12,y+5)]
  s2=x>3760
  if s2:p=[(x+(a-x)*.86+(b-y)*.083,y+(b-y)*.73) for a,b in p]
  poly(d,p,wood[5] if s2 else wood[4]);line(d,p[1:4],wood[7],2);line(d,[(x-7,y+5),(x-8,y+14),(x-7,y+(23 if s2 else 31))],wood[3],3)
  line(d,[(x-2,y-3),(x-2,y+4),(x+2,y+9),(x+2,y+24)],wood[8],2)
  ell(d,x-1,y+1,5,3,wood[3]);line(d,[(x-4,y-1),(x-2,y+3),(x+3,y+2)],wood[8],2)
  line(d,[(x-2,y),(x-2,1054),(x+1,1053),(x+1,1056)],steel[8])
  if s2:
   poly(d,[(x+3,y+10),(x+10,y+8),(x+10,y+15),(x+6,y+16)],cold[8])
   line(d,[(x-4,y+24),(x+2,y+26),(x+7,y+24)],wood[7])
  else:
   line(d,[(x-6,y+32),(x-1,y+34),(x+4,y+32)],wood[6],2)
   line(d,[(x-13,y+12),(x-9,y+14)],cold[8],2)
   poly(d,[(x-5,y+19),(x+1,y+21),(x+1,y+26),(x-4,y+27)],wood[5])
 lamp(d,3730,1077);ell(d,3807,1081,4,6,steel[4]);ell(d,3807,1081,2,4,steel[1])
 for x in (3796,3803):
  line(d,[(x,1052),(x+1,1063),(x+3,1065)],wood[6],3)
  ell(d,x+2,1065,3,5,wood[5]);line(d,[(x-1,1062),(x+4,1061)],cold[7],2)
 for x in [3724,3825]:
  boulder(d,x,1105,25,6,1,x);joint(d,x,1100,1)
 for u in (3719,3830):
  y=hgt(q,u)
  line(d,[(u-3,y-4),(u-3,y+4),(u+1,y+5),(u+2,y-4)],wood[5],2);joint(d,u,y)
 line(d,[(3712,1045),(3720,1042),(3736,1044),(3751,1043)],cold[7],2)
 line(d,[(3731,1104),(3757,1101),(3779,1103)],rock[4],2)
def trim(im):
 d=ImageDraw.Draw(im);portal(im,92,404,False);portal(im,6912,740,True);booth(im);hauling(im);relic(im)
 x=2378;y=gy(x);beam(d,(x,y),(x-2,y-35),5);joint(d,x-2,y-35)
 boulder(d,x,y,26,7,2,x);beam(d,(x-8,y-5),(x+7,y-4),4);joint(d,x,y-5)
 for i in [0,1,2]:
  line(d,[(x-7+i%2,y-12-i*8),(x+3,y-12-i*8)],wood[7],3)
  line(d,[(x-6,y-13-i*8),(x-1+i,y-13-i*8)],ice[12],1)
 for x in (650,1490,2066,3120,3502,4490,5310,5960,6328):
  y=gy(x);p=[(x-10,y),(x-7,y-7),(x-5,y-22),(x+3,y-23),(x+6,y-12),(x+8,y)]
  poly(d,p,steel[3]);line(d,p[1:4],steel[7],2);joint(d,x,y-13)
  if x in [650,1490,3502,5960]:lamp(d,x,y-29)
  if x in [3120,4490]:
   u=1 if x==3120 else -1
   line(d,[(x-7,y-16-u*4),(x,y-16),(x+5,y-16+u*5)],wood[7],2)
   line(d,[(x+4,y-16),(x+5,y-16+u*5),(x-1,y-16+u*5)],lith[12])
  boulder(d,x-6,y+3,13,6,2,x);boulder(d,x+8,y+2,14,6,1,x+37)
def fringe(im):
 w,h=im.size;d=ImageDraw.Draw(im);r=Random(848)
 # One continuous lip. The lower gallery takes precedence where the high road doubles back above it.
 xp=np.arange(w);wx=(xp-200)/1.4+200
 route=samp(road,wx)
 lower=samp(below+[(3980,1020),(4120,762),(4280,410)],wx)
 route=np.where((wx>=3000)&(wx<=4320),np.maximum(route,lower),route)
 pathy=(route-203)*1.4+203
 shore=pathy+97+drift(w,109,15,926)+drift(w,26,7,217)+drift(w,6,3,215)
 for n,(gx,wd,amp) in enumerate([(31,252,60),(380,153,48),(740,248,51),(1020,110,42),(1420,227,52),(1918,169,53),(2270,102,38),(2725,235,49),(3140,187,32),(3499,156,39),(3880,172,40),(4450,197,49),(5030,194,48),(5831,235,53),(6328,162,34),(6810,310,41),(7040,244,47)]):
  center=round((gx-200)*1.4+200);left=max(0,center-wd);right=min(w,center+wd)
  field0=np.maximum(0,1-((xp-center)/wd)**2)**2;shore-=amp*field0
  if right<=left:continue
  for j in range(5):
   x=r.randint(left+(right-left)//4,left+3*(right-left)//4)
   y=max(shore[x],pathy[x]+48);boulder(d,x,y+5,r.randint(15,52),r.randint(9,24),0,n*561+j)
  if n%3==0 and 0<center<w:
   cluster(d,center,max(shore[center],pathy[center]+46)+14,40,74+n,[rock[k] for k in [0,0,1,2,3,4]])
 shore=np.maximum(shore,pathy+40)
 relief_strip(im,0,np.rint(shore),np.full(w,h),rock,999,'front')
def levels(im):
 # Abandoned contour galleries cut into the deep face. Bents and sills end in the same rock as the tunnel.
 d=ImageDraw.Draw(im);f=ramp(col(.495,.069,271),col(.877,.035,302),11);r=Random(784)
 for cx,cy,width,levels_ in [(125,176,97,2),(331,206,138,2),(563,283,112,1),(788,256,148,2),(1027,184,143,2),(1203,195,163,2),(1444,217,90,3)]:
  edge=[(cx-width*.68,cy+40),(cx-width*.53,cy+14),(cx-width*.41,cy+7),(cx-width*.38,cy-6),(cx-width*.2,cy-12),(cx+width*.03,cy-12),(cx+width*.21,cy-23),(cx+width*.27,cy-20),(cx+width*.45,cy-31),(cx+width*.54,cy-13),(cx+width*.83,cy+11)]
  poly(d,edge+[(cx+width,im.height),(cx-width,im.height)],f[5])
  line(d,edge[1:10],f[7],2)
  for z in range(levels_):
   x=cx-width//3-z*14;y=cy+z*23+1
   for k in range(3+z):
    u=x+k*23+r.randint(-2,2);span=r.randint(11,19)
    if (cx+z*2)%4==1 and k==1:
     poly(d,[(u-5,y+8),(u+1,y+1),(u+12,y+3),(u+19,y+7)],f[4]);continue
    lift=r.choice([2,4,6,10])
    port=arc((u,y+8),((u+1,y-lift),(u+span-2,y-lift-1),(u+span,y+8)),steps=15)
    poly(d,port,f[2+z%2]);line(d,port[4:11],f[4])
    if (k+z)%3==0:line(d,[(u+6,y+5),(u+9,y+5)],mix(gold[8],f[7],.53),2)
   a=x-12;b=u+span+11
   line(d,[(a,y+9),(b,y+9)],f[3],3)
   line(d,[(a-3,y+7),(b-9,y+7)],f[7])
   for t in range(a+4,b,19):line(d,[(t,y+8),(t+5,y+14),(t+5,y+8)],f[4],2)
   line(d,[(a,y+16),(b-11,y+16)],f[4])
   if (cx+z)%3:
    xx=a+28+(cx%3)*16
    poly(d,[(xx-14,y+17),(xx-5,y+5),(xx-4,y-2),(xx+3,y+1),(xx+7,y+13),(xx+18,y+18)],f[5])
    line(d,[(xx-5,y+5),(xx-4,y-2),(xx+3,y+1)],f[6])
  for j in range(4):
   x=cx+width*.33+r.randint(-14,20);y=cy-16
   tooth(d,x,y+6,r.randint(11,33),r.randint(7,14),r.randint(0,7),[f[k] for k in (1,2,4,5,6,8)],r)
def inlet(im):
 # The low lake has an exposed shore with shallow steps, then shelves of folded shale.
 d=ImageDraw.Draw(im);r=Random(121);pal=ramp(col(.334,.07,271),col(.77,.041,295),13)
 ps=[(1950,690),(2055,681),(2110,675),(2138,682),(2149,694),(2170,699),(2194,701),(2206,713),(2236,717),(2252,727),(2293,728),(2308,733),(2374,732),(2415,718),(2430,697),(2519,656),(2604,612)]
 xs=np.arange(1950,2605);ys=np.rint(samp(ps,xs)+drift(len(xs),13,3,885)+drift(len(xs),4,1.5,894))
 q=list(zip(xs,ys))
 paint(im,q+[(2684,im.height),(1910,im.height)],pal,'rock',229,1.2)
 for j in [91,126,177,255,311,376,410,473,488]:
  x,y=q[j];h=r.randint(6,17)
  boulder(d,x,y+5,r.randint(15,38),h,4,int(x),pal)
  if j in (177,255,473):cluster(d,x+6,y+7,26,int(x),[pal[k]for k in (0,3,4,6,8,10)])
 for a,b in [(84,139),(187,208),(260,299),(335,401),(413,450),(477,563)]:
  line(d,q[a:b],pal[10],2);line(d,[(x,y+3) for x,y in q[a+7:b-8]],pal[8])
 for v in range(5):
  a=r.randint(120,201);seg=[(x,y+11+v*7+4*math.cos(x*.06+v))for x,y in q[a+v*13:a+146]]
  taper(d,seg,[1+4*math.sin(z/len(seg)*math.pi) for z in range(len(seg))],pal[4+v%2])
def meltwater(im):
 d=ImageDraw.Draw(im);r=Random(7676)
 for x,y in [(868,428),(1199,426),(1520,427)]:
  cast_light(im,x,y,132,72,(174,228,255),.51,.53)
  cast_light(im,x,y,64,11,(241,248,255),.58,.53)
 for x,y,span in [(843,437,51),(1022,455,45),(1193,444,91),(1230,431,50),(1357,446,38),(1490,457,88)]:
  for j in range(14):
   a=x+r.randint(-span,span);b=y+r.randrange(-4,23);w=r.randrange(2,18)
   line(d,[(a,b),(a+w,b)],mix(ice[r.randrange(10,16)],mineral[13],.32))
 for x,y,w in [(886,437,37),(960,454,23),(1068,470,65),(1318,451,29),(1439,433,43),(1509,448,34)]:
  p=[(x-w,y),(x-.37*w,y-2),(x-.28*w,y-4),(x+w*.41,y-5),(x+w*.8,y-3),(x+w,y-1),(x+.43*w,y+2),(x-.76*w,y+1)]
  poly(d,p,ice[8]);poly(d,p[:6],ice[12]);line(d,p[1:5],ice[15])
  line(d,[(x-w+3,y+3),(x+w*.38,y+4)],ice[9])
def splice(im):
 d=ImageDraw.Draw(im)
 # The pale vein dives under the dark footwall in three tapering splinters.
 p=[(4357,429),(4382,388),(4407,360),(4434,340),(4449,333),(4477,336),(4514,346),(4540,360),(4511,366),(4470,356),(4444,373),(4413,381),(4387,423)]
 paint(im,p,cold,'rock',493,-2.0)
 for pts,widths,k in [([(4342,400),(4386,368),(4421,345),(4450,333),(4493,341),(4512,347)],[1,16,15,8,4,.1],8), ([(4356,427),(4383,387),(4413,360),(4444,343),(4467,340)],[2,13,8,6,.2],6), ([(4380,414),(4402,386),(4431,369),(4473,350),(4501,349)],[1,12,7,3,.1],4)]:
  taper(d,pts,widths,cold[k],cold[k+3])
 for pts,k in [([(4376,414),(4417,372),(4433,371),(4466,353),(4452,369),(4411,391)],2), ([(4405,392),(4440,379),(4465,363),(4526,355),(4486,366),(4458,387)],3), ([(4461,342),(4485,335),(4488,339),(4518,347),(4481,345)],4)]:
  poly(d,pts,rock[k]);line(d,pts[:3],rock[k+3])
 shellcap(d,[(x,gy(x))for x in range(4370,4512)],0,418,True)
def skylight(ls):
 # Light and shadow are painted into the opaque surfaces of each plane, in its own coordinates.
 for k,shade,light in [('ridge',.11,.2),('far',.23,.23),('midfar',.28,.25),('mid',.31,.24),('main',.13,.19)]:
  im=ls[k];w,h=im.size;s=speeds[k]
  for xx in range(0,w,448):
   x1=min(xx+448,w);a=np.array(im.crop((xx,0,x1,h)));y,x=np.nonzero(a[:,:,3]);x=x.astype('f');y=y.astype('f')
   u=(x+xx+.53*y)
   phase=np.sin(u*.018+1.7*s-.4)+.46*np.cos(u*.039+2.7*s)+.29*np.sin(.064*u)
   lit=np.clip(.33+.54*phase,0,1)
   z=np.rint((1-lit)*shade*16)/16
   p=np.rint(lit**2*light*25)/25
   ix=(y.astype(int),x.astype(int))
   base=a[ix][:,:3].astype('f')
   c=base*(1-z[:,None])+np.array([29,30,73])*z[:,None]
   c+=(np.array([200,228,255])-c)*p[:,None]*(base[:,0:1]/180).clip(.22,1)
   a[ix[0],ix[1],:3]=np.clip(np.round(c),0,255)
   im.paste(Image.fromarray(a),(xx,0))
 for k in ('ridge','far','midfar','mid'):
  obj=ls[k];s=speeds[k]
  for wx,wy,wd in [(251,382,119),(583,448,95),(1092,564,125),(1541,728,97),(1928,901,151),(2483,925,142),(3017,882,141),(3670,1027,133),(4030,456,165),(4521,258,127),(5100,163,158),(5552,457,166),(6020,544,160),(6523,638,157),(6890,642,81)]:
   x=round((wx-200)*s+200);y=round((wy-203)*s+189)
   cast_light(obj,x,y,wd,164,(190,212,249),{'ridge':.26,'far':.41,'midfar':.31,'mid':.14}[k],.53)
   if k in ('far','midfar'):cast_light(obj,x-5,y-3,wd//3,177,(239,241,255),.22,.53)
 m=ls['main']
 for x in (111,384,587,881,1248,1568,1885,2167,2412,2670,2914,3223,3511,3896,4094,4340,4612,4878,5171,5470,5784,6129,6476,6807):
  y=gy(x);cast_light(m,x,y,85,17,(176,208,248),.25,.77)
  cast_light(m,x+9,y-2,40,6,(214,228,255),.31,.77)
 for x in (650,1490,3502,5960):lamplight(m,x,gy(x)-29,34)
 for x in (239,266):lamplight(m,x,gy(253)-23,20)
 lamplight(m,3730,1077,33)
def ice_lip(im):
 # Nearest talus. Projection of the lower path keeps silhouettes below boots through both junctions.
 w,h=im.size;d=ImageDraw.Draw(im);r=Random(6218)
 idx=np.arange(w);wx=(idx-200)/1.4+200
 low=samp(below+[(3940,999),(4100,799),(4280,466),(4390,349)],wx)
 route=np.where((wx>3000)&(wx<4390),np.maximum(samp(road,wx),low),samp(road,wx))
 edge0=(route-203)*1.4+203
 y=np.rint(edge0+66+16*np.sin(wx/59)+drift(w,62,13,83)+drift(w,15,5,84)+drift(w,4,1.9,85))
 y=np.maximum(y,edge0+37)
 relief_strip(im,0,y,np.full(w,h),rock,394,'front')
 near=[col(.158,.042,273),col(.182,.053,268),col(.226,.055,261),col(.282,.056,268),col(.326,.075,272),col(.435,.075,264)]
 for j,xx in enumerate([26,164,362,556,685,932,1044,1286,1507,1620,1794,2012,2203,2329,2596,2762,2983,3062,3251,3461,3644,3796,4041,4198,4372,4561,4718,4926,5285,5432,5662,5780,5997,6209,6423,6591,6760,7012]):
  a=round((xx-200)*1.4+200);width=r.randint(38,123)
  for u in range(6):
   b=min(w-1,max(0,a+r.randint(-width,width)));v=y[b];gap=v-edge0[b]
   ht=max(6,min(gap-16,r.randint(12,42)));wd=r.randint(16,57)
   if u in (2,3,4) and j%4!=1:
    tooth(d,b,v+6,ht+4,max(8,ht*.45),r.randint(-13,20),near,r)
   else:boulder(d,b,v+7,wd,ht,0,j*54+u,near)
  b=max(1,a-width);z=min(w-1,a+width);p=[(u,y[u]+5) for u in range(b,z,2)]
  if len(p)>10:
   taper(d,p,[.2+7*math.sin(jj/len(p)*math.pi)for jj in range(len(p))],near[1])
   line(d,p[4:len(p)//3],near[3])
 # On the climb the low spur must stay clear, so the upper edge supplies the near ice.
 for a,b,ybase,drop in [(3035,3432,1350,49),(3850,4120,524,63),(4390,4610,188,53),(4900,5098,78,39)]:
  ax=round((a-200)*1.4+200);bx=round((b-200)*1.4+200);xs=np.arange(ax,bx)
  world=(xs-200)/1.4+200
  high=np.minimum(samp(road,world),samp([(4669,366)]+above,world)) if a>=4669 else samp(road,world)
  high=np.minimum(high,samp(road,world+72))
  roofy=np.minimum((high-203)*1.4+44,ybase)-45+drift(len(xs),38,13,a)
  roofy-=np.maximum(0,1-np.sin(np.linspace(0,math.pi,len(xs))))**4*(np.maximum(0,roofy)+16)
  p=list(zip(xs,roofy))
  poly(d,[(ax,-1)]+p+[(bx,-1)],near[1])
  for u in range(36,len(xs)-39,9):
   yy=roofy[u]
   if yy<0:continue
   pendant(d,ax+u,yy-6,r.randint(12,drop),r.randint(7,19),near,ax+u)
def worn(im):
 d=ImageDraw.Draw(im)
 # Return counter recessed into a coal bank, with a broken stone step and a snow-packed drip tray.
 y=gy(253)
 for x,ht,wd in [(219,18,28),(227,14,13),(287,20,17),(304,24,36),(317,15,20)]:
  boulder(d,x,gy(x)+3,wd,ht,2,x)
 for x,yy,h in [(229,y-37,10),(234,y-39,6),(280,y-40,9),(286,y-37,14)]:
  pendant(d,x,yy,h,5,[cold[k]for k in (2,4,6,8,10)],x)
 p=[(222,y-40),(231,y-46),(241,y-48),(247,y-51),(259,y-49),(262,y-47),(275,y-46),(285,y-44),(292,y-39)]
 taper(d,p,[1,4,4,5,6,5,4,5,1],cold[9],ice[12]);line(d,p[4:7],ice[15],2)
 for a,b in [(236,249),(252,259),(271,277)]:
  line(d,[(a,y-9),(b,y-9)],wood[7]);line(d,[(a+1,y-12),(b,y-12)],gold[5])
 cast_light(im,250,y,37,7,(227,163,137),.44)
 # The light hits the heap on the trailing side of the hopper and its rounded iron belly.
 line(d,[(975,546),(980,542),(985,544),(991,534),(997,541),(1007,536),(1014,541)],cold[10],2)
 line(d,[(1005,538),(1008,536),(1011,538)],ice[14])
 line(d,[(1002,573),(1010,568),(1016,559)],steel[8],2)
 line(d,[(1009,546),(1018,544)],ice[14],2)
 for xx in (980,1014):
  yy=hgt(arc((804,540),((925,542),(1018,493),(1120,471))),xx)
  line(d,[(xx+1,yy+3),(994,550)],steel[8])
 # Repaired sheepskin, cuff seam and the wire loop on the empty lamp.
 for x,y,k in [(3750,1057,0),(3779,1057,1)]:
  p=[(x-13,y+10),(x-9,y+5),(x-5,y+2),(x-1,y+4),(x+5,y+1),(x+10,y+6)]
  line(d,p,wood[9],2);line(d,p[1:3],lith[12])
  z=y+35-10*k
  line(d,[(x-6,z-2),(x,z),(x+5,z-1)],wood[8],2)
  line(d,[(x-5,y+7),(x-5,y+16),(x-3,z-4)],wood[6],2)
  line(d,[(x+4,y+11),(x+4,z-4)],wood[2])
  for yy in range(y+9,z-4,5):ell(d,x,yy,.6,.5,wood[9])
  line(d,[(x-2,1056),(x-2,1053),(x+1,1053),(x+2,1055)],steel[9])
 line(d,[(3802,1084),(3802,1077),(3805,1071),(3809,1071),(3812,1075),(3812,1085),(3803,1085)],steel[7])
 line(d,[(3804,1077),(3810,1077)],steel[9],2);line(d,[(3806,1078),(3806,1083)],cold[9])
 for x,y in [(3719,1102),(3734,1102),(3807,1104),(3830,1105)]:boulder(d,x,y+2,16,6,3,x)
 line(d,[(3733,1103),(3766,1103),(3772,1105),(3813,1104)],rock[2],2)
 cast_light(im,3731,1103,34,7,(236,159,111),.62)
def finish_light(ls):
 d=ImageDraw.Draw(ls['main']);m=ls['main']
 # Copper-and-wire safety lamps. The hood shadows the very top of the glass.
 for x in [650,1490,3502,5960,129,6875]:
  y=gy(x)-29 if x not in [129,6875] else gy(x)-43
  for s in [-1,1]:
   line(d,[(x+s*3,y-4),(x+s*4,y),(x+s*3,y+4)],wood[5])
  line(d,[(x-5,y-4),(x-3,y-6),(x+2,y-6),(x+5,y-4)],steel[4],2)
  line(d,[(x-4,y+4),(x+4,y+4)],wood[4],2);line(d,[(x+1,y+4),(x+4,y+4)],gold[6])
  line(d,[(x,y-2),(x,y+1)],(255,248,202),2)
  if x not in [129,6875]:
   line(d,[(x-5,y+7),(x+4,y+7)],steel[7],2)
   line(d,[(x+2,y+9),(x+4,y+15)],wood[7],2)
   cast_light(m,x-5,y+29,27,6,(255,179,108),.43)
 for a,b in [(1135,1150),(1154,1182),(1187,1192)]:
  pp=[(u,gy(u)+1)for u in range(a-8,b-8)]
  line(d,pp,wood[8],3);line(d,pp[3:13],gold[7])
 cast_light(m,1164,641,51,15,(255,168,91),.56,.61)
 for j in (4,5,6,7):
  a=math.tau*(j+.32)/8
  line(d,[(1131+r*math.cos(a),505+r*math.sin(a))for r in range(12,28)],cold[10])
 for r,u,v,k in [(11,3.72,5.9,8),(8,4.7,6,7),(4,4.12,5.61,9)]:
  line(d,[(1130+r*math.cos(a),506+r*math.sin(a))for a in np.linspace(u,v,16)],gold[k])
 line(d,[(1146,478),(1151,481),(1155,485)],ice[14])
 line(d,[(1161,496),(1162,502)],ice[13])
 line(d,[(1158,545),(1164,556)],cold[10],2)
 # A folded sleeve pushed through the belt. A second mitten hangs from the short coat.
 poly(d,[(3774,1068),(3784,1070),(3787,1074),(3783,1078),(3774,1077)],steel[5])
 line(d,[(3773,1069),(3784,1071),(3786,1074)],cold[10])
 line(d,[(3780,1076),(3782,1076)],wood[9])
 line(d,[(3735,1075),(3738,1077),(3741,1074)],gold[6])
 line(d,[(3796,1062),(3798,1068),(3801,1069)],wood[8])
 line(d,[(3803,1063),(3805,1069),(3807,1068)],steel[9])
 # Split the specular band where the large light well touches the frozen surface.
 im=ls['midfar'];d=ImageDraw.Draw(im);r=Random(8376)
 for u,y,sz in [(1156,428,47),(1215,430,58),(1181,432,22),(1252,441,26),(1174,446,18),(1203,438,19),(1092,425,16),(870,430,17),(1492,432,23)]:
  for j in range(3):
   x=u+r.randint(-sz//2,sz//2);w=r.randint(6,sz);yy=y+j*2
   line(d,[(x,yy),(x+min(w,16 if x>1235 else 44),yy)],ice[(12,14 if x>1235 else 16,12)[j]])
   if w>25 and x<1235:line(d,[(x+7,yy),(x+16,yy)],(240,249,255))
 # Directional frost on the lower edges of a few icicles. Follow their existing facets.
 ar=np.array(im);p=ar[355:420,1090:1354,:3].astype(int)
 lum=p[:,:,1];border=(np.roll(lum,-1,axis=1)-lum>32)&(lum>106)&(lum<188)
 p[border]=(p[border]*.43+np.array([214,237,255])*.57).astype(int)
 ar[355:420,1090:1354,:3]=p;im.paste(Image.fromarray(ar))
 # Selective skylight fills the glacial roof and pools on the lee slope. Keep long stretches unlit.
 for k in ('ridge','far','midfar','mid','main'):
  s=speeds[k];obj=ls[k]
  for wx,wy,wd in [(354,352,73),(801,497,82),(1172,479,56),(1768,852,85),(2537,846,85),(3187,883,61),(3580,1048,67),(3962,509,91),(4540,290,74),(5072,164,77),(5440,457,127),(6081,603,103),(6682,675,78)]:
   x=round((wx-200)*s+200);y=round((wy-203)*s+203)
   amp={'ridge':.26,'far':.32,'midfar':.24,'mid':.23,'main':.16}[k]
   cast_light(obj,x,y,wd,148,(173,225,255),amp,.54)
   cast_light(obj,x+7,y,wd//5,131,(244,237,255),amp*.49,.54)
def temper(ls):
 # The whole cavern shares one set of flat colours. Exact metal, glass and amber accents are reserved.
 d=ImageDraw.Draw(ls['main'])
 for x in [1121,1153,1186]:
  poly(d,[(x-2,626),(x+7,626),(x-2,635)],wood[3])
  line(d,[(x+6,626),(x-2,634)],wood[7])
 line(d,[(3725,1073),(3727,1071),(3733,1071),(3735,1073)],wood[4],2)
 line(d,[(3726,1081),(3734,1081)],wood[4],2);line(d,[(3730,1072),(3730,1057)],wood[6])
 for x in (650,1490,3502,5960):
  y=gy(x)-29;line(d,[(x-4,y+6),(x+3,y+6)],steel[3]);line(d,[(x,y+7),(x+4,y+7)],steel[10])
 d=ImageDraw.Draw(ls['midfar'])
 for a,b,y,k in [(811,851,428,10),(853,899,429,12),(903,933,427,11),(920,936,428,10),(1200,1214,433,12),(1240,1277,432,12)]:
  line(d,[(a,y),(b,y)],ice[k])
 swatches=[]
 for k,im in ls.items():
  step={'front':11,'main':6,'mid':5,'midfar':3,'far':2,'ridge':2,'sky':2}[k]
  q=np.asarray(im)[::step,::step];swatches.append(q[q[:,:,3]>0,:3])
 pixels=np.concatenate(swatches);chip=Image.fromarray(pixels[:len(pixels)//512*512].reshape(-1,512,3))
 tones=chip.quantize(colors=148,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
 base=tones.getpalette()[:148*3]
 fixed=gold+wood+steel+[(255,248,202),(240,249,255),(255,203,131)]+ramp((78,54,63),(245,176,107),14)+ramp((73,56,68),(194,143,121),9)+ramp((87,77,98),(202,164,144),8)
 palette=Image.new('P',(1,1));table=base+list(sum(fixed,()));palette.putpalette(table+table[:3]*((768-len(table))//3))
 for k,im in ls.items():
  a=im.getchannel('A');out=im.convert('RGB').quantize(palette=palette,dither=Image.Dither.NONE).convert('RGB')
  out.putalpha(a);out.paste((0,0,0,0),(0,0,*im.size),a.point(lambda z:255-z));ls[k]=out
def make():
 layers={k:blank(k) for k in speeds};layers['sky']=mist()
 for k,fn in [('ridge',firstice),('far',farwall),('midfar',ice_lake),('mid',arch_wall),('main',main_terrain),('main',trim),('front',fringe),('front',ice_lip),('main',worn)]:fn(layers[k])
 levels(layers['far']);inlet(layers['mid']);meltwater(layers['midfar']);splice(layers['main'])
 skylight(layers);finish_light(layers);temper(layers)
 return layers
def compose(ls,cam,actor=True):
 x,y,(px,py)=cam;o=Image.new('RGBA',(480,270))
 for k,s in speeds.items():
  if actor and k=='front':o.alpha_composite(Image.fromarray(chen_frame(7)),(px-x-28,py-y-56))
  a,b=math.floor(x*s+.5),math.floor(y*s+.5);o.alpha_composite(ls[k].crop((a,b,a+480,b+270)))
 return o.convert('RGB')
def render(ls,tag):
 board=Image.new('RGB',(960,270*((len(cams)+1)//2)))
 for j,(key,c) in enumerate(cams.items()):
  out=compose(ls,c);big=out.resize((1920,1080),Image.Resampling.NEAREST)
  board.paste(out,(480*(j%2),270*(j//2)))
  if tag:save(big,SC/(tag+'_cam_'+key+'.png'))
  else:
   save(out,P/f'final_cam_{key}.png')
   if key=='0':save(big,P/'final_1920.png')
 if tag:
  save(board,SC/(tag+'_总览.png'));shutil.copyfile(__file__,SC/(tag+'_源码.py'))
 else:
  save(board,P/'十四个机位.png');a=Image.new('RGB',(W,H),lith[12]);a.paste(ls['main'],mask=ls['main'].getchannel('A'));dd=ImageDraw.Draw(a)
  for i,e in enumerate(paths):line(dd,e['points'],gold[9] if i<19 else ice[16],6)
  for a0,b0 in nodes.values():ell(dd,a0,b0,8,8,lith[15])
  save(a.resize((3520,630),Image.Resampling.NEAREST),P/'路线.png')
  for k,v in ls.items():save(v,A/(k+'.png'))
def detached(img):
 # A connection along a row or between neighbouring rows is an exact eight-neighbour component.
 # Only the upper ceiling and the underside of the bed count as world anchors.
 mask=np.asarray(img.getchannel('A'))!=0
 parent=[];spans=[];prev=[]
 def root(i):
  while parent[i]!=i:
   parent[i]=parent[parent[i]];i=parent[i]
  return i
 for y,row in enumerate(mask):
  rr=np.flatnonzero(np.diff(np.r_[False,row,False]));now=[];k=0
  for a,b in rr.reshape(-1,2):
   a=int(a);b=int(b);idx=len(parent);parent.append(idx);now.append((a,b,idx));spans.append((a,b,y,idx))
   while k<len(prev) and prev[k][1]<a:k+=1
   z=k
   while z<len(prev) and prev[z][0]<=b:
    u=root(prev[z][2]);v=root(idx)
    if v!=u:parent[v]=u
    z+=1
  prev=now
 parts={}
 for a,b,y,i in spans:
  j=root(i)
  v=parts.setdefault(j,[a,y,b-1,y,0]);v[0]=min(v[0],a);v[2]=max(v[2],b-1);v[3]=y;v[4]+=b-a
 return sorted([p for p in parts.values() if p[1]>0 and p[3]<mask.shape[0]-1],key=lambda x:-x[4])
def contacts(ls):
 fg=np.asarray(ls['front'].getchannel('A'))>0;main=np.asarray(ls['main'].getchannel('A'))>0
 hero=np.asarray(chen_frame(7))[:,:,3]>0;bad=[];blocked=[];tested=set()
 for e in paths:
  for x in range(e['points'][0][0],e['points'][-1][0]+1):
   y=hgt(e['points'],x)
   if (x,y) in tested:continue
   tested.add((x,y))
   if not main[y:y+3,x].any():bad.append((x,y))
   u,v=cpos((x,y));left=math.floor(1.4*u+.5)+x-u-28;top=math.floor(1.4*v+.5)+y-v-56
   if (hero & fg[top:top+hero.shape[0],left:left+hero.shape[1]]).any():blocked.append((x,y))
 return len(tested),bad,blocked
def inspect_layers(ls,label):
 dest=SC/'逐层';dest.mkdir(exist_ok=True)
 # Native disjoint views, followed by full-sized 4x work on the visible junctions.
 poses=['0','吊运站','冰湖','旧衣','斜脉','观冰檐','东闸']
 for a0,group in [('西湖',poses[:3]),('东北',poses[3:])]:
  sh=Image.new('RGB',(len(group)*480,len(speeds)*270),(58,68,70));dd=ImageDraw.Draw(sh)
  for row,(k,s) in enumerate(speeds.items()):
   for idx,pos in enumerate(group):
    u,v,_=cams[pos];l=round(u*s);t=round(v*s);patch=ls[k].crop((l,t,l+480,t+270))
    sh.paste(patch,(idx*480,row*270),patch.getchannel('A'))
    dd.text((idx*480+5,row*270+5),k,stroke_width=1,stroke_fill='black',fill='white')
  save(sh,dest/(label+'_'+a0+'.png'))
 for row in ['main','midfar','mid','front']:
  z=ls[row];b=Image.new('RGB',z.size,(58,68,70));b.paste(z,mask=z.getchannel('A'))
  save(b.resize((min(2112,b.width),round(min(2112,b.width)*b.height/b.width)),Image.Resampling.NEAREST),dest/(label+'_'+row+'_全幅.png'))
 boxes=[('main',23,305),('main',214,339),('main',930,510),('main',1059,465),('main',1080,550),('main',2317,899),('main',2970,921),('main',3687,1011),('main',4394,295),('main',6823,632),('mid',2780,90),('midfar',1514,378)]
 out=Image.new('RGB',(160*3,100*4),(58,68,70))
 for n,(k,x,y) in enumerate(boxes):
  data=ls[k].crop((x,y,x+160,y+100));out.paste(data,((n%3)*160,(n//3)*100),data.getchannel('A'))
 save(out.resize((out.width*4,out.height*4),Image.Resampling.NEAREST),dest/(label+'_构件4倍.png'))
def check(ls,label):
 msg=['# 灯骨湖 · 原生层、路面和小奥斯卡', '', '悬空按八邻域扫描，像素连到图顶或图底才算有根。方括号为孤块左上、右下和像素数。','']
 for k,v in ls.items():
  assert v.size==dims(k);a=np.asarray(v.getchannel('A'));assert not np.any((a>0)&(a<255))
  floating=detached(v);msg.append(f'{k} {v.size} 悬空 {len(floating)} {floating[:20]}')
 tested,bad,blocked=contacts(ls)
 msg += ['',f'对 {tested} 个独立路面坐标逐列检查。落脚后三像素全空 {len(bad)} {bad[:10]}。临镜层遮住晨的待机轮廓 {len(blocked)} {blocked[:10]}。','']
 print(chr(10).join(msg))
 for key,cam in cams.items():
  rows=check_image(np.asarray(compose(ls,cam).convert('RGBA')),'block_room')
  msg.append(report(rows,key))
 (SC/(label+'_检测.md')).write_text(chr(10).join(msg)+chr(10))
 inspect_layers(ls,label)
if __name__=='__main__':
 ls=make()
 if '--review' in sys.argv:render(ls,sys.argv[sys.argv.index('--review')+1])
 if '--preview' in sys.argv:render(ls,None)
 if '--check' in sys.argv:check(ls,sys.argv[sys.argv.index('--check')+1] if sys.argv.index('--check')<len(sys.argv)-1 else '终版')
