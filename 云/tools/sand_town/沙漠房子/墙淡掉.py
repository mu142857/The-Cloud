"""墙淡掉那一下，一扇门三张：墙还在（她站在门口刚按下）、墙淡到一半、墙没了。整栋房子都框进来。不开 Godot。
python3 -B 墙淡掉.py 出图的文件夹 [--傍晚] [--出来] [--改] [--带 .3] [--倍 2] 块/屋[#第几扇门] …      不写门 = 全部 33 扇
画法全借 ../门/六刻.py 和 凉沟六刻.py（只 import）：前墙、门扇、压暗、她，都照 scripts/door.gd、indoor.gdshader 算"""
import sys,os,json,time,os.path; from pathlib import Path
A=sys.argv[1:]; 出=Path(A[0]).resolve(); 出.mkdir(parents=True,exist_ok=True); 门_=Path(__file__).resolve().parents[1]/'门'; sys.path.insert(0,str(门_)); K=[a for a in A[1:] if a.startswith('sand_')]; 倍=int(A[A.index('--倍')+1]) if '--倍' in A else 2
sys.argv=['x']+[a for a in A if a=='--傍晚']; import 六刻 as S; from PIL import Image,ImageDraw,ImageFont; import numpy as np
import hang_sim as _H
class 吊着:                                                     # hang.gd 新加的 Dangle（屋里吊着的、路牌），tools/hang_sim.py 还没跟上；这儿只要停着的样子
    def __init__(s,d,host): s.d=d
    def paint(s,back,main): [main.cell(g['cell'],*g['at']) for g in s.d['bits']]
_H.MAKE.setdefault('dangle',吊着)
import hang_rest as _R; _still=_R.still
def 停着(name,x0,y0,w,h,off=(),layer='main',also=()):          # 写着 front@哪栋 的（瓦匠长梯），她进了那栋就跟着没（area.gd 的 _build_hang）
    k=S.HUSH[0] if S.HUSH[0] and S.HUSH[1]>.5 else ''; b=json.loads((_R.FOLDERS[name]/'件.json').read_text())['things']
    return _still(name,x0,y0,w,h,(*off,*(d['name'] for d in b if layer=='front' and d.get('layer','')=='front@'+k)),layer,also)
_R.still=停着
_步=S.Go.step
def 步(s,on):                                                   # 前景的大件等墙长回来才回来（stream.gd：屋里有人，或者墙还没了一成以上）
    c=s.cover; o=s.open; _步(s,on); 藏=on or o>.1; s.cover=S.to(c,float(not 藏),S.F/(.2 if 藏 else .3))
if '--前景旧' not in A: S.Go.step=步
现={}
def 暗人(m):                                                    # 没写 fades 的人不让开，indoor.gd 的 _people 把他压到和外头一样暗
    真=m.person
    def person(s):
        t,x,y=真(s); h=现.get('h')
        if h and not s.get('house') and not s.get('fades') and 现['much']>0:
            o=S.BLOCKS.get(s['area'],(0,0)); X,Y=o[0]+s['at'],o[1]+s['y']; r=h['rooms']; a,b,c,d=min(q[0] for q in r),max(q[2] for q in r),min(q[1] for q in r),max(q[3] for q in r)
            if c<Y<d+12:
                k=S.sm(-8,8,min(X-a,b-X))*现['much']; D=(.34,.255,.2) if S.EVE else (.27,.2,.155); v=np.array(t).astype(float); v[...,:3]*=[1+(q-1)*k for q in D]; t=Image.fromarray(v.astype(np.uint8))
        return t,x,y
    m.person=person
if '--框' in A:                                                 # 凉沟的框换成 --框 那个文件夹里的
    _pic=S.pic; _框=Path(A[A.index('--框')+1]).resolve()
    def pic(p):
        q=Path(str(p)); t=_框/q.parent.name/'前墙.png'
        return _pic(t if q.name=='前墙.png' and 'sand_lg_' in str(p) and t.exists() else p)
    S.pic=pic
_town=S.town
def town(deep):
    新=deep not in S._town; m=_town(deep)
    if 新: 暗人(m)
    return m
S.town=town
带=float(A[A.index('--带')+1]) if '--带' in A else S.Y2.BAND; S.Y2.BAND=带        # 让开那条边有多宽（door.gd 的 BAND）
if '--改' in A or '--带' in A:                                  # 压暗用 墙淡掉_改/ 里那份试改的着色器；--带 连 door_part.gdshaderinc 里那个数一起换
    源=(Path(__file__).resolve().parent/'墙淡掉_改/indoor.gdshader' if '--改' in A else S.R/'scripts/indoor.gdshader').read_text(); 夹=(S.R/'scripts/door_part.gdshaderinc').read_text(); assert 'PART_BAND = 0.62' in 夹
    片=出/'_片.gdshader'; 片.write_text(源.replace('#include "res://planets/scripts/door_part.gdshaderinc"',夹.replace('PART_BAND = 0.62','PART_BAND = %.3f'%带))); _frame=S.G.frame; _新='res://planets/'+os.path.relpath(片,S.R)
    def frame(d):
        for i in d['items']:
            if i['m']['shader']=='res://planets/scripts/indoor.gdshader': i['m']['shader']=_新
        return _frame(d)
    S.G.frame=frame
全=[k+('#%d'%i if len(v['doors'])>1 else '') for k,v in S.BOOK['houses'].items() for i in range(len(v['doors']))]; 字=ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',18)
def 沟(h,q):
    global L
    if 'L' not in globals():                                    # 凉沟六刻.py 一 import 就会出图，只取前半截的函数
        import types; f=门_/'凉沟六刻.py'; 源=f.read_text().split('\nrows = []')[0]; L=types.ModuleType('沟'); L.__file__=str(f); sys.argv=['x','-']; exec(compile(源,str(f),'exec'),L.__dict__)
        if '--框' in A:
            真=L.L.load; L.L.load=lambda p,*a:真(str(_框/Path(p).parent.name/'前墙.png') if str(p).endswith('前墙.png') else p,*a)
    return L.moment(h,q)
def 三刻(key,出来=False):
    k,n=(key.split('#')+['0'])[:2]; h=S.house(k,int(n)); go=S.Go(h); T=sorted((t for t in go.fr if (t<0)==出来 and t!=-9),key=abs); 半=min(T,key=lambda t:abs(go.fr[t]['open']-.5))
    帧=[go.fr[-9.],go.fr[半],go.fr[max((t for t in go.fr if t>0))]]; 帧=帧[::-1] if 出来 else 帧; r=[]
    for q in 帧: 现.update(h=h,much=S.Y2.share(h,S.Y2.front(q['open'],S.ease)) if S.NONE<q['open']<1 else float(q['open']>=1)); im,cam=(沟 if k.startswith('sand_lg') else S.moment)(h,q); im=im if isinstance(im,Image.Image) else Image.fromarray(im); r.append((im.convert('RGB'),cam))
    return h,go,帧,r
def 框(h,cam):
    b=h['box']; x0,y0,x1,y1=b[0]-cam[0]-26,b[1]-cam[1]-60,b[2]-cam[0]+26,b[3]-cam[1]+22; x0,x1=(x0,x1) if x1-x0<=300 else (h['x']-cam[0]-150,h['x']-cam[0]+150); return [int(round(v)) for v in(max(0,x0),max(0,y0),min(480,x1),min(270,y1))]
if __name__=='__main__':
    for key in K or 全:
        t0=time.time(); h,go,帧,r=三刻(key,'--出来' in A); P=[im.crop(框(h,c)) for im,c in r]; W=max(p.width for p in P); H=max(p.height for p in P); o=Image.new('RGB',(3*(W+4)*倍,H*倍+22))
        for i,p in enumerate(P): o.paste(p.resize((p.width*倍,p.height*倍),0),(i*(W+4)*倍,22))
        名=h['name']+('东' if key.endswith('#1') else '')+('_傍晚' if S.EVE else '')+('_出来' if '--出来' in A else ''); ImageDraw.Draw(o).text((4,1),名,font=字,fill='white'); o.save(出/(名+'.png')); print(名,o.size,round(time.time()-t0,1),'秒',flush=True)
