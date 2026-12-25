"""飞碟的灯照出来的长影子：左原来、右现在。从上到下：飞碟在 300、180、90 像素外，正到头顶。算法和 cloud_steam/scripts/drone.gd 的 _throw()、drone_cast.gdshader 一样，改数先在这儿看。
python3 -B 飞碟的长影.py [镜头左上角 x y]。不画飞碟自己和压过来的大暗，只看地上的影子（约 5 秒）"""
import sys; A=sys.argv[1:]; import numpy as np; from PIL import Image; from 影 import 开,录,噪,O,地面
墨=np.array((0x2a,0x15,0x12))/255.; 暖=np.array((.61,.45,.37)); 深=.5; 歪=1.1
def 软(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def 形(dx,press,新):
    st=.35+1.15*press
    if not 新: return st,np.clip(dx/150,-1,1)*歪*press
    远=软(0,80,abs(dx)); return st*(.22+.78*远),np.clip(dx/45,-1,1)*歪*(.75+.25*press)
def 投(im,t,x,y,脚,眼,press,新,平):
    m=np.array(t)[...,3]>127; h=min(m.shape[0],脚-y); 中=x+m.shape[1]/2; st,le=形(中-眼,press,新); H,W=im.shape[:2]; k=le*st
    if h<=0 or st<=0: return
    for e in range(int(h*st)+1):
        Y=脚+e; v=h-1-e/st; f=e/max(h*st,1)
        if Y>=H or v<0: break
        xs=np.arange(max(int(x-abs(k)*h-4),0),min(int(x+m.shape[1]+abs(k)*h+4),W)); u=xs-x-le*e; r=int(v); 取=lambda u: (lambda i:(i>=0)&(i<m.shape[1])&m[r,np.clip(i,0,m.shape[1]-1)])(np.floor(u+.5).astype(int))
        on=取(u)
        if 新:
            窄=4.*f*f; on=on&取(u-窄)&取(u+窄)&(噪(u,np.full(len(xs),f*h),7.,2.4,5)>-.60+.62*软(.35,1.,f)); 浓=1-.45*np.floor(np.clip(f+噪(u,np.full(len(xs),f*h),11.,3.,8)*.3,0,.999)*4)/3
        else: 浓=np.ones(len(xs))
        on=on&平[Y,xs]; a=(深*press*浓*on)[:,None]; im[Y,xs]=im[Y,xs]*(1-2*a*(1-暖)) if 新 else im[Y,xs]*(1-a)+墨*a
def 屏(cam):
    T=开(*cam,'noon'); 底,件,人,全=录(T); _,平,_,_=地面(T,底); im=np.array(全.convert('RGB'))/255.; X,Y=cam[0]-T.X0,cam[1]-T.Y0; 列=[]
    for d in (300,180,90,0):
        for 新 in (0,1):
            c=im.copy(); 眼=X+240+d
            press=1-软(60,520,d); 影=np.ones(c.shape)
            for t,x,y in [(q[1],q[2],q[3]) for q in 件 if q[0]=='摊']+人:
                m=np.array(t)[...,3]>127
                if not m.any() or not X-60<x+t.width/2<X+540 or t.width>80: continue
                脚=y+int(np.nonzero(m.any(1))[0].max())+1
                if Y<脚<Y+270: 投(c,t,x,y,脚,眼,press,新,平)
            列.append(Image.fromarray((c[Y+70:Y+270,X:X+480]*255).astype(np.uint8)))
    W=Image.new('RGB',(966*2,4*412),(20,14,14))
    for i,q in enumerate(列): W.paste(q.resize((960,400),0),(i%2*966,i//2*412))
    return W
if __name__=='__main__': 屏((int(A[0]),int(A[1])) if len(A)>1 else (5480,195)).save(O/'看图_飞碟的长影_左改前右改后.png')
