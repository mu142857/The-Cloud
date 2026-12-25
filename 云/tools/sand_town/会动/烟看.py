"""照 air_life.gd 的 _smoke 把烟放进一屏里看。python3 -B 烟看.py 底图.png 镜头x 镜头y 出图.gif|png '[烟的几条]' [evening]"""
import sys,math; from 底 import *
P=np.array(Image.open(G/'art/air/puff.png').convert('RGBA')).astype(float); 天=json.loads((G/'data/air_new.json').read_text())['时段']; MID=(206.,236.); h=lambda n:(math.sin(n*12.9898)*43758.5453)%1
def 画(im,s,t,cx,cy,段='noon'):
    A=np.array(im.convert('RGB')).astype(float); q=天[段]; at=s['在']; 行=0 if s['色']=='烟' else 1; 亮,暗,远=[np.array(q[k]) for k in('亮','暗','远')]; tone=远 if s.get('远') else 亮+(暗-亮)*q['底']*.8; num=s['颗']
    for a,i in sorted((((t/s['命']+i/num)%1,i) for i in range(num)),reverse=True):
        n=math.floor(t/s['命']+i/num)*7+i; x=at[0]+s['飘']*a**1.35+(h(n)-.5)*14*a; y=at[1]-s['升']*(1-(1-a)**1.8)+(h(n+3)-.5)*10*a; big=s['大'][0]+(s['大'][1]-s['大'][0])*a**.8
        k=min(7,max(0,round((big-3)/2+max(0,a-.72)*14))) if 行==0 else min(7,int(a*8)); fog=.15+.5*a; c=tone*(1-fog)+np.array(q['气色'])/MID[行]*fog; al=(.80 if 行==0 else .62)*(1-math.floor(a*5)/5*.7)*s.get('浓',1)
        X,Y=math.floor(x)-20-cx,math.floor(y)-20-cy; p=P[行*40:行*40+40,k*40:k*40+40]; x0,y0,x1,y1=max(X,0),max(Y,0),min(X+40,A.shape[1]),min(Y+40,A.shape[0])
        if x0>=x1 or y0>=y1: continue
        p=p[y0-Y:y1-Y,x0-X:x1-X]; w=p[...,3:]/255*al; A[y0:y1,x0:x1]=A[y0:y1,x0:x1]*(1-w)+np.clip(p[...,:3]*c,0,255)*w
    return Image.fromarray(np.clip(A,0,255).astype(np.uint8))
