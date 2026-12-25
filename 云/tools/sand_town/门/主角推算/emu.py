"""把 scripts/hero_body.gd 翻成 Python 跑，再照三个 hero_*.gdshader 一行一行画（从 octo-anim 那边抄来的，它收工会删草稿）。frame(b) 出 150×184 的一张，脚底在 (100, 92)"""
import sys,math; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent)); C=str(Path(__file__).resolve().parents[5]/"cloud_steam")+"/"
import numpy as np, gd2py
from gd2py import V2,L,rt
from PIL import Image
g=gd2py.load(C+"scripts/hero_body.gd"); SHEET=np.array(Image.open(C+"art/hero/hero.png")).astype(int)
SKIN=np.array([(74,34,52),(107,47,60),(140,64,64),(169,85,63),(194,109,75),(215,138,94)]); CUP=(223,165,130); LIGHT=(-.502,-.622,.602)
yy,xx=np.mgrid[:150,:184]; P=28
def body(ground,x0):
    b=g["Body"](); b.ground=L(ground); b.ground_x=x0; return b
def legs(b,first,last,order,grab=False,only=None):
    climb=b.mode=="climb"; curl=b.mode=="curl"; out=np.zeros((150,184,4),int); pts=L([None]*(6*P))
    down=max(b.curl_e if curl else 0,b.flat); hem=b.hem() if not curl else 100+rt(b.curl_gy*b.curl_e)+rt(-13+12*down)
    warp=np.zeros(184)
    if curl:
        c=b.floor_at(b.px)
        for i in range(184):
            q=b.floor_at(b.px+max(-30,min(30,i-92))); warp[i]=rt(max(-7,min(7,rt(q-c))) *b.curl_e) if q<1e9 and c<1e9 else 0
    cut=not climb and not curl and not (b.over and any(l.st!=0 for l in b.legs))
    pyy=yy-warp[None,:]
    for l in b.legs: l.long=b.tube(l,pts,(2.1 if l.i==4 else 1.6) if climb else 1.)
    for i in order[first:last]:
        l=b.legs[i]; wh=3 if b.mode=="ground" and getattr(b,"tuck",0)<=-7 else 1 if climb or b.mode=="hang" or getattr(b,"tuck",0)<0 else (1 if b.curl_e<.1 and b.flat<.5 else 3 if l.far else 2) if curl else 4 if i==5 and grab else 0
        if curl and getattr(b,'tub',0) and i in(3,5): wh=3
        q=pts[i*P:i*P+P]; nf=np.full((150,184),1.0001); nb=nf.copy(); F=np.zeros((3,150,184)); B=F.copy()
        for a,e in zip(q,q[1:]):
            dx,dy=e.x-a.x,e.y-a.y; t=np.clip(((xx-a.x)*dx+(pyy-a.y)*dy)/max(dx*dx+dy*dy,1e-4),0,1); r=a.z+(e.z-a.z)*t; wx=(xx-a.x-dx*t)/r; wy=(pyy-a.y-dy*t)/r; m=np.hypot(wx,wy); beh=np.where(t<.5,a.w,e.w)<0; s=abs(a.w)+(abs(e.w)-abs(a.w))*t-1
            k=beh&(m<nb); nb[k]=m[k]; B[:,k]=np.array([wx[k],wy[k],s[k]]); k=~beh&(m<nf); nf[k]=m[k]; F[:,k]=np.array([wx[k],wy[k],s[k]])
        def paint(W):
            hi=4 if l.far else 5; u=W[2]/max(l.long,1); z=np.sqrt(np.maximum(0,1-W[0]**2-W[1]**2)); lv=np.clip(np.floor((W[0]*LIGHT[0]+W[1]*LIGHT[1]+z*LIGHT[2]+.55)/1.5*hi+.5),0,hi); lv=lv-((pyy<hem+2)&(abs(xx-92)<13)); lv=lv-((W[1]>.62)&(u>.4)); c=SKIN[np.clip(lv,0,5).astype(int)]
            if not l.far: c[(u>.35)&(W[2]%4<.8)&(W[1]>.35)&(W[1]<.95)]=CUP
            return c
        if climb:
            lx=rt(b.lx)-b.px+92; off=abs(xx-lx); wood=abs(off-b.half)<=1.5
            if i!=4:
                for r in b.rungs: wood|=(off<b.half)&(abs(pyy-(rt(r)-b.py+100)-.5)<1.2)
            k=(nb<=1)&(pyy>=hem)&~wood; out[k,:3]=(paint(B)*.74)[k]; out[k,3]=255
        ok=(pyy>=hem)|(wh==3)|((wh in(0,4))&(abs(xx-92)>12)&(pyy>=hem-15))|((wh in(2,4))&(F[2]>l.long*.34)); k=(nf<=1)&ok; out[k,:3]=paint(F)[k]; out[k,3]=255
    if cut:
        for x in range(184):
            G=b.floor_at(b.px-92+x)
            if G<1e9: out[(yy[:,x]>G-b.py+100),x]=0
    return out
def tex(cell,x,y):
    ok=(x>=0)&(x<80)&(y>=0)&(y<76); o=np.zeros(x.shape+(4,),int); o[ok]=SHEET[(cell[1]*76+y[ok]).astype(int),(cell[0]*80+x[ok]).astype(int)]; return o
away=lambda v:np.where(v<0,-np.floor(.5-v),np.floor(v+.5))
FOLD=[45,34,50,38,31,42,48]
def coat(b,cell,place,left,still=False,warp=None):
    f=b.facing; sway=0 if still else b.hem_x*f; push=(0,0) if still else (b.push.x,b.push.y) if f>0 else (b.push.y,b.push.x); puff=0 if still or b.puff<=.3 else 1 if b.puff<=.7 else 2; lean=0 if still else rt(b.lean*f); sit=0 if still else max(int(rt(b.sit)),0); hat=(0,0) if still else (rt(b.hat_x*f),rt(b.hat)); fold=sorted(FOLD[:min(sit,7)])
    def bd(qx,qy):
        r=qy-sit; bad=(r<0)&(sit>0)
        for q in fold: r=r+(r>=q)
        bad|=(r<-4)|(r>=72); x=qx-np.where(r<50,away(lean*np.clip((50-r)/28,0,1)),0)
        if puff:
            bad|=r==53; w=np.minimum(puff,np.floor((r-46)/2)); z=(r>=48)&(r<53); x=np.where(z,np.where(x<39-w,x+w,np.where(x<39,38,np.where(x<39+w,39,x-w))),x)
        t=np.clip((r-41)/13,0,1); s=np.clip((x-39)/12,-1,1); x=x-np.floor(sway*t*t+.5)-np.sign(s)*np.floor(abs(s)*np.where(s<0,push[0],push[1])*2.4*t*t+.5)
        o=tex(cell,x,r+4); o[bad]=0; return o
    px=xx-place[0]; py=yy-place[1]-4
    if warp is not None: py=py-warp[None,:]
    if left: px=79-px
    brim=lambda c:(c[...,3]>127)&(c[...,3]<254.5)
    c=bd(px-hat[0],py-hat[1]); h=brim(c); d=bd(px,py); un=~h&brim(d); e=np.zeros_like(d); found=np.zeros(un.shape,bool)
    for k in range(1,7): q=bd(px,py+k); m=~brim(q)&~found; e[m]=q[m]; found|=m
    d=np.where(un[...,None],np.where((py>=13+max(sit,0))[...,None],e,0),d); c=np.where(h[...,None],c,d); c[...,3]=np.where(c[...,3]>127,255,0); return c
def over(a,b): m=b[...,3]>127; a[m]=b[m]; return a
def coatpart(b,anim,up=0):
    i=int(anim/.2); fr=6 if i%19==18 else i%6
    if b.mode=="air": fr=7 if b.puff>.5 else 0
    elif abs(b.vel)>8: fr=7+int(b.walked/14)%8
    cell=(8+i%6,1) if up==2 and fr<7 else (5+i%6//2,1) if up==1 and fr<7 else (fr,0)
    return coat(b,cell,(51 if b.facing<0 else 54,30+rt(b.bob)),b.facing<0)
def warpc(b,e):
    c=b.floor_at(b.px); return np.array([rt(max(-7,min(7,rt(q-c)))*e) if q<1e9 and c<1e9 else 0 for q in (b.floor_at(b.px+max(-30,min(30,i-92))) for i in range(184))])
def low(b,o,n,wide,ahead,y,anim,mid=None):
    L_=b.facing<0; x=51 if L_ else 54; w=warpc(b,max(b.curl_e if b.mode=='curl' else 0,b.flat)); cell=(n,2)
    if wide>=.9: cell=(2+int(b.walked/6+anim*4)%8,4)
    elif wide>.7: cell=(1,4)
    elif wide>.5: cell=(0,4)
    over(o,coat(b,cell,(x,y),L_,True,w)); 
    if mid is not None: over(o,mid)
    return over(o,coat(b,(n,3),(x+ahead,y),L_,True,w if b.mode=='curl' else np.floor(w*.5+.5)))
def frame(b,anim=0,grab=False,up=0):
    if b.flat>.02 and b.mode!='climb':
        n=int(rt(min(b.flat*1.5,1)*8))
        if b.mode=='curl':
            n=max(n,int(rt(b.curl_k*13))); return low(b,legs(b,0,3,[0,1,2,3,4,5]),n,b.flat*(1-min(1,b.curl_k*3)),0,30+rt(b.curl_gy*b.curl_e),anim,legs(b,3,6,[0,1,2,3,4,5]))
        if b.flat>=1: n+=int(rt(math.sin(b.walked*.11)))
        return low(b,legs(b,0,6,[0,1,2,3,4,5]),n,min(b.flat,getattr(b,"spread",1.)),rt(b.flat*(3 if abs(b.vel)>8 else 1))*b.facing,30+rt(b.bob*.5),anim)
    if b.mode=="curl":
        n=int(rt(b.curl_k*13)); y=30+rt(b.curl_gy*b.curl_e); p=(51 if b.facing<0 else 54,y); c=b.floor_at(b.px); fl=[b.floor_at(b.px+max(-30,min(30,i-92))) for i in range(184)]; w=np.array([rt(max(-7,min(7,rt(q-c)))*b.curl_e) if q<1e9 else 0 for q in fl])
        o=legs(b,0,3,[0,1,2,3,4,5]); over(o,coat(b,(n,2),p,b.facing<0,True,w)); over(o,legs(b,3,6,[0,1,2,3,4,5])); return over(o,coat(b,(n,3),p,b.facing<0,True,w))
    if b.mode=="climb":
        o=legs(b,0,6,[0,1,2,4,3,5]); c=np.zeros((76,80,4),int); return over(o,arms(b))
    o=legs(b,0,5 if grab else 6,[0,1,2,3,4,5]); over(o,coatpart(b,anim,up))
    if grab: over(o,legs(b,5,6,[0,1,2,3,4,5],True))
    return o
NEAR=np.array([(36,58,62),(48,80,74),(70,104,86),(94,132,104)]); FARC=np.array([(20,28,42),(28,44,54),(36,58,62),(50,80,76)]); IV=np.array([(240,231,215),(221,211,191),(176,164,152),(128,112,112)])
FIST=[0,1,1,1,1,0,1,1,1,1,1,2,1,2,1,2,1,2,1,2,1,2,2,3,0,3,2,3,3,0]; OPEN=[1,0,1,0,1,0,1,0,1,1,1,2,1,1,1,1,1,2,0,1,1,1,2,3,0,0,2,2,3,0]
def arms(b):
    px=xx-(51 if b.facing<0 else 54); py=yy-(30+rt(b.bob+b.breath)); px=79-px if b.facing<0 else px; c=np.zeros((150,184,4),int)
    for side in (0,1):
        if side:
            t=np.clip((py-45)/13,0,1); over(c,tex((0,1),px-away(b.hem_x*b.facing*t*t),py)); lu=int(max(0,min(2,rt(b.look_up)))); over(c,tex((1+lu,1),px,py-(max(-1,min(1,rt(b.hat))) if b.look_up<1 else 0))); over(c,tex((4,1),px,py))
        h=b.hands[1-side]; A=b.arm(h); best=np.full(px.shape,99.); u=best*0; W=np.zeros((2,)+px.shape)
        for k in range(12):
            a,d=A[k],A[k+1]-A[k]; t=np.clip(((px-a.x)*d.x+(py-a.y)*d.y)/max(d.dot(d),1e-4),0,1); wx=px-a.x-d.x*t; wy=py-a.y-d.y*t; m=np.hypot(wx,wy); z=m<best; best[z]=m[z]; u[z]=((k+t)/12)[z]; W[0][z]=wx[z]; W[1][z]=wy[z]
        r=2.9-u*.55; v=(W[0]*-.55+W[1]*-.8)/r; lv=np.clip(np.floor(v*1.7+1.9),0,3).astype(int); col=(NEAR if side else FARC)[lv]; col=np.where((u>=.9)[...,None],np.where((v>0)[...,None],(140,64,64),(94,36,52)),col); m=best<=r; c[m]=np.dstack([col,np.full(col.shape[:2],255)])[m]
        q=A[13]; gx=px-math.floor(q.x+.5)+3; gy=py-math.floor(q.y+.5)+2; m=(gx>=0)&(gx<6)&(gy>=0)&(gy<5); T=np.array(FIST if h.hold and h.t>=1 else OPEN); val=np.zeros(px.shape,int); val[m]=T[(gy[m]*6+gx[m]).astype(int)]; z=val>0; c[z]=np.dstack([IV[np.clip(val-1+(1-side),0,3)],np.full(val.shape,255)])[z]
    return c
