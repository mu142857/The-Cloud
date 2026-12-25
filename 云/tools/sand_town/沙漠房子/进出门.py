"""进门到站定、站定到出门，每 0.1 秒一格，底下六条：门扇 / 窗灯 / 外头压暗 / 前墙 / 屋里的光 / 镜头，各走了几成。不开 Godot。
python3 -B -W ignore 进出门.py 出夹 [--旧] [--早上|--傍晚] [--数] [--蹭] 块/屋 …
  --前景 = 拼整屏（缩一半），加第七条：屋里的前景（前景/屋里新/位置.json，sand-key 的）滑进来几成。照 dim 算：滑=(从,到)，亮=(从,到)
  --一轮 = 第 1 轮的样子：墙上挂的东西跟着人先没、她自己一点不暗、屋里的光从按下去就往她身上照。对照用
  --旧 = 改之前的先后（压暗跟着前墙一起，窗灯跟着墙前的人一起没）   --数 = 只打数不拼图   --蹭 = 站在门口每半秒进出一次，看有没有哪一帧跳
主角、门、墙都是 门/六刻.py 那套，压暗用 scripts/indoor.gdshader 真的着色器。暗到、亮从、底 就是 indoor.gd 的 LEAD、LATE、LOW，要一起改。屋里傍晚的灯影（sun_room.gdshader）没算"""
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
滑=(.5,.95); 亮起=(.8,1.); 前='--前景' in A; 新前=H.parents[2]/'art/sand_town/前景/屋里新'
_件={}
def 件(h):
    if h['key'] not in _件:
        k=next((k for k in json.loads((新前/'位置.json').read_text())['件'] if k['house']==h['key']),None)
        if k:
            g=np.array(Image.open(新前/k['图']).convert('RGBA')).astype(float); g[...,:3]*=k.get('晚色',[1,1,1]) if L.EVE else 1; ys,xs=np.nonzero(g[...,3]>127); k=dict(k,g=g,框=(xs.min(),ys.min(),xs.max()+1,ys.max()+1))
        _件[h['key']]=k
    return _件[h['key']]
def 滑几成(q): return sm(*滑,q['dim'])
def 藏(k,X,Y):
    # 整个退到屏幕外头要挪多少：吊着的往上，立着的往近的那边
    l,t_,r_,b=[int(v) for v in k['框']]; l+=X; r_+=X; t_+=Y; b+=Y
    if t_<=0 and b<262: return 0,-b
    return (-r_,0) if l+r_<480 else (480-l,0)
def 摆前景(im,h,q,cam):
    k=件(h); s=滑几成(q)
    if not k or s<=0: return im
    X=round(k['at'][0]-cam[0]-(cam[0]-k['ref'])*(k['speed']-1)); Y=k['at'][1]-cam[1]; dx,dy=藏(k,X,Y); X+=round(dx*(1-s)); Y+=round(dy*(1-s))
    n=暗(h,q); 黑=1-(1-np.array([.34,.255,.2] if L.EVE else [.27,.2,.155]))*n; g=k['g'].copy(); e=sm(*亮起,q['dim']); g[...,:3]*=黑*(1-e)+e; o=im.convert('RGBA'); c=Image.new('RGBA',im.size); c.paste(Image.fromarray(g.round().astype(np.uint8)),(X,Y)); o.alpha_composite(c); return o.convert('RGB')
# ---- 第 2 轮：墙上的东西跟着自己那块墙（door.gd 的 _strip）、她跟着暗一点（indoor.gd 的 HERS）、屋里的光等墙让开才照到她（air.gd 的 IN_FROM）
一轮='--一轮' in A or 旧; 她留=.72; 照从=.28; _哪=['']; _灰={'sand_qu_x2/tao':.55,'sand_lg_an/quan':.6,'sand_yaopo/yao':.8}
def _没(f,block):
    if not f or not L.HUSH[0] or L.HUSH[0]!=(f if '/' in f else block+'/'+f): return False
    return L.HUSH[1]>.5 if not _哪[0] else _哪[0]=='全' or _哪[0]=='人' and block!='' and 's' in sys._getframe(1).f_locals and sys._getframe(1).f_locals['s'].get('fades')==f
L.gone=_没; _拍=L.shot
def 拍(cam):
    h,q=此
    if 一轮 or h is None or q['hush']<=0: return _拍(cam)
    def 要(w):
        _哪[0]=w
        try: return np.array(L.shot_(cam)).astype(float)
        finally: _哪[0]=''
    k=1-float(sm(0,1,q['hush'])); f=墙沿(q); 有=要('人')
    if f<=0: return Image.fromarray((有+(要('无')-有)*k).round().clip(0,255).astype(np.uint8))
    g=Y2.gone(np.minimum(Y2.when(h,cam[0]-h['at'][0],cam[1]-h['at'][1],480,270),1.),f)[...,None] if q['open']<1 else 1.; 无=要('全')
    return Image.fromarray((有+(无-有)*g).round().clip(0,255).astype(np.uint8))
L.shot=拍; _画她=L.draw_her; _P=[None]
def 光里():
    if _P[0] is None:
        sys.path[:0]=[str(H.parent/'街影'),str(H.parents[2]/'art/sand_town/主角/_design')]; import 屋里的人 as P; _P[0]=P
    return _P[0]
def 照几成(q): return sm(0. if 一轮 else 照从,1,q['dim'])
def 画她(q):
    a=_画她(q); h=此[0]; P=光里(); 段='evening' if L.EVE else 'morning' if 早 else 'noon'; b=q['body']; k=float(照几成(q))
    if h is None: return a
    种=P.种['主角']; l=P.lab(a[...,:3].astype(float)); 时=P.R.SUN['时段'].get(段,P.R.SUN['时段']['noon']); o=P.rgb(P.tone(l,np.array(种['晒'],float))*.7+P.tone(l,np.array(种['影'],float))*.3)*np.array(时.get('亮',[1,1,1]))
    if k>0 and h['key'] in P.R.T: 里,_=P.上色(h['key'],段,a,(int(b.px)-92-h['at'][0],int(b.py)-100-h['at'][1],92,100),'主角'); o=o+(里-o)*k
    z=a.copy(); z[...,:3]=np.clip(o,0,255); return z
L.draw_her=画她
def 数(h,q): return [q['f']/4 if h['d'].get('kind')=='木' else min(q['f'],3)/3 if 'kind' in h['d'] else 0,1-灯(h,q,*窗(h)),暗(h,q),墙(h,q),墙(h,q)*亮(h,q),sm(0,1,q['dim'])]+([滑几成(q)] if 前 else [])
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
import importlib.util as _U
_找=_U.spec_from_file_location
def _早找(n,p,*a,**k):                                    # town_map 载入时就看是哪一段，后改 PART 不会染天色
    if str(p).endswith('town_map.py') and '--时段' not in sys.argv: sys.argv+=['--时段','morning']
    return _找(n,p,*a,**k)
if 早: _U.spec_from_file_location=_早找
_镇=L.town
def 镇(deep):
    新=deep not in L._town; m=_镇(deep)
    if 新: m.morning=早灯(m); m.PART='morning' if 早 else m.PART; m.world=记住(m.world)
    return m
class _源:                                              # town_map 傍晚不画墙上的灯，这里补上
    def getsource(s,f): return inspect.getsource(f).replace('PART == "morning"','PART != "noon"')
L.inspect=_源(); L.town=镇; _步=L.Go.step
def 步(s,on):                                            # 出门时近处的大件等墙长回来才回来（stream.gd 的 indoors），六刻.py 里是马上就回
    c=s.cover; _步(s,on); s.cover=c if not on and s.open>.1 else s.cover
L.Go.step=步; _帧=L.G.frame
def 帧(d): d['items'][0]['m']['un']['lit_a']=float(亮(*此)); return _帧(d)
L.G.frame=帧
def 压(h,cam,q,me):
    n=暗(h,q); v=L.veil(h,cam,n,me if 一轮 else None,(墙沿(q),Y2.reach(h)) if q['open']<1 else (9.,1e5))
    if not 一轮 and me is not None and n>0: v=np.array(v); v[me]=np.maximum(v[me],1-n*_灰.get(h['key'],1)*(1-她留)*(1-np.array([.34,.255,.2] if L.EVE else [.27,.2,.155])))
    return v,n
L.dusk=压
def 格(h,q): 此[:]=[h,q]; im,cam=L.moment(h,q); 此[:]=[None,None]; return (摆前景(im.convert('RGB'),h,q,cam) if 前 else im),cam
def 比(k):
    """上排第 1 轮、下排这一轮，墙让开前后那几格，原大"""
    global 一轮
    h=L.house(k); go=L.Go(h,wait=1.2,out=1.0); ts=[.1,.2,.3,.4,.5,.6,-.2,-.35,-.5]; W,HH=230,150; P=Image.new('RGB',(len(ts)*(W+2),2*(HH+2)))
    for j,o in enumerate((True,False)):
        一轮=o
        for i,t in enumerate(ts):
            im,cam=格(h,L.at(go,t)); x=int(round(h['x']))-cam[0]; x0=min(max(x-W//2,0),480-W); y0=min(max(int(h['y'])-cam[1]+20-HH,0),270-HH); P.paste(im.convert('RGB').crop((x0,y0,x0+W,y0+HH)),(i*(W+2),j*(HH+2)))
    P.save(出/f"比_{h['name']}{'_早上' if 早 else '_傍晚' if L.EVE else ''}.png"); print(h['name'],'比好')
名=['门','窗灯','外头暗','前墙','屋里光','镜头','前景']; 色=[(214,170,110),(255,214,120),(120,96,150),(206,120,96),(255,240,190),(130,170,160),(235,140,170)]; 字=ImageFont.truetype('/System/Library/Fonts/PingFang.ttc',11) if Path('/System/Library/Fonts/PingFang.ttc').exists() else ImageFont.truetype('/System/Library/Fonts/STHeiti Light.ttc',11)
刻=[-9.]+[round(i*.1,1) for i in range(1,11)]
def 拼(k):
    h=L.house(k); go=L.Go(h,wait=1.6,out=1.4); W,HH=(240,135) if 前 else (200,150); 高=HH+(72 if 前 else 62); 行=[刻,[-.01-round(i*.1,1) if i==0 else -round(i*.1,1) for i in range(0,11)]]; P=Image.new('RGB',(34+11*(W+2),2*高),(24,20,20)); D=ImageDraw.Draw(P)
    for r,ts in enumerate(行):
        for i,t in enumerate(ts):
            q=L.at(go,t); im,cam=格(h,q); x=int(round(h['x']))-cam[0]; x0=min(max(x-W//2,0),480-W); y0=190+22-HH; P.paste(im.convert('RGB').resize((W,HH),Image.BOX) if 前 else im.crop((x0,y0,x0+W,y0+HH)),(34+i*(W+2),r*高))
            for j,v in enumerate(数(h,q)): yy=r*高+HH+2+j*9; D.rectangle((34+i*(W+2),yy,34+i*(W+2)+W-1,yy+6),fill=(48,42,42)); D.rectangle((34+i*(W+2),yy,34+i*(W+2)+round(v*(W-1)),yy+6),fill=色[j]) if v>.004 else None
        for j,n in enumerate(名[:7 if 前 else 6]): D.text((0,r*高+HH-1+j*9),n,fill=色[j],font=ImageFont.truetype(字.path,9))
    P.save(出/f"{h['name']}_{'旧' if 旧 else '新'}{'_早上' if 早 else '_傍晚' if L.EVE else ''}{'_前景' if 前 else ''}.png"); print(h['name'],'好')
def 打(k):
    h=L.house(k); go=L.Go(h,wait=1.6,out=1.4); print(h['name'],名)
    for t in 刻+[-.01]+[-i/10 for i in range(1,11)]: print('%5.1f '%(0 if t==-9 else t),' '.join('%4.2f'%v for v in 数(h,L.at(go,t))))
def 蹭(k):
    """0.5 秒是定住的时间，最快也只能这么快来回。再加几种半路折回的"""
    h=L.house(k); F=1/60; 坏=0; 最=[0]*7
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
    for k in 屋: (比 if '--比' in A else 打 if '--数' in A else 蹭 if '--蹭' in A else 拼)(k)
