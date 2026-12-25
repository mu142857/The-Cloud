"""python3 -B 单看.py x y 时段 出图：一屏的影子分档图 + 有影子的街面，放大 4 倍，只为自己看"""
from 影 import *
x,y,段,f=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]; 前,后,s,p=画((x,y),段); r=np.nonzero(p.any(1))[0]; t=max(r.min()-14,0); b=min(t+62,270)
im=np.zeros((270,480,3),np.uint8); im[p]=(255,235,180); im[s==1]=(190,110,70); im[s==2]=(90,30,20); W=Image.new('RGB',(1920,540+3*4*(b-t)+30))
W.paste(前.convert('RGB').resize((960,540),0),(0,0)); W.paste(后.convert('RGB').resize((960,540),0),(960,0))
for i,q in enumerate((前.convert('RGB'),后.convert('RGB'),Image.fromarray(im))): W.paste(q.crop((0,t,480,b)).resize((1920,4*(b-t)),0),(0,550+i*(4*(b-t)+8)))
W.save(f); print('亮着的占',round(float((s[p]==0).mean()),2))
