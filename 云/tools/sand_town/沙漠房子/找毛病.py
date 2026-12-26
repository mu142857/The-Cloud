"""读 推门走一遍.py --存 出的 npz，找「墙没在动、东西却变了」和「屋子外头的东西变了」的地方。她自己和整屏一起变暗的不算。
python3 -B 找毛病.py 出夹/*.npz      每扇门打印最厉害的几块：什么时候、世界坐标、变了多少
python3 -B 找毛病.py --比 中午的夹 出夹/*.npz      只报中午同一拍、同一处没有的（早晚的灯、火、换了的人）。从右边来的镜头不一样，按 ±24 像素、±0.1 秒对"""
import sys,json; import numpy as np
from PIL import Image
G=12
def 看(p,多=6):
    z=np.load(p); a=z['a'].astype(np.float32).mean(3); 记=json.loads(str(z['记'])); r=记['记']; 出=[]
    for i in range(1,len(r)):
        u,v=r[i-1],r[i]; dx,dy=v['cam'][0]-u['cam'][0],v['cam'][1]-u['cam'][1]; A,B=a[i-1],a[i]; H,W=A.shape
        # 对齐镜头：B 里 (x,y) 是 A 里 (x+dx,y+dy)
        ax,bx=max(dx,0),max(-dx,0); ay,by=max(dy,0),max(-dy,0); w,h=W-abs(dx),H-abs(dy); A=A[ay:ay+h,ax:ax+w]; B=B[by:by+h,bx:bx+w]; X0,Y0=v['cam'][0]+bx,v['cam'][1]+by
        w-=w%G; h-=h%G; A,B=A[:h,:w]+4,B[:h,:w]+4; k=np.log(B/A); t=k.reshape(h//G,G,w//G,G).transpose(0,2,1,3).reshape(h//G,w//G,-1); xs=X0+np.arange(w//G)*G; ys=Y0+np.arange(h//G)*G; 中=np.median(t,2)
        框=[记['框'][0],记['框'][1],记['框'][2],记['框'][3]]; 内=(xs[None]+G>框[0])&(xs[None]<框[2])&(ys[:,None]+G>框[1])&(ys[:,None]<框[3]+4); 动=0<max(u['open'],v['open'])and min(u['open'],v['open'])<1 and abs(u['open']-v['open'])>.004
        她=(np.abs(xs[None]+G/2-v['x'])<44)&(ys[:,None]+G>v['y']-74)&(ys[:,None]<v['y']+8); 外=~内
        全=np.median(中[外]) if 外.any() else 0.; 全内=np.median(中[内]) if 内.any() else 0.
        差=np.where(外,np.abs(t-全).mean(2),np.abs(t-全内).mean(2)); 差[她]=0
        if 动: 差[内]=0
        for j in np.argsort(-差.ravel())[:多]:
            y,x=divmod(int(j),差.shape[1])
            if 差[y,x]>.16: 出.append((float(差[y,x]),i,u['名']+v['名'],round(v['t'],2),int(xs[x]),int(ys[y]),'屋里' if 内[y,x] else '屋外'))
    return 记,出
if __name__=='__main__' and '--比' in sys.argv:
    from pathlib import Path
    i=sys.argv.index('--比'); 夹=Path(sys.argv[i+1]); 总=[]
    for p in sys.argv[i+2:]:
        名=Path(p).stem; 底=名.replace('_左',''); 底=底.rsplit('_',1)[0]+'_noon'
        if not (夹/f'{底}.npz').exists(): print('没有中午那份',名); continue
        记,出=看(p,40); _,中=看(夹/f'{底}.npz',80)
        for d,i_,n,t,x,y,里 in 出:
            旧=max([c[0] for c in 中 if abs(c[3]-t)<=.11 and abs(c[4]-x)<=24 and abs(c[5]-y)<=24],default=0.)
            if d-旧>.16: 总.append((round(d-旧,2),round(d,2),名,记['名'],n,t,x,y,里))
    总.sort(reverse=True); 见={}
    for q in 总:
        k=(q[2],q[6]//60,q[7]//60)
        if k in 见: 见[k][1].append(q[5]); continue
        见[k]=[q,[q[5]]]
    for q,ts in 见.values(): print(*q[:5],'在',q[6:8],q[8],'第几秒',sorted(set(ts))[:8])
elif __name__=='__main__':
    for p in sys.argv[1:]:
        记,出=看(p); print('##',记['名'],记['k'],'框',[round(v) for v in 记['框']]); 组={}
        for d,i,名,t,x,y,里 in 出: 组.setdefault((t,名,里),[]).append((round(d,2),x,y))
        for (t,名,里),l in 组.items(): print('  ',t,名,里,l[:5])
