"""赶鸟人家的稻草人：头换成一只倒扣的破陶罐，不要人脸。原图备份在 成品/稻草人/原/，改好的写回 小东西/ 和 逆光/小东西/。
小东西/东头.py 里的画法没动，重跑它会把脸画回来，跑完再跑一次这个。"""
import sys,shutil; from pathlib import Path; import numpy as np; from PIL import Image
A=Path(__file__).resolve().parents[3]/'art/sand_town'; B=A/'沙漠房子/成品/稻草人/原'
SH=dict(平=[(120,62,48),(152,84,62),(182,108,78),(206,136,100),(228,168,130)],逆=[(74,34,30),(104,50,38),(134,68,48),(164,92,62),(196,126,88)])
for n,d in(('平',A/'小东西'),('逆',A/'逆光/小东西')):
    f=d/'没扎完的稻草人.png'; b=B/f'{n}.png'; b.parent.mkdir(parents=True,exist_ok=True); b.exists() or shutil.copy2(f,b); a=np.array(Image.open(b).convert('RGBA')); C=SH[n]; a[8:16,16:30]=0
    形=[(18,27),(17,28),(17,28),(17,28),(17,28),(18,27),(19,26),(18,27)]                    # 倒扣：肩在上，口在下，口上一圈厚边
    for i,(x0,x1) in enumerate(形):
        for x in range(x0,x1+1):
            u=(x-x0)/(x1-x0); k=3 if u<.30 else 2 if u<.66 else 1; k=min(k+1,4) if i==7 and u<.5 else k; k=0 if i==6 else k; a[8+i,x]=(*C[k],255)
    for x in range(18,28): a[10,x]=(*C[max(0,3-int((x-18)/3.4)-1)],255)                      # 罐肩上一道弦纹
    for x in(27,28): a[8,x]=0
    a[7:9,18:27][a[7:9,18:27][...,3]==0]=(*C[1],255); Image.fromarray(a).save(f); print(f)
