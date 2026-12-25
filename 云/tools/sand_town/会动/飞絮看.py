"""照 飞絮.gd 的算式在一屏上放一遍，出动图。python3 -B 飞絮看.py 底图.png 沟坐标x y"""
import sys,math; from 底 import *
h=lambda n:(math.sin(n*12.9898)*43758.5453)%1
def 画(im,t,ex,ey):
    p=im.load(); k=0
    for i in range(48):
        far=.80+.12*h(i+3); gust=9*math.sin(t*.31+i*.13)+5*math.sin(t*.83+i); x=(h(i+20)*560+t*(3+5*h(i))+gust-ex*far)%560-40; y=(h(i+31)*340+t*(1.2+2.2*h(i+7))+4*math.sin(t*.9+i*2)-ey*far)%340-35
        x,y=math.floor(x),math.floor(y)
        if not(0<=x<479 and 0<=y<270): continue
        turn=math.sin(t*(.9+1.2*h(i+11))+i); c=(246,240,202) if turn>-.35 else (222,219,158); p[x,y]=c; k+=1
        if turn>.55 and i%3==0: p[x+1,y]=c
    return k
if __name__=='__main__':
    a=Image.open(sys.argv[1]).convert('RGB'); a=a.resize((480,270),0) if a.size!=(480,270) else a; F=[]; 数=[]
    for n in range(60): im=a.copy(); 数.append(画(im,n*.1,int(sys.argv[2]),int(sys.argv[3]))); F.append(im.resize((960,540),0).quantize(200,dither=0))
    F[0].save(O/'飞絮_动图.gif',save_all=True,append_images=F[1:],duration=100,loop=0); print('一屏几颗',min(数),max(数))
