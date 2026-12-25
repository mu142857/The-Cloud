"""土坑西边那条竖缝（镇 x 3100，y 655 往下）：把土坑的土层参差着往西伸进来，盖住两块图对不上的地方。在 云/art/sand_town 下跑。
只写 sand_yaopo 最下面二十几行和 sand_tu_dong 的 main，原样在 地面_新/打磨前/接缝/。"""
import numpy as np; from PIL import Image
G='地面_新/打磨前/接缝/'; R='逆光/陶瓦镇/'
Y=np.array(Image.open(G+'sand_yaopo/main.png').convert('RGBA')); D=np.array(Image.open(G+'sand_tu_dong/main.png').convert('RGBA')); K=np.array(Image.open(R+'sand_tukeng/main.png').convert('RGBA'))
T,B=656,780; W=230                                                     # 从哪行到哪行，最多往西伸多远
L=np.vstack([Y[T-680:, -W:],D[:, -W:]]); src=K[T-220:B-220,:14]        # 左边现在的样子；土坑最靠西那十四列
H=B-T; r=np.random.default_rng(7)
def 波(n,步,幅):                                                       # 一段一段的起伏，不是一格一格抖
    p=r.uniform(-1,1,n//步+3)*幅; return np.interp(np.arange(n),np.arange(len(p))*步,p)
高=np.round(波(W,26,3.2)+波(W,9,1.0)).astype(int); 高=(高*np.clip(np.arange(W)/24,0,1)).astype(int)   # 离缝越远，土层越有起伏；贴着缝的对得上
边=np.zeros(H); y=0
while y<H:                                                              # 一层土伸一条舌头，长短差得开，头是尖的
    h=int(r.integers(7,19)); 长=r.choice([46,78,112,150,205]); k=np.arange(h); 边[y:y+h]=(长*(1-(np.abs(k-h*r.uniform(.35,.65))/(h*.62))**2*.7))[:max(0,min(h,H-y))]; y+=h
for d in range(W):                                                      # d = 离缝几格，往西数
    s=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,12,11,10,9,8,7,6,5,4,3,2,1][(d//3)%26]
    for i in range(H):
        if d<边[i]-3*np.sin(i*1.7) and L[i,W-1-d,3]==255:
            j=min(max(i+高[d],0),H-1)
            if src[j,s,3]==255: L[i,W-1-d]=src[j,s]
Y[T-680:,-W:]=L[:680-T]; D[:,-W:]=L[680-T:]
Image.fromarray(Y).save(R+'sand_yaopo/main.png'); Image.fromarray(D).save(R+'sand_tu_dong/main.png')
