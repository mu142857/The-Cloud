"""每扇门从头走到尾：跑到门口、站住、按进门、推开、墙让开、站住、转身、出来、墙合上、走开。每 0.1 秒一格，排成一张条子。不开 Godot。
python3 -B -W ignore 推门走一遍.py 出夹 [--早上|--傍晚] [--新] [--左] [--存] 块/屋[#第几扇] …      不写屋名 = 全部
  --改 = 换_推门.py 写进去以后的样子（近处大件跟着暗、墙前的人跟着自己那块墙、出门墙到头顶才弯腰、帘子接得上）
  --新 = 叠上 门里门外 那批贴片   --左 = 从右边跑过来（脸朝左）   --存 = 把每格整屏存成 屋.npz（找毛病.py 用）
屋里前景（room_front.gd）一起画。脚本里的数都从 door.gd、indoor.gd 抄来，和 进出门.py 同一套。环境变量 GT_R = 用哪一份工程"""
import sys,json; from pathlib import Path; A=sys.argv[1:]; 出=Path(A[0]).resolve(); 存='--存' in A; 改='--改' in A; 脸=-1 if '--左' in A else 1; 门名=[a for a in A[1:] if '/' in a]
sys.argv=['x',str(出)]+[a for a in A[1:] if a in('--早上','--傍晚','--新')]+['--前景']; sys.path[:0]=[str(Path(__file__).resolve().parent)]
import 门里门外 as M; D=M.D; D.前=True; L=D.L; import numpy as np, copy; from PIL import Image,ImageDraw,ImageFont
F=1/60; 站=.25; 里=1.3; 转=.25; 出后=1.0; 走=.45; 跑来=.55
class 走一遍(L.Go):
    """刻 = 从按下进门那一拍算起的秒。跑来那段是负的"""
    def __init__(s,h,face=1):
        s.h=h; s.b=b=L.E.g['Body'](); x=h['x']; 起=x-face*150*(跑来-.1); b.ground_x=int(x)-200; b.ground=L.GL(L.ground(h,b.ground_x,401)); b.facing=face; s.face=face
        地=lambda x:(lambda g:(g if g<1e9 else h['y'])-1)(b.floor_at(x)); b.put(L.V2(起,地(起))); s.at=(起,地(起))
        s.hush=s.open=s.dim=0.; s.f=0; s.t=9.; s.push=False; s.act=None; s.anim=0.; s.on=False; s.cover=1.; s.fr={}; s.di=0; s.bt=0.; s.条=[]; T=-(跑来+站)
        def 记(t,名): s.keep(round(t,4)); q=s.fr[round(t,3)]; q['名']=名; s.条.append(q)
        for i in range(int(.3/F)): s.her('',999,64)
        x=起
        while T<-1e-6:                          # 跑过来，刹住
            v=0. if abs(h['x']-x)<.5 else min(150.,max(30.,abs(h['x']-x)/.1)); dx=min(v*F,abs(h['x']-x)); x+=face*dx; s.at=(x,地(x)); s.门(v,face); b.walk(F,L.V2(*s.at),v*face,face if v>15 else 0,False); s.anim=s.anim+F if v<=15 else 0.; s.i=0; s.touch=False; T+=F; 记(T,'来')
        s.at=(h['x'],地(h['x'])); s.act=[1,0.]; s.on=True; s.gi=0; s.step_t=0.
        while T<里+转:
            if T>=里 and b.facing==face and s.act is None: b.facing=-face
            s.step(True); T+=F; 记(T,'进' if T<里 else '转')
        s.act=[-1,0.]; s.on=False; t0=T
        while T<t0+出后+走:
            u=T-t0
            if u>=出后-.05:                        # 出来以后往来路跑开
                v=min(150.,(u-出后+.05)*600); x=s.at[0]-face*v*F; s.at=(x,地(x)); s.act=None if abs(x-h['x'])>16 else s.act; s.钟(False); s.门(v,-face); b.walk(F,L.V2(*s.at),-v*face,-face,False); s.i=0; s.touch=False
            else: s.step(False)
            T+=F; 记(T,'出')
        s.t0=t0
    def 钟(s,on):
        a=s.act; s.act=None; k=(s.b,s.f,s.t,s.push,s.anim); s.b=copy.deepcopy(s.b); L.Go.step(s,on); s.b,s.f,s.t,s.push,s.anim=k; s.act=a
    def 门(s,v,dir_):
        """没在进出的时候：帘子跑过去会掀，木门不动（熟人家的旗子没算）。和 door.gd 的 _brush、_swing 一样"""
        d=s.h['d']; past=(s.at[0]-s.h['x'])*dir_; push=d.get('kind')=='帘' and v>15 and -14<past<28 or s.act is not None or s.open>L.NONE; s.拨(push)
    def 拨(s,push):
        d=s.h['d']
        if 'kind' not in d: return
        tb=(L.PUSH if push else L.BACK)[d['kind']]
        if push!=s.push:
            s.push=push; s.t=0.
            if push and s.f>0: s.t={4:.17,5:.1,6:.1,7:.1}.get(s.f,tb[1][0]) if 改 and d['kind']=='帘' else tb[1][0]
            for t,f in tb:
                if f==s.f and f>0: s.t=t; break
            if not push and s.f in(1,2) and d['kind']=='帘': s.t=.54
        s.t+=F
        for t,f in tb:
            if s.t>=t: s.f=f
def 刻(go): return go.条[::6]
if 改:
    _步=L.Go.step; _她=L.Go.her
    def 步(s,on):
        关=not s.push and s.f==0; _步(s,on); s.cover=1-D.sm(.25,.8,s.dim); d=s.h['d']
        if 关 and s.push and d.get('kind')=='木' and s.h['hole'][3]-s.h['hole'][1]<47: s.t+=.05      # 矮门：门扇和弯腰一起
    def 她(s,pose,high,wide):
        if pose=='fold' and s.act and s.act[0]<0 and s.h['key']!=L.KILN:      # 出门：墙快盖到头顶了才弯
            o=max(s.open-.2/L.SHRINK,0.); top=s.h['box'][1] if o>=1 else max(s.h['box'][1],round(s.h['hole'][1]-max(0.,L.Y2.clear(s.h,L.Y2.front(o,L.ease))))); high=s.at[1]+1-top
        if pose=='fold' and s.act and s.act[0]>0 and s.act[1]<.07 and 'kind' in s.h['d']: pose,high='touch',999
        _她(s,pose,high,wide)
    L.Go.step=步; L.Go.her=她
    from scipy import ndimage as _nd
    # 墙上会晃的挂件（件.json 里写着 front@哪栋 的）：游戏里一栋的一批是一个节点，整批按正中那一点跟着墙走（area.gd 的 _build_hang、door.gd 的 mid）
    import hang_rest as _HR; _停=_HR.still; _藏=[False]
    def _批(key):
        o=[]
        for n,f in _HR.FOLDERS.items():
            if n=='凉沟': continue
            J=json.loads((f/'件.json').read_text()); t=[d for d in J['things'] if d.get('layer','')=='front@'+key]; r=[(*g['at'],g['at'][0]+g['cell'][2],g['at'][1]+g['cell'][3]) for d in t for g in d.get('bits',[])+([dict(at=d['side_at'],cell=d['side'])] if 'side_at' in d else [])]
            if r: a=np.array(r); o.append(({d['name'] for d in t},((a[:,0].min()+a[:,2].max())/2-J['corner'][0],(a[:,1].min()+a[:,3].max())/2-J['corner'][1])))
        return o
    _批们={}
    def _停着(name,x0,y0,w,h_,off=(),layer='main',also=()):
        return _停(name,x0,y0,w,h_,(*off,*(_藏[0] or ())),layer,also)
    _HR.still=_停着
    def 拍(cam):
        """墙前的人按自己正中那一点跟着墙走（door.gd 的 before、left），比墙先没一点"""
        h,q=D.此
        if h is None or q['open']<=L.NONE:
            L.HUSH[1]=0.; return L.shot_(cam)
        批=_批们.setdefault(h['key'],_批(h['key'])); 都={n for q_,_ in 批 for n in q_}
        def 要(w,v,藏=None):
            D._哪[0]=w; L.HUSH[1]=v; _藏[0]=都 if 藏 is None else 藏
            try: return np.array(L.shot_(cam)).astype(float)
            finally: D._哪[0]=''; _藏[0]=False
        几=lambda cx,cy: float(L.Y2.gone(np.float64(min(float(L.Y2.off(np.float64(cx-h['at'][0]),np.float64(cy-h['at'][1]),h['d']['hole'])/L.Y2.reach(h)),1.)),f))
        f=D.墙沿(q); 有,无=要('人',1.),要('无',0.); 挂=sum(((要('无',0.,都-名)-无)*(1-几(*中)) for 名,中 in 批),0.) if q['open']<1 else 0.; 差=np.abs(有-无).max(2)>0; 块,n=_nd.label(差,np.ones((3,3))); X,Y=cam[0]-h['at'][0],cam[1]-h['at'][1]; d=h['d']['hole']; 出_=无.copy()
        for i,sl in enumerate(_nd.find_objects(块)):
            cy=(sl[0].start+sl[0].stop)/2+Y; cx=(sl[1].start+sl[1].stop)/2+X; g=1. if q['open']>=1 else (lambda 远:D.sm(max(远-.25,0.),远+.25,f))(min(float(L.Y2.off(np.float64(cx),np.float64(cy),d))/L.Y2.reach(h),1.)); m=块[sl]==i+1; 出_[sl][m]=(无[sl]+(有[sl]-无[sl])*g)[m]
        出_=出_+挂
        if f<=0: return Image.fromarray(出_.round().clip(0,255).astype(np.uint8))
        g=L.Y2.gone(np.minimum(L.Y2.when(h,X,Y,480,270),1.),f)[...,None] if q['open']<1 else 1.; 全=要('全',1.)
        return Image.fromarray((出_+(全-有)*g).round().clip(0,255).astype(np.uint8))
    L.shot=拍
字=ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',9)
_拍镇=L.shot; _沟={}
def 沟(cam,屋=''):
    """凉沟的崖 town_map 不画，借 tools/lianggou_look.py（它是照沟坐标的）。屋 = 露出哪间"""
    k=(int(cam[0]),int(cam[1]),屋)
    if k not in _沟:
        import subprocess,tempfile
        f=tempfile.mktemp('.png'); r=subprocess.run([sys.executable,'-B','-W','ignore','tools/lianggou_look.py',f,str(k[0]-5440),str(k[1]+3445),'--时段',M.段]+(['--屋',屋] if 屋 else []),cwd=L.R,capture_output=True,text=True); assert Path(f).exists(),r.stderr[-600:]
        _沟[k]=Image.open(f).convert('RGB'); Path(f).unlink()
    return _沟[k].copy()
def 拍沟(cam):
    h,q=D.此
    if h is None or not h['key'].startswith('sand_lg'): return _拍镇(cam)
    外=np.array(沟(cam)).astype(float); f=D.墙沿(q)
    if f>0:
        g=L.Y2.gone(np.minimum(L.Y2.when(h,cam[0]-h['at'][0],cam[1]-h['at'][1],480,270),1.),f)[...,None] if q['open']<1 else 1.; 外=外+(np.array(沟(cam,h['h'])).astype(float)-外)*g
    im=Image.fromarray(外.round().clip(0,255).astype(np.uint8)).convert('RGBA'); L.HOOK.get('外面',id)(im); return im.convert('RGB')
L.shot=拍沟
def 走门(k,n=0):
    h=L.house(k,n); M.备(h); go=走一遍(h,脸); qs=刻(go); W,HH=216,150; 列=11; 行=-(-len(qs)//列); P=Image.new('RGB',(列*(W+2),行*(HH+13)),(24,20,20)); d=ImageDraw.Draw(P); 全=[]; 记=[]
    for i,q in enumerate(qs):
        im,cam=D.格(h,q); im=im.convert('RGB'); x=int(round(h['x']))-cam[0]; x0=min(max(x-W//2,0),480-W); y0=min(max(int(h['y'])-cam[1]+18-HH,0),270-HH); X,Y=i%列*(W+2),i//列*(HH+13); P.paste(im.crop((x0,y0,x0+W,y0+HH)),(X,Y+13)); d.text((X+2,Y+1),f"{q['名']} {q['t']:.1f}  门{q['f']} 墙{q['open']:.2f} 镜{q['dim']:.2f}",fill=(230,210,180),font=字); 全.append(np.array(im)); 记.append(dict(t=q['t'],名=q['名'],f=q['f'],hush=q['hush'],open=q['open'],dim=q['dim'],cam=list(cam),x=float(q['body'].px),y=float(q['body'].py),数=[float(v) for v in D.数(h,q)]))
    名=f"{k.replace('/','_')}{'东' if n else ''}_{M.段}{'_左' if 脸<0 else ''}"; P.save(出/(名+'.png'))
    if 存: np.savez_compressed(出/(名+'.npz'),a=np.array(全,np.uint8),记=json.dumps(dict(k=k,n=n,名=h['name'],门=h['hole'],屋=h['at'],框=h['box'],记=记),ensure_ascii=False))
    print(h['name'],len(qs),'格',flush=True)
if __name__=='__main__':
    出.mkdir(parents=True,exist_ok=True)
    for a in 门名 or [f'{k}#{n}' for k in L.BOOK['houses'] for n in range(len(L.BOOK['houses'][k]['doors']))]:
        k,_,n=a.partition("#"); 走门(k,int(n or 0))
