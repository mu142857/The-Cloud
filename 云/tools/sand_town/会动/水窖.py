"""集市水窖那片水会动。水的颜色和倒影照现在装着的那张取，倒影一行行轻轻错开；亮斑另画：两口井照下来的地方多，会长、会缩、会并到一起，别处偶尔一道。
16 格一圈，每格 150 毫秒（窖里没风，慢一点）。出 会动/水窖_水.png、水窖_水.json；只盖原来是水的那些像素，石头、罐子不碰。python3 -B 水窖.py"""
from 底 import *
at=(7400,1150); W,H=970,100; N=16; 井=(7490,7940)
def 切(e,份=5):
    """整条一万多像素宽，显卡装不下：竖着切成五段，同一个钟，左右拼上就是一片"""
    a=Image.open(O/e['pic']); W,H=e['size']; c=e['cells']; L=[]
    for i in range(份):
        x1,x2=W*i//份,W*(i+1)//份; o=Image.new('RGBA',((x2-x1)*c,H)); [o.paste(a.crop((W*n+x1,0,W*n+x2,H)),((x2-x1)*n,0)) for n in range(c)]; p=f'水窖_水_{i+1}.png'; o.save(O/p,optimize=True); L.append({**e,'pic':p,'at':[e['at'][0]+x1,e['at'][1]],'size':[x2-x1,H]})
    (O/e['pic']).unlink(); (O/'水窖_水.json').write_text(json.dumps(L,ensure_ascii=False,indent=1)+'\n')
def 主():
    a=取(*at,W,H); c=a[...,:3].astype(int); 绿=(c[...,1]>c[...,0]+1)&(c[...,1]>c[...,2]+6)&(c[...,0]<76)&(a[...,3]>0); 亮=(c[...,1]>c[...,2]+18)&(c[...,0]>=76)&(c[...,0]-c[...,1]<27)&(a[...,3]>0)
    Y,X=np.mgrid[0:H,0:W]; 绿&=Y>35; 顶=np.where(绿.any(0),绿.argmax(0),H); 底_=np.where(绿.any(0),H-1-绿[::-1].argmax(0),-1); 亮&=(Y>=顶)&(Y<=底_+1); 水=绿|亮
    净=c.copy()                                                       # 亮斑底下补上左右两边的倒影
    for y,x in zip(*np.nonzero(亮)):
        for d in range(1,60):
            z=[q for q in (x-d,x+d) if 0<=q<W and 绿[y,q] and not 亮[y,q]]
            if z: 净[y,x]=c[y,z[0]]; break
        else: 净[y,x]=(27,34,19)
    深=np.maximum(Y-顶[None],0); r=np.random.RandomState(7); 相=np.array(Image.fromarray(r.randn(H//3+3,1).astype(np.float32)).resize((1,(H//3+3)*3),Image.BICUBIC))[:H,0]*2.2
    A,B,C,D=[噪(s,H,W,2,g) for s,g in((11,19),(12,19),(13,31),(14,9))]; 远=np.min([np.abs(X+at[0]-w)/(17+深*1.05) for w in 井],0); 力=np.clip(1.25-远,-1.2,.62); F=[]
    for n in range(N):
        t=n/N; 错=np.round((np.sin(2*np.pi*t+Y*.55+相[:,None])+.5*np.sin(4*np.pi*t-Y*.31))*(.35+深/16)).astype(int); xs=np.clip(X+错,0,W-1); o=净[Y,xs]; o=np.where(水[Y,xs][...,None],o,净)
        f=A*转(t)[0]+B*转(t)[1]+.55*(C*转(2*t)[0]+D*转(2*t)[1])
        s=f*.74+力*1.45; 高=1.26+.25*np.sin(深*.9+2*np.pi*t); 零=np.where(力<-.4,(D*.8+C*.7)*转(t+.13*(X//120))[0]-1.05,-9)     # 零 = 别处偶尔一道，要很高才露
        芯=s>高+.30; 中=s>高+.08; 边=s>高-.10; 近底=深>22
        o[边|(零>.95)]=(125,114,76); o[中|(零>1.5)]=(178,156,113); o[芯&~近底]=(206,181,137); 沿=(深<1)&水; o[沿]=c[沿]
        q=np.zeros((H,W,4),np.uint8); q[水,:3]=o[水]; q[水,3]=255; F.append(q)
    e=存('水窖_水',F,at,layer='水窖_水',over=['main',1],look='new',sway=[k for i in range(0,N,2) for k in (i,i,i+1)]); 切(e); return a,F,e
if __name__=='__main__':
    a,F,e=主(); print(e); T='/private/tmp/claude-501/s/258972481156/scratchpad/door/'; G=[]
    for q in F: im=Image.fromarray(a); im.alpha_composite(Image.fromarray(q)); G.append(im.convert('RGB').crop((20,0,340,100)).resize((1280,400),0))
    p=G[0].quantize(200); g=[x.quantize(palette=p,dither=0) for x in G]; g[0].save(O/'水窖_动图.gif',save_all=True,append_images=g[1:],duration=150,loop=0)
    V=Image.new('RGB',(1280,1620)); [V.paste(G[k],(0,i*404)) for i,k in enumerate((0,1,4,9))]; V.save(T+'see.png')
