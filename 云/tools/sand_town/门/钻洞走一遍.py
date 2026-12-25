"""钻洞换地方照新的 mouth.gd 一格一格重放：四对洞口来回八趟，外加一趟「从头到尾按着 ←」。不开 Godot。改了 mouth.gd 的数，这里跟着改。
python3 -B 钻洞走一遍.py 出夹      出 条子_八趟.png、动图_哪个.gif，打印：黑住那几格是不是一点不剩、镜头动没动、她从哪走到哪"""
import sys; from pathlib import Path; 夹=Path(sys.argv[1]); sys.argv=['x',str(夹/'_.png')]; sys.path.insert(0,str(Path(__file__).resolve().parent))
import 重放洞 as D, numpy as np; from 重放洞 import *; import 六刻 as S; from 洞口她 import 她; from PIL import Image, ImageDraw, ImageFont
IN,DARK,OUT_,FREE,HOLD,STEP,WALK,SIDE=.62,.14,.74,.4,.04,.06,90,6; _m={}; J=D.J; J['sand_ji_x2/窖水路口']['arch']=[2,0,14,46]; D_=1/30
对=list(D.对.values())+[('sand_tukeng/坑壁梯顶','sand_qu_x3/岔渠口')]
def 贴她(a,c,f,高,x,y,cam,mul):
    c=S.stoop(高) if c else 0
    if (c,f) not in _m: _m[c,f]=她(c,f)
    t=_m[c,f]; X,Y=int(round(x))-92-int(cam[0]),int(round(y))-101-int(cam[1]); ys,xs=np.nonzero(t[...,3]>127); v,u=ys+Y,xs+X; ok=(v>=0)&(v<270)&(u>=0)&(u<480); a[v[ok],u[ok]]=t[ys[ok],xs[ok],:3]*mul
def 走(甲,乙,按=0,面=False):
    h0,h1=J[甲],J[乙]; g,to=点(甲),点(乙); land=to+np.array(h1['land'],float); ca,cb=镜(g),镜(land); A,B=(np.array(town(c,False)).astype(float) for c in (ca,cb)); f=h0['arch'][0]<0 if abs(h0['arch'][0])>SIDE else 面; x=g[0]; v=0.; out=[]; 记=[]; 到=False
    for i in range(-3,int((IN+DARK+OUT_+.5)/D_)):
        t=i*D_; u=t-IN-DARK; 新=t>=IN+HOLD
        if not 新:
            if t>=0: d=g[0]+h0['arch'][0]-x; x+=np.sign(d)*min(abs(d),WALK*D_)
        elif not 到:
            到=True; s=h1['land'][0] or (-h1['arch'][0] if abs(h1['arch'][0])>SIDE else 0); f=s<0 if s else f; x=to[0]+h1['arch'][0]
        elif STEP<=u<FREE: d=land[0]-x; x+=np.sign(d)*min(abs(d),WALK*D_)
        elif u>=FREE and 按: f=按<0; v=按*min(225,abs(v)+225/.12*D_); x+=v*D_
        cam,bg,h,y=(cb,B,h1,land[1]) if 新 else (ca,A,h0,g[1])
        if t<0 or u>=FREE: c,mul=0,np.ones(3)
        elif t<IN: k=sm((t-.22)/.32); c=0 if t<.06 else 1 if t<.14 else 2 if t<.24 else 3; mul=np.array([1-k*.66,1-k*.74,1-k*.74])
        else: k=1-sm(max(u,0)/.4); c=3 if u<.18 else 2 if u<.28 else 1; mul=np.array([1-k*.7,1-k*.78,1-k*.78])
        a=bg.copy(); 贴她(a,c,f,h['arch'][3],x,y,cam,mul); s=1.
        口=((to if 新 else g)+h['arch'][:2]-cam).round()
        if 0<=t and u<OUT_:
            reach=-400 if t>=IN and u<0 else (900 if t<.03 else -19+max(300,远(口)+25)*(1-ease(t,.02,.6,.4))) if t<IN else -12+max(430,远(口)+30)*ease(u,-.04,OUT_,.3)**1.6
            a,s=罩(a,口,h['arch'][2],h['arch'][3],reach)
        wet=sm((t-.34)/.12)*(1-sm((t-.5)/.1)) if u<0 else sm(u/.08)*(1-sm((u-.1)/.2))
        if (h0.get('wet') or h1.get('wet')) and wet>0:
            for dy,dx,L,col in GLEAM:
                Y,X0=int(口[1]+dy),int(口[0]+dx)
                if 0<=Y<270: a[Y,max(0,X0):max(0,X0+L)]=lerp(a[Y,max(0,X0):max(0,X0+L)],np.array(col,float),wet*.8)
        out.append(a); 记.append((round(t,3),round(float(s),3),float(np.abs(a-INK).max()),x-(to if 新 else g)[0],tuple(cam)))
    return out,记
if __name__=='__main__':
    F=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',11); 看=[(-.05,'站着'),(.2,'走到洞正中'),(.44,'收黑'),(.55,'快黑'),(.633,'全黑，还没换'),(.7,'全黑，换好了'),(.8,'冒头'),(.9,'走出来'),(1.0,'走出来'),(1.17,'能走了'),(1.4,'张开'),(1.7,'张开完')]; 行=[]; 夹.mkdir(parents=True,exist_ok=True)
    趟=[(a,b,0) for p in 对 for a,b in (p,p[::-1])]+[(*对[2][::-1],-1)]
    for a,b,k in 趟:
        w,r=走(a,b,k); 黑=[q for q in r if IN<=q[0]<IN+DARK]; 出=[q for q in r if q[0]>=IN+HOLD]
        print(a.split('/')[1],'→',b.split('/')[1],'按着←' if k else '','全黑几格',len(黑),'最大残留 %.1f'%max(q[2] for q in 黑),'那头镜头变了',len({q[4] for q in 出})-1,'次  她离路口',[round(q[3]) for q in 出 if q[0]<IN+DARK+FREE+.02])
        叫=lambda q:{'sand_ji_x2/窖水路口':'集市水窖','sand_qu_x1/窖水路口':'暗渠水窖'}.get(q,q.split('/')[1]); 名=叫(a)+'到'+叫(b)+('_按着左' if k else ''); g=[]
        for t,字 in 看:
            i=min(range(len(r)),key=lambda j:abs(r[j][0]-t)); cam=r[i][4]; px=int((点(b) if t>=IN+HOLD else 点(a))[0]-cam[0]); x0=min(300,max(0,px-90)); im=Image.fromarray(w[i].clip(0,255).astype(np.uint8)).crop((x0,64,x0+180,224)); ImageDraw.Draw(im).text((3,2),字+(f'  {名}' if t<0 else ''),(240,215,170),F); g.append(im)
        行.append(g); fr=[Image.fromarray(q.clip(0,255).astype(np.uint8)).quantize(128) for q in w]; fr[0].save(夹/f'动图_{名}.gif',save_all=True,append_images=fr[1:]+[fr[-1]]*10,duration=33,loop=0)
    W=Image.new('RGB',(len(看)*183,len(行)*163),(0,0,0)); [W.paste(im,(i*183,j*163)) for j,g in enumerate(行) for i,im in enumerate(g)]; W.save(夹/'条子_八趟.png'); print(W.size)
