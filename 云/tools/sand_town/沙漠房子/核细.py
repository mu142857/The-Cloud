"""python 核细.py <成品文件夹>：每栋的房间盖没盖严、门口能不能进、踩的线底下有没有东西、有没有半透明和纯色方块、窗和口在不在图里。"""
import sys,json; from pathlib import Path; from PIL import Image; import numpy as np
P=Path(sys.argv[1]); H={}
for 块,dx,dy in(('sand_huaishu',0,0),('sand_yaopo',1440,-270),('sand_zhenxi',-1960,0)):                    # 窑坡那块换成镇子坐标
    for h in json.load(open(Path(__file__).resolve().parents[4]/f'cloud_steam/art/areas/{块}/walk.json'))['houses']:
        H[h['id']]=dict(h,rooms=[[a+dx,b+dy,c+dx,e+dy] for a,b,c,e in h['rooms']],enters=[h['enter']+dx]+[q[0]+dx for q in h.get('doors',[])])
for 块,dx,dy in(('sand_qu_s3',2400,0),('sand_qu_x2',1200,560)):
    for h in json.load(open(Path(__file__).resolve().parents[4]/f'cloud_steam/art/areas/{块}/walk.json'))['houses']: H[h['id']]=dict(h,rooms=[[a+dx,b+dy,c+dx,e+dy] for a,b,c,e in h['rooms']],enters=[h['enter']+dx])
_h=next(h for h in json.load(open(Path(__file__).resolve().parents[4]/'cloud_steam/art/areas/sand_qu_s2/walk.json'))['houses'] if h['id']=='gang'); H['茶铺_gang']=dict(_h,rooms=[[a+1200,b,c+1200,e] for a,b,c,e in _h['rooms']],enters=[_h['enter']+1200])      # 暗渠的大缸茶铺，和缸婆家重名
线=dict(xie=[((2434,350),(2552,350))],茶铺_gang=[((1352,128),(1630,128)),((1600,300),(1700,300))],gang=[((26,325),(170,325))],mian=[((222,311),(437,311)),((421,298),(441,298))],pi=[((594,263),(858,263)),((860,264),(886,275))],
  yan=[((912,276),(920,260)),((920,260),(935,249)),((935,249),(950,243)),((950,243),(972,240)),((972,240),(994,243)),((994,243),(1009,249)),((1009,249),(1020,256)),((1020,256),(1030,272))],pu=[((1426,304),(1626,304))],yao=[((1838,327),(2430,105))])       # 踩的线（镇子坐标）
坏=0
def 说(ok,*a):
    global 坏
    if not ok: 坏+=1; print('  不对',*a)
for d in sorted(p for p in P.iterdir() if (p/'前墙.png').exists()):
    J=json.load(open(d/'说明.json')); i=J['id']; x0,y0=J['at']; I={f.stem:np.array(Image.open(f)) for f in d.glob('*.png')}; print(i,sorted(I)); A=lambda n: I[n][...,3]>0
    for n,a in I.items(): 说(a.shape[:2]==(J['画布'][1],J['画布'][0]),n,'画布大小'); 说(set(np.unique(a[...,3]))<={0,255},n,'有半透明')
    口=np.zeros_like(A('屋身'))
    for x,y,w,h in J['口']: 口[max(y-3,0):y+h+3,x-3:x+w+3]=True
    for a,b,c,e in H[i]['rooms']:
        a,b,c,e=[int(round(v)) for v in(a-x0,b-y0,c-x0,e-y0)]
        if i=='yao':                                                       # 斜的：不按方框，照旧图的外轮廓比
            O=lambda n: np.array(Image.open(Path(__file__).resolve().parents[4]/f'cloud_steam/art/areas/sand_yaopo/houses/yao/{n}.png').convert('RGBA'))[...,3]>0
            说((A('室内')==O('室内')).all(),'窑里和旧图轮廓不一样'); 说((A('屋身')==O('屋身')).all(),'窑背和旧图轮廓不一样'); 说((A('前墙')|口)[O('前墙')].all(),'前墙漏了'); 说(A('挡光')[A('室内')].all(),'挡光漏了'); continue
        说(A('室内')[b:e,a:c].all(),'屋里没铺满'); f=A('前墙')[b:e,a:c]|口[b:e,a:c]; 说(f.all(),'前墙漏了',(~f).sum(),'格'); 说(A('挡光')[b:e,a:c].all(),'挡光漏了')
    W=A('窗'); [说(a<q-x0<c,'门不在房间里',q) for q in H[i]['enters']]; 说(not(W&~A('前墙')).any(),'窗画到前墙外头了')
    全=A('屋身')|A('前墙')
    for p,q in 线.get(i,[]):
        for x in range(p[0],q[0]+1):
            y=p[1]+(q[1]-p[1])*(x-p[0])/max(q[0]-p[0],1); 说(全[round(y)-y0:round(y)-y0+4,x-x0].any(),'踩空',(x,round(y)))
    G=I['屋身'].copy(); G[A('前墙')]=I['前墙'][A('前墙')]
    for nm,a in(('外面',G),('屋里',I['室内'])):                                                             # 8×8 里只有一个颜色
        q=a.astype(int); c=q[...,0]*65536+q[...,1]*256+q[...,2]; n=0
        for y in range(0,c.shape[0]-10):
            r=c[y:y+10]; ok=(a[y:y+10,:,3]>0).all(0)&(r==r[0]).all(0); run=0; prev=None
            for x in range(c.shape[1]):
                run=run+1 if ok[x] and r[0,x]==prev else int(ok[x]); prev=r[0,x]
                if run==10: n+=1
        print('  ',nm,'10×10 一个颜色的地方',n)
print('全过' if not 坏 else f'{坏} 处不对')
