"""暗渠 1830 那口盖着木格栅的井漏下来的光：木条把光切成六条，出了井底往下散开，落到墙脚连成一片，墙脚那道石沿接得最亮。
原来是一格一格的平行四边形，像浮着的砖。只重画 sand_qu_x1、x2 两张 光柱.png 里这一处，别的不碰。渠铺.py 重跑过就再跑一遍这个：
  python3 -B 格栅光.py            写回 逆光/暗渠/sand_qu_x1、x2/光柱.png
  python3 -B 格栅光.py 试 出图    只出试样"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image
D=Path(__file__).resolve().parents[3]/'art/sand_town/逆光/暗渠'; X0,X1,Y0,Y1=1080,1300,0,284; 井,井底,脚=1190,128,271
def 噪(X,Y,gx,gy,sd):
    r=np.random.RandomState(sd).rand(997); f=lambda i,j: r[(i*131+j*7919)%997]; u,v=X/gx,Y/gy; i,j=np.floor(u).astype(int),np.floor(v).astype(int); a,b=u-i,v-j; a,b=a*a*(3-2*a),b*b*(3-2*b)
    return 2*((f(i,j)*(1-a)+f(i+1,j)*a)*(1-b)+(f(i,j+1)*(1-a)+f(i+1,j+1)*a)*b)-1
def 画(洞):
    Y,X=np.mgrid[Y0:Y1,X0:X1].astype(float); t=np.clip((Y-井底)/(脚-井底),0,1); 散=1+1.75*t**1.15; u=(X+.5-井-7*t)/散                      # u：在井口那一头是第几格
    u=u+(.12+.16*t)*噪(X,Y,17,7,61)+.14*噪(X,Y,5,3,62)                                       # 墙面凹凸，边不直
    条=[(-11.6,1.5,.50),(-7.0,1.9,.86),(-2.1,1.7,.72),(2.8,2.1,1.0),(7.9,1.5,.80),(12.0,1.2,.42)]      # 中心、半宽、亮：木条旧了，宽窄不一
    L=np.zeros(X.shape)
    for c,w,k in 条:
        d=np.abs(u-c)/w; L=np.maximum(L,k*np.where(d<.62,1,np.where(d<1.12,.62,0)))
    摊=np.clip((Y-脚+74-.35*np.abs(X-井-7)+6*噪(X,Y,23,40,63))/74,0,1)                                              # 离墙脚六十格以内，光摊开，缝里也有一点
    边=np.abs(u)/(14.6+1.2*噪(X,Y,19,9,64)); 底=np.where(边<.8,.34,np.where(边<1.04,.18,0))*摊**1.2
    高=.16+.62*摊**1.5                                                                       # 半空里只有淡淡几道
    A=np.maximum(L*高,底+L*高*.8); A=np.where(Y<井底+4,L*.17*np.clip(Y/70,0,1),A)
    A=np.where(Y>=脚,A*1.08*(1-.09*(Y-脚)),A); 横=(np.abs(Y-(脚-31)+.10*(X-井)+1.5*噪(X,Y,13,9,65))<1.3)&(Y<脚); A=np.where(横,A*.55,A)       # 格栅上那根横撑
    A=np.floor(np.clip(A,0,1)*9+.45+.30*噪(X,Y,7,3,66))/9; A[A<.09]=0; A[~洞]=0; return np.round(np.clip(A,0,1)[...,None]*np.array([124,102,68])).astype(np.uint8)
def 洞在():
    m=np.hstack([np.array(Image.open(D/k/'main.png').convert('RGBA'))[Y0:Y1,:,3] for k in('sand_qu_x1','sand_qu_x2')])[:,X0:X1]>0
    Y,X=np.mgrid[Y0:Y1,X0:X1]; return ~m|(Y>=脚)&(Y<脚+9)
if __name__=='__main__':
    g=画(洞在()); 图={k:Image.open(D/k/'光柱.png') for k in('sand_qu_x1','sand_qu_x2')}; a=np.hstack([np.array(q.convert('RGB')) for q in 图.values()]); a[100:300,1100:1300]=0; a[Y0:Y1,X0:X1]=np.maximum(a[Y0:Y1,X0:X1],g)
    if '试' in sys.argv: Image.fromarray(a[Y0:Y1,X0:X1]).save(sys.argv[2])
    else:
        for i,k in enumerate(图): Image.fromarray(a[:,1200*i:1200*(i+1)]).save(D/k/'光柱.png',optimize=True)
