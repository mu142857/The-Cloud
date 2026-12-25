"""早上贴地的薄雾：两张能左右接起来的横条，一张厚一张碎，游戏里慢慢错着走。python3 -B 雾.py，在 cloud_steam 下跑。
出 云/art/sand_town/街影/雾/雾.png（480×160，上下各 80 行一张，最下一行贴着街面）。scripts/mist.gd 画，拼图看 tools/town_map.py --时段 morning"""
import numpy as np; from PIL import Image
W,H=480,80; r=np.random.default_rng(11)
def 噪(sx,sy,种):                                          # 左右接得上的平滑噪声
    q=np.random.default_rng(种); nx,ny=W//sx,H//sy+3; g=q.random((ny,nx)); x=np.arange(W)/sx; y=np.arange(H)/sy
    s=lambda t:t*t*(3-2*t); i=x.astype(int); j=y.astype(int); u=s(x-i)[None]; v=s(y-j)[:,None]; a=lambda dj,di:g[(j+dj)][:,(i+di)%nx]
    return (a(0,0)*(1-u)+a(0,1)*u)*(1-v)+(a(1,0)*(1-u)+a(1,1)*u)*v
高=(H-1-np.arange(H))[:,None]/H                            # 0 = 贴地，1 = 顶
厚=np.clip(1.16-高*1.5+(噪(96,20,1)-.5)*.7+(噪(32,8,2)-.5)*.62+(噪(16,4,3)-.5)*.30,0,1)
碎=np.clip((噪(80,14,4)*.65+噪(32,6,5)*.35-.48)*3.0,0,1)*np.clip(1.05-高*1.6,0,1)*np.clip(高*9,.35,1)
out=np.zeros((H*2,W,4),np.uint8); 色=np.array([[212,132,98],[232,162,124],[248,194,152]])     # 暖的：压在红崖上不发灰发紫
for k,(f,档) in enumerate(((厚,(0,26,48,68,88,108,128)),(碎,(0,24,44,64,82,98,112)))):      # 七档，一档差得少，看着是散的不是一块
    n=np.digitize(f,(.10,.25,.40,.55,.70,.88)); out[k*H:k*H+H,:,3]=np.array(档)[n]; out[k*H:k*H+H,:,:3]=色[np.clip(n//2-1,0,2)]
Image.fromarray(out).save('../云/art/sand_town/街影/雾/雾.png')
