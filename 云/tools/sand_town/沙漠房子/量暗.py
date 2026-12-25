"""下街那屏低于 45 的像素落在哪一块：`python 量暗.py 图.png`"""
import sys, numpy as np; from PIL import Image
for f in sys.argv[1:]:
    a=np.asarray(Image.open(f).convert('RGB')).astype(float); l=a@[.299,.587,.114]; d=l<45; print(f[-8:],'全屏',round(d.mean()*100,1),*[f'{t}{d[y0:y1,x0:x1].sum()/1296:.1f}' for t,(y0,y1,x0,x1) in dict(左上=(0,110,0,68),崖上房子=(0,112,68,314),树冠=(0,86,314,480),右崖=(86,203,314,480),面铺=(112,203,85,314),左下=(110,203,0,85),大缸=(203,270,190,350)).items()],f'街下别处{(d[203:].sum()-d[203:,190:350].sum())/1296:.1f}')
