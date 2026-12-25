"""进门到站定、站定到出门，每 0.1 秒一格，底下六条：门扇 / 窗灯 / 外头压暗 / 前墙 / 屋里的光 / 镜头，各走了几成。不开 Godot。
python3 -B -W ignore 进出门.py 出夹 [--旧] [--早上|--傍晚] [--数] [--蹭] 块/屋 …
  --旧 = 改之前的先后（压暗跟着前墙一起，窗灯跟着墙前的人一起没）   --数 = 只打数不拼图   --蹭 = 站在门口每半秒进出一次，看有没有哪一帧跳
主角、门、墙都是 门/六刻.py 那套，压暗用 scripts/indoor.gdshader 真的着色器。屋里傍晚的灯影（sun_room.gdshader）没算"""
import sys,json,math,inspect; from pathlib import Path; H=Path(__file__).resolve().parent; A=sys.argv[1:]; 出=Path(A[0]).resolve(); 旧='--旧' in A; 早='--早上' in A; 屋=[a for a in A[1:] if '/' in a]
待=H.parents[2]/'art/sand_town/沙漠房子/待审/傍晚的灯/lamps'; sys.path[:0]=[str(H.parent/'门')]; sys.argv=['x']+(['--傍晚'] if '--傍晚' in A else [])
import 六刻 as L; import numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageChops
sm=L.sm; Y2=L.Y2
def 暗(h,q): return Y2.share(h,墙沿(q)) if 旧 and q['open']<1 else 1. if 旧 else sm(0,*暗到,q['dim'])
暗到=(.72,); 亮从=.4; 底=.55
def 墙沿(q): return Y2.front(q['open'],L.ease) if q['open']>L.NONE else 0.
def 墙(h,q): return 1. if q['open']>=1 else Y2.share(h,墙沿(q))
def 亮(h,q): return 1. if 旧 else 底+(1-底)*sm(亮从,1,q['dim'])
def 灯(h,q,x,y):
    if 旧: return 1-sm(0,1,q['hush'])
    d=h['d']['hole']; return 1. if q['open']<=L.NONE else 0. if q['open']>=1 else 1-float(Y2.gone(float(Y2.off(np.float64(x-h['at'][0]),np.float64(y-h['at'][1]),d))/Y2.reach(h),墙沿(q)))
def 数(h,q): return [q['f']/4 if h['d'].get('kind')=='木' else min(q['f'],3)/3 if 'kind' in h['d'] else 0,1-灯(h,q,*窗(h)),暗(h,q),墙(h,q),墙(h,q)*亮(h,q),sm(0,1,q['dim'])]
_灯=[(d,q) for d in (L.R/'art/newlook/morning',L.R/'art/newlook/lamps',待) if d.exists() for q in json.loads((d/('件_加.json' if d==待 else '件.json')).read_text())]
def 窗(h):
    for d,q in _灯:
        if q.get('房')==h['key']: return q['在'][0]+6,q['在'][1]+6
    return h['at'][0]+(h['box'][0]+h['box'][2])/2-h['at'][0],h['box'][1]+12
此=[None,None]
def 早灯(m):
    def f(im,where):
        for d,q in _灯:
            when=q.get('时','早')
            if q['层'][:1]!=where or when=='早' and m.PART!='morning' or when=='晚' and (not m.TINT or m.LIGHT['几成']<q['晚']): continue
            k=1.
            if q.get('房') and 此[0] and q['房']==此[0]['key']: k=灯(*此,q['在'][0]+6,q['在'][1]+6)
            if k<=0: continue
            c=Image.open(d/(q['图']+'.png')).convert('RGBA'); w=c.width//q['格']; g=q.get('起',0); c=c.crop((q['框'][0],q['框'][1],q['框'][0]+q['框'][2],q['框'][1]+q['框'][3])) if '框' in q else c.crop((g*w,0,g*w+w,c.height)); at=(q['在'][0]-m.X0,q['在'][1]-m.Y0)
            if not q['加']: c.putalpha(c.getchannel('A').point(lambda v:round(v*k))); m.put(im,c,*at); continue
            l=Image.new('RGB',im.size); l.paste(c.convert('RGB').point(lambda v:round(v*k)),at); a=im.getchannel('A') if im.mode=='RGBA' else None
            r=ImageChops.add(im.convert('RGB'),l); im.paste(r if a is None else Image.merge('RGBA',(*r.split(),a)))
    return f
def 记住(f):                                              # 同一张图同一个地方，天色只染一次
    存={}
    def g(t,x,y,*a):
        k=(hash(t.tobytes()),t.size,x,y,a)
        if k not in 存: 存[k]=f(t,x,y,*a)
        return 存[k].copy()
    return g
_镇=L.town
def 镇(deep):
    新=deep not in L._town; m=_镇(deep)
    if 新: m.morning=早灯(m); m.PART='morning' if 早 else m.PART; m.world=记住(m.world)
    return m
class _源:                                              # town_map 傍晚不画墙上的灯，这里补上
    def getsource(s,f): return inspect.getsource(f).replace('PART == "morning"','PART != "noon"')
L.inspect=_源(); L.town=镇; _帧=L.G.frame
def 帧(d): d['items'][0]['m']['un']['lit_a']=float(亮(*此)); return _帧(d)
L.G.frame=帧
def 压(h,cam,q,me): n=暗(h,q); return L.veil(h,cam,n,me,(墙沿(q),Y2.reach(h)) if q['open']<1 else (9.,1e5)),n
L.dusk=压
def 格(h,q): 此[:]=[h,q]; im,cam=L.moment(h,q); 此[:]=[None,None]; return im,cam
名=['门','窗灯','外头暗','前墙','屋里光','镜头']; 色=[(214,170,110),(255,214,120),(120,96,150),(206,120,96),(255,240,190),(130,170,160)]; 字=ImageFont.truetype('/System/Library/Fonts/PingFang.ttc',11) if Path('/System/Library/Fonts/PingFang.ttc').exists() else ImageFont.truetype('/System/Library/Fonts/STHeiti Light.ttc',11)
刻=[-9.]+[round(i*.1,1) for i in range(1,11)]
def 拼(k):
    h=L.house(k); go=L.Go(h,wait=1.6,out=1.4); W,HH=200,150; 行=[刻,[-.01-round(i*.1,1) if i==0 else -round(i*.1,1) for i in range(0,11)]]; P=Image.new('RGB',(34+11*(W+2),2*(HH+62)),(24,20,20)); D=ImageDraw.Draw(P)
    for r,ts in enumerate(行):
        for i,t in enumerate(ts):
            q=L.at(go,t); im,cam=格(h,q); x=int(round(h['x']))-cam[0]; x0=min(max(x-W//2,0),480-W); y0=190+22-HH; P.paste(im.crop((x0,y0,x0+W,y0+HH)),(34+i*(W+2),r*(HH+62)))
            for j,v in enumerate(数(h,q)): yy=r*(HH+62)+HH+2+j*9; D.rectangle((34+i*(W+2),yy,34+i*(W+2)+W-1,yy+6),fill=(48,42,42)); D.rectangle((34+i*(W+2),yy,34+i*(W+2)+round(v*(W-1)),yy+6),fill=色[j]) if v>.004 else None
        for j,n in enumerate(名): D.text((0,r*(HH+62)+HH-1+j*9),n,fill=色[j],font=ImageFont.truetype(字.path,9))
    P.save(出/f"{h['name']}_{'旧' if 旧 else '新'}{'_早上' if 早 else '_傍晚' if L.EVE else ''}.png"); print(h['name'],'好')
def 打(k):
    h=L.house(k); go=L.Go(h,wait=1.6,out=1.4); print(h['name'],名)
    for t in 刻+[-.01]+[-i/10 for i in range(1,11)]: print('%5.1f '%(0 if t==-9 else t),' '.join('%4.2f'%v for v in 数(h,L.at(go,t))))
def 蹭(k):
    """0.5 秒是定住的时间，最快也只能这么快来回。再加几种半路折回的"""
    h=L.house(k); F=1/60; 坏=0; 最=[0]*6
    for 段 in ([.5]*8,[.6,.5,.7,.5,.5,.9],[1.6,.5,.5,.5,1.2,.5],[.5,1.4,.5,.5,1.6,1.4]):
        s=dict(hush=0.,open=0.,dim=0.); on=False; 前=None; to=L.to
        for d in 段+[1.6]:
            on=not on if d!=1.6 or on else on
            for i in range(round(d/F)):
                s['dim']=to(s['dim'],float(on),F/L.DIM)
                if on:
                    s['hush']=to(s['hush'],1.,F/L.HUSH_)
                    if s['hush']>=1: s['open']=to(s['open'],1.,F/L.GROW)
                else:
                    s['open']=to(s['open'],0.,F/L.SHRINK)
                    if s['open']<.1: s['hush']=to(s['hush'],0.,F/L.HUSH_)
                q=dict(s,f=0); n=数(h,q)[1:]
                if 前: 最=[max(a,abs(b-c)) for a,b,c in zip(最,n,前)]
                if n[2]>.02 and n[1]<n[2]-.02: 坏+=1
                前=n
    print(h['name'],'一帧最多跳',[round(v,3) for v in 最[:5]],'墙比外头先走的帧数',坏)
if __name__=='__main__':
    出.mkdir(parents=True,exist_ok=True)
    for k in 屋: (打 if '--数' in A else 蹭 if '--蹭' in A else 拼)(k)
