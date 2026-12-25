"""客栈睡觉用的两张图，照新屋（沙漠房子/成品/zhan/室内.png）修。在 cloud_steam 下跑 python3 -B ../云/tools/sand_town/街影/客栈睡觉.py
原稿是 sand-houses 的 客栈铺盖，不动它；出到 云/art/sand_town/街影/客栈睡觉/，拷去 art/newlook/inn/，day.json「睡」的「窗里的天」跟着改位置和格子。
窗里的天：只留窗洞里看得见天的格子，窗框由屋里自己的光管；旁边那扇小格窗一起变黑、一起亮。
床头小灯：只留灯和火苗，墙上那圈光由 taowa.json 的晚灯照（和别的灯一个颜色）。"""
import json,numpy as np; from pathlib import Path; from PIL import Image
import os,sys; sys.dont_write_bytecode=True
O=Path('../云/art/sand_town/街影/客栈睡觉'); 源=O/'原稿'; 源.mkdir(exist_ok=True)
_回=os.getcwd(); _出=源.resolve(); os.chdir('../云/tools/sand_town/沙漠房子'); sys.path.insert(0,'.'); import 客栈铺盖 as 盖; 盖.前.出=_出; 盖.前.件={}; 盖.灯(); 盖.天(); os.chdir(_回)      # 照现在的 室内.png 从头出，窗换过也对得上
rd=lambda p:np.array(Image.open(p).convert('RGBA'))
屋=rd('../云/art/sand_town/沙漠房子/成品/zhan/室内.png').astype(int); 屋在=(8522,86); 旧在=(8596,171); 新在=(8574,171); 宽,高=54,34
天=rd(源/'窗里的天.png'); N=天.shape[1]//32; 亮=lambda x0,y0,w,h:(lambda q:(q[...,0]>150)&(q[...,2]>85)&(q[...,3]>0))(屋[y0-屋在[1]:y0-屋在[1]+h,x0-屋在[0]:x0-屋在[0]+w])
大=亮(*旧在,32,34); 大&=np.arange(32)[None]<24; 小=亮(新在[0],新在[1],22,34); out=np.zeros((高,宽*N,4),np.uint8)
for i in range(N):
    c=天[:,i*32:i*32+32]; p=out[:,i*宽:i*宽+宽]; k=大&(c[...,3]>0); p[:,22:54][k]=c[k]
    y,x=np.nonzero(大); 低=c[y,x][(y>y.min()+12)]; 色=np.median(低[:,:3],0)
    for v,u in zip(*np.nonzero(小)): p[v,u]=(*np.clip(色*(.9-.012*(v-np.nonzero(小)[0].min())),0,255).astype(int),255)      # 窗洞深，天比大窗暗一点
Image.fromarray(out).save(O/'窗里的天.png'); 灯=rd(源/'床头小灯.png'); n=灯.shape[1]//72; 身=灯[:,:72,3]>0
for i in range(1,n):
    c=灯[:,i*72:i*72+72]; 火=(c[...,0]>225)&(c[...,1]>140)&(c[...,3]>200); y,x=np.nonzero(身); 近=np.zeros_like(身); 近[max(y.min()-12,0):y.max()+1,x.min():x.max()+1]=True; c[~(身|火&近)]=0
Image.fromarray(灯).save(O/'床头小灯.png'); print('小窗',int(小.sum()),'大窗',int(大.sum()),'格',N,'灯',n,'灯身',int(身.sum()))
