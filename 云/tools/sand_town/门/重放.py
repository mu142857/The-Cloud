"""照 scripts/door.gd 的数一格一格重放进门出门（不开 Godot），看样子、量亮度差、试「走到一半反着按」。改了 door.gd 的数，这里跟着改。
python3 -B 重放.py 瓦匠家|面铺 [反]      反 = 再出一串中途反着按的"""
from 动图 import *
HUSH,GROW,SHRINK,DIM,FREE,LEAVE,NONE=.22,.56,.54,.78,.5,.16,.002
PUSH={'木':[(.08,0),(.12,1),(.17,2),(.21,3),(.27,4)],'帘':[(.06,0),(.1,1),(.17,2),(.23,3)]}
BACK={'木':[(0,4),(.3,3),(.46,2),(.58,1),(.66,0),(.74,1),(.86,0)],'帘':[(0,3),(.12,4),(.22,5),(.36,6),(.54,7),(.72,6),(.86,0)]}
BODY=[(60,46),(52,40),(42,33),(38,29)]; D=.02
def e_(k): return lerp(k,sm(k),.5)
def 长(o): return np.sqrt(1+3*e_(min(1,max(0,o))))-1
def 去(a,b,s): return b if abs(b-a)<=s else a+np.sign(b-a)*s
class 门:
    def __init__(s,屋_,类): s.w=屋_; s.k=类; s.inside=False; s.open=s.hush=s.dim=0.; s.f=0; s.lt=9.; s.push=False; s.act=None; s.记=[]
    def 按(s,dir):
        if s.act and not s.act['free']:
            if s.act['t']>.1 and dir!=s.act['dir']: s.act['next']=not s.act['next']
            return
        s.inside=dir>0; s.act=dict(dir=dir,t=0.,next=False,free=False)
    def 步(s,dt,走=False):
        on=s.inside; s.dim=去(s.dim,float(on),dt/DIM)
        if on:
            s.hush=去(s.hush,1.,dt/HUSH)
            if s.hush>=1: s.open=去(s.open,1.,dt/GROW)
        else:
            s.open=去(s.open,0.,dt/SHRINK)
            if s.open<.1: s.hush=去(s.hush,0.,dt/HUSH)
            if s.hush>0 or s.dim>0: s.open=max(s.open,NONE*.5)
        push=s.act is not None or s.open>NONE; tb=(PUSH if push else BACK)[s.k]
        if push!=s.push:
            s.push=push; s.lt=0.
            if push and s.f>0: s.lt=tb[1][0]
            for t,f in tb:
                if f==s.f and s.f>0: s.lt=t; break
            if not push and s.f in(1,2) and s.k=='帘': s.lt=.54
        s.lt+=dt
        for t,f in tb:
            if s.lt>=t: s.f=f
        # 她：返回 (姿势 0–3, 多宽, 在墙后, 触手, 偏多少, 亮)
        她们=(0,64,False,False,0,1.); a=s.act
        if a:
            a['t']+=dt; t=a['t']
            if not a['free'] and t>=FREE-1e-9:
                a['free']=True
                if a['next']: s.act=None; s.按(-a['dir']); a=s.act; t=0.
            elif a['free'] and 走 and a['dir']>0: s.act=None; return 她们
        a=s.act
        if a:
            宽=min(s.门宽-1+(s.洞宽()-s.门宽)*.8,64); 折=3 if 宽<36 else 2 if 宽<44 else 1 if 宽<54 else 0; 亮=lerp(.74,1,sm(长(s.open)*1.4))
            if a['dir']>0:
                if t<HUSH: 她们=(1 if t<.1 else 2,64,False,True,0,1.)
                elif a['free'] and 宽>=60: s.act=None
                else: 她们=(折,宽,True,False,0,亮)
            elif a['free']:
                k=(t-FREE)/LEAVE; 她们=(2 if k<.5 else 1 if k<1 else 0,64,False,False,0,1.)
                if t>1.1 or 走 and t>.72: s.act=None
            else: 她们=(min(折,1 if t<.1 else 2 if t<.2 else 3),宽,True,False,round(9*e_(min(1,max(0,(t-.34)/.1)))-5*sm((t-.45)/.05)),亮)
        return 她们
    def 洞宽(s): L,_,Q,_=s.w.甲(长(s.open))[2]; return Q-L
def 演(n,剧本,秒):
    """剧本 = [(几秒, 'in'|'out')]；走 = 哪段时间她往旁边走 (从, 到, 方向)"""
    key,洞,dr,物,线,挪=家[n]; d=[q for q in houses() if q['key']==key][0]; X=d['o'][0]+d['doors'][0][0]; Y=d['o'][1]+d['doors'][0][1]; cam=[int(X)-(170 if dr>0 else 310),int(Y)-201]
    s=屋(key,n,洞,cam,线,挪); m=门(s,'木' if len(s.F)==5 else '帘'); m.门宽=s.门[2]-s.门[0]; r0,r1=s.h['rooms'][0][0]+s.h['o'][0],s.h['rooms'][0][2]+s.h['o'][0]; L=(((r0+r1)/2-240)-cam[0])*.55 if r1-r0<480 else 0
    键=[q for q in 剧本 if q[1] in('in','out')]; 步_=[q for q in 剧本 if q[1]=='走']; x=float((s.门[0]+s.门[2])/2+cam[0]) if not 步_ or 步_[0][0]>0 else X; out=[]; f=dr<0; 按过=0; xx=x; N=int(round(秒/D))
    for i in range(N):
        t=i*D
        while 按过<len(键) and t>=键[按过][0]-1e-9: m.按(1 if 键[按过][1]=='in' else -1); f=(dr<0) if 键[按过][1]=='in' else (dr>0); 按过+=1
        走=[q for q in 步_ if q[0]<=t<q[2]]; 动=bool(走) and (m.act is None or m.act['free'])
        if 动: xx+=走[0][3]*RUN*D; f=走[0][3]<0
        c,宽,后,手,偏,亮=m.步(D,动)
        if i%2: continue
        r=长(m.open) if m.open>NONE else 0; 淡=sm(m.hush); vd=sm(m.dim)
        def 画(a,clip):
            if 手: 贴图(a,她_(c,f),xx,Y,cam,f); 贴图(a,触手(15-min(2,int(m.act['t']/.08)) if m.act else 13,f),xx,Y,cam,f)
            elif 动: 贴她(a,xx,Y,cam,'run',int(t/.1)%6,f)
            else: 贴图(a,挤('curl' if c else 'idle',c,f,宽),xx+偏*(-1 if f else 1),Y,cam,f,亮,clip)
        me=(xx,Y,'curl' if c else 'idle',c,f) if not 后 and not 动 else (xx,Y,'run',int(t/.1)%6,f) if 动 else None
        a=s.帧(m.f,r,画,后,0,淡); out.append(收(a*veil(s.h,cam,m.dim,me),cam,L*vd))
    return s,out,dr,cam
if __name__=='__main__':
    n=sys.argv[1]; T='/private/tmp/claude-501/s/258972481156/scratchpad/door/'; dr=家[n][2]; 裁=(60,60,340,220) if dr>0 else (140,60,420,220)
    if len(sys.argv)>2:
        行=[]
        for 剧本 in ([(0,'in'),(.3,'out')],[(0,'in'),(.6,'out')],[(0,'in'),(1.6,'out'),(1.9,'in')]): _,w,_,_=演(n,剧本,3.0); 行.append(w); print(剧本,'最大一步 %.1f'%max(差(w)))
        存(n+'_走到一半反着按',行,裁); 条(行[1][:32],裁,1,T+'strip.png',7); sys.exit()
    _,w,_,_=演(n,[(.4,'in'),(1.0,'走',1.3,dr),(1.7,'走',2.0,-dr),(2.3,'out'),(3.1,'走',3.8,-dr)],4.6); g=差(w)
    存(n+'_第三轮',[w],裁); 条(w[10:10+24],裁,1,T+'strip.png',6); 条(w[57:57+28],裁,1,T+'strip2.png',7); print(n,'进 最大一步 %.1f 出 %.1f'%(max(g[9:40]),max(g[56:90]))); print([round(float(v),1) for v in g[9:40]])
