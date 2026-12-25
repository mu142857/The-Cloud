"""照 scripts/mouth.gd 的数一格一格重放钻洞换地方，三对路口来回都放（不开 Godot）。改了 mouth.gd 的数，这里跟着改。
python3 -B 重放洞.py 沟里|窖水|车马店      出 名字_第四轮.gif，打印每格亮度差和画面剩几成没黑"""
from 动图 import *
IN,DARK,OUT_,FREE=.62,.08,.74,.4; INK=np.array([.106,.043,.035])*255; RIM1,RIM2=np.array([.80,.62,.45]),np.array([.50,.29,.18])
GLEAM=[(2,-20,9,(112,92,70)),(2,4,14,(168,142,110)),(4,-8,10,(84,66,52)),(5,14,7,(112,92,70))]
J=json.load(open(R/'data/doors.json'))['mouths']; AT={b['id']:b['at'] for b in json.load(open(R/'data/maps/sand.json'))['blocks']}
对={'沟里':('sand_zhenxi/沟里','sand_qu_x1/下西口'),'窖水':('sand_ji_x2/窖水路口','sand_qu_x1/窖水路口'),'车马店':('sand_zhenxi/车马店口','sand_qu_s1/上西口')}
def ease(x,a,b,much): k=min(1,max(0,(x-a)/(b-a))); return lerp(k,sm(k),much)
def 点(k): b,n=k.split('/'); p=json.load(open(R/f'art/areas/{b}/walk.json'))['nodes'][n]; return np.array([AT[b][0]+p[0],AT[b][1]+p[1]],float)
def 镜(p): return [int(round(max(p[0]-240,640) if p[1]<-700 else max(p[0]-240,-1960))),int(round(p[1]-190))]
yy_,xx_=np.mgrid[0:270,0:480]
def 罩(a,p,rz,h,reach):
    yy=yy_-(p[1]-h+rz); dx=abs(xx_-p[0]); d=np.where(yy<0,np.hypot(dx,yy)-rz,np.maximum(dx-rz,yy_-p[1])); e=d[...,None]; return np.where(e>=reach,INK,a*np.where(e>=reach-3,RIM2,np.where(e>=reach-7,RIM1,1.))),(d<reach).mean()
def 远(p): return max(np.hypot(p[0]-x,p[1]-y) for x in(0,480) for y in(0,270))
def 走(甲,乙,D=.04):
    h0,h1=J[甲],J[乙]; g,to=点(甲),点(乙); out=[]; 剩=[]; land=to+np.array(h1['land'],float); ca,cb=镜(g),镜(land); A=np.array(town(ca,False)).astype(float); B=np.array(town(cb,False)).astype(float); f=h1['land'][0]<0
    for i in range(-4,int((IN+DARK+OUT_+.5)/D)):
        t=i*D; u=t-IN-DARK
        if t<IN: cam,bg,pos=ca,A,g+[np.sign(h0['arch'][0])*min(abs(h0['arch'][0]),90*max(t,0)),0]
        else: cam,bg,pos=cb,B,land
        if t<0: c,mul=0,np.ones(3)
        elif t<IN: k=sm((t-.22)/.32); c=0 if t<.06 else 1 if t<.14 else 2 if t<.24 else 3; mul=np.array([1-k*.66,1-k*.74,1-k*.74])
        elif u<0: c,mul=3,np.array([.3,.22,.22])
        else: k=1-sm(u/.4); c=(3 if u<.18 else 2 if u<.28 else 1) if u<FREE else 0; mul=np.array([1-k*.7,1-k*.78,1-k*.78])
        高=(h0 if t<IN else h1)['arch'][3]; a=bg.copy(); 贴图(a,她_(c,f,高),pos[0],pos[1],cam,f,mul)
        if t<0: 剩.append(1.); out.append(a); continue
        if t<IN: p=(g+h0['arch'][:2]-ca).round(); reach=900 if t<.03 else -19+max(300,远(p)+25)*(1-ease(t,.02,.6,.4)); q=h0
        elif u<0: p=(land-cb).round(); reach=-400; q=h1
        else: p=(land-cb).round(); reach=-12+max(430,远(p)+30)*ease(u,-.04,OUT_,.3)**1.6; q=h1
        if u<OUT_: a,s=罩(a,p,q['arch'][2],q['arch'][3],reach)
        else: s=1.
        at=(pos-cam).round(); wet=sm((t-.38)/.2) if u<0 else 1-sm(u/.2)
        if h0.get('wet') or h1.get('wet'):
            for dy,dx,L,col in GLEAM:
                Y,X0=int(at[1]+dy),int(at[0]+dx)
                if 0<=Y<270: a[Y,max(0,X0):X0+L]=lerp(a[Y,max(0,X0):X0+L],np.array(col,float),wet*.8)
        if IN<=t and u<0: 贴图(a,她_(3,f,高),pos[0],pos[1],cam,f,np.array([.26,.2,.2]))
        剩.append(float(s)); out.append(a)
    return out,剩
if __name__=='__main__':
    n=sys.argv[1]; T='/private/tmp/claude-501/s/258972481156/scratchpad/door/'; 甲,乙=对[n]; w,s=走(甲,乙); v,s2=走(乙,甲); 存('第4轮/'+n+'_第四轮',[w+v],(0,30,480,270))
    条(w[4:46:2]+v[4:46:2],(0,30,480,270),1,T+f'{n}.png',7)
    for 名,a,b in(('去',w,s),('回',v,s2)): print(n,名,'最大一步 %.1f'%max(差(a)),'没黑的',[round(x*100) for x in b[4:42]])
