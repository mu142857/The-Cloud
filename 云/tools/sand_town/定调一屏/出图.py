"""三个方向出图。python3 出图.py 甲（或 乙、丙）画一张；python3 出图.py 对照 拼对照图。
分层图宽 = 480 + 960*速度；屏幕 x = 层里的 x - 速度*(480+dx)，dx 是镜头往右挪了多少，-480..480。带「叠亮」的层用加法叠。"""
import sys,importlib,json; from 底子 import *
from PIL import ImageDraw,ImageFont
OUT=ROOT/'art/sand_town/定调一屏'
NAMES=dict(甲='天 大云 远山和盐湖 远平原 近平原 坡 主层 前景',乙='天 远山 沙尘和牛车 远坡 光晕_叠亮 近坡 主层 前景',丙='天 云 远山和盐湖 平原 坡 主层 光柱_叠亮 前景')
def one(n):
    L=importlib.import_module(n).build(); D=OUT/'分层'/n; D.mkdir(parents=True,exist_ok=True); info=[]
    for i,(l,k) in enumerate(zip(L,NAMES[n].split())):
        assert set(np.unique(l.a[...,3]))<={0,255},k
        f=f'{i}_{k}.png'; Image.fromarray(l.a).save(D/f); info.append(dict(文件=f,速度=l.v,叠亮=bool(getattr(l,'add',False))))
    (D/'层.json').write_text(json.dumps(info,ensure_ascii=False,indent=1))
    P=[flat(L,d) for d in(-480,0,480)]; a=P[1]; save(a,OUT/f'{n}.png'); save(a,OUT/f'{n}_4倍.png',4); save(np.concatenate(P,1),OUT/f'{n}_左中右三屏.png')
    # 从存下来的分层图重新叠一遍，必须和成品一模一样
    for d,p in zip((-480,0,480),P):
        o=np.zeros((H,480,3),int)
        for q in info:
            im=np.array(Image.open(D/q['文件'])).astype(int); x=int(round(q['速度']*(480+d))); c=im[:,x:x+480]; m=c[...,3]>0
            o=np.where(m[...,None],np.minimum(o+c[...,:3],255) if q['叠亮'] else c[...,:3],o)
        print(n,d,'分层叠回去和成品差',int(np.abs(o-p.astype(int)).max()))
    if n=='甲':      # 云换成长云带的三屏（旧的 1_大云.png 留着没动）
        c=importlib.import_module(n).lid_long(); Image.fromarray(c.a).save(D/'1_大云_长.png'); L[1]=c; Q=[flat(L,d) for d in(-480,0,480)]; print('换长云带后，中间一屏和成品差',int(np.abs(Q[1].astype(int)-a).max())); save(np.concatenate(Q,1),OUT/f'{n}_左中右三屏.png')
    print(n,'亮度 1/5/25/50/75/95/99%:',np.percentile(lum(a),[1,5,25,50,75,95,99]).round().astype(int).tolist())
def sheet():
    now=[np.array(Image.open(ROOT/'docs/一百遍'/f).convert('RGB').resize((480,270),0)) for f in('031_飞船.png','032_装车台.png')]
    T=[('现状：飞船',now[0]),('现状：装车台',now[1])]+[(t,np.array(Image.open(OUT/f'{t[0]}.png').convert('RGB'))) for t in('甲：晌午，云影压下来','乙：太阳低，逆光','丙：草棚底下，一道光')]
    W=Image.new('RGB',(480*3*2+40,(270*2+44)*2+10),(28,24,30)); d=ImageDraw.Draw(W); ft=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',26)
    for i,(t,a) in enumerate(T):
        r=0 if i>1 else 1; c=i-2 if i>1 else i; x,y=10+c*970,r*(584+10); d.text((x,y+7),t,font=ft,fill=(236,226,210)); W.paste(Image.fromarray(a).resize((960,540),0),(x,y+44))
    # 右下：缩到 160×90 再放大 3 倍，看一眼认不认得出
    x,y=10+2*970,594; d.text((x,y+7),'都缩到 160×90：第一格是现状',font=ft,fill=(236,226,210))
    for i,j in enumerate((0,2,3,4)): W.paste(Image.fromarray(T[j][1]).resize((160,90),Image.BOX).resize((480,270),0),(x+(i%2)*480,y+44+(i//2)*270))
    W.save(OUT/'对照.png')
if __name__=='__main__': sheet() if sys.argv[1]=='对照' else one(sys.argv[1])
