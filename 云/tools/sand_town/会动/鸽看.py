"""空洞里的鸽子出动图：人从右边走进来，近的先飞，朝洞口越飞越小；后来原路飞回一只。python3 -B 鸽看.py 底图.png(镜头 1330,2620 的一屏) """
import sys; from 底 import *
cam=(1330,2620); J=json.loads((O/'鸽子.json').read_text()); S=Image.open(O/'鸽子.png').convert('RGBA')
def 净底(f):
    H=O.parent/'凉沟/沟底'; at=next(q for q in json.loads((H/'层.json').read_text())['从后往前'] if '8b' in q['图'])['左上']; a=np.array(Image.open(H/'8b_小东西.png').convert('RGBA')); b=np.array(Image.open(O/'沟底_8b_没有鸽子.png').convert('RGBA')); 下=Image.new('RGBA',Image.open(H/'5_崖身.png').size)
    for n in('5_崖身','6_后排','7b_叶','8_脚下'): 下.alpha_composite(Image.open(H/f'{n}.png').convert('RGBA'))
    d=np.array(下); now=np.array(Image.open(f).convert('RGBA'))
    for y,x in zip(*np.nonzero((a[...,3]>0)&(b[...,3]==0))):
        X,Y=x+at[0]-cam[0],y+at[1]-cam[1]
        if 0<=X<480 and 0<=Y<270 and (now[Y,X,:3]==a[y,x,:3]).all() and d[y,x,3]: now[Y,X]=d[y,x]
    return Image.fromarray(now)
def 路(q,p0,e,抬):
    """先往上蹿，再弯进洞口。q 0～1；快到的时候看着越来越慢，因为越飞越远"""
    k=1-(1-q)**1.7; c=(p0[0]+(e[0]-p0[0])*.22,min(p0[1],e[1])-抬); return tuple((1-k)**2*a+2*k*(1-k)*b+k*k*d for a,b,d in zip(p0,c,e))
def 一只(i,q,t,t0,回):
    o=J['pics'][q['pic']]; u=o['out']; r=np.random.RandomState(i); e=(u['to'][0]+r.rand()*u['to'][2],u['to'][1]+r.rand()*u['to'][3]); w=None
    if t0 is not None and t>=t0: w=(t-t0)/u['secs']
    if 回 is not None and t>=回: w=1-(t-回)/u['secs']; w=None if w<=0 else w
    if w is None: return int((t+i*.37)/.8)%2,(q['x'],q['y']),q.get('flip',False)
    if w>=1: return None
    f=next(v for v in reversed(u['at']) if w>=v[0]); x,y=路(w,(q['x'],q['y']-8),e,u['lift']); return f[1]+int(t/.1+i)%f[2],(x,y),(回 is not None and t>=回)
if __name__=='__main__':
    净=净底(sys.argv[1]); 起={8:1.0,9:.9,13:.7,6:1.25,7:1.15,3:1.7,5:1.6,4:1.9,10:1.8,11:2.3,12:2.2}; 回={9:5.2,6:5.9,8:5.6}; F=[]
    for n in range(90):
        im=净.copy()
        for i,q in enumerate(J['things']):
            v=一只(i,q,n*.1,起.get(i),回.get(i))
            if v is None: continue
            k,(x,y),fl=v; c=J['pics'][q['pic']]['cells'][k]; s=S.crop((c[0],c[1],c[0]+c[2],c[1]+c[3])); ax=c[4]
            if fl: s=s.transpose(Image.FLIP_LEFT_RIGHT); ax=c[2]-ax
            l=Image.new('RGBA',im.size); l.paste(s,(round(x)-ax-cam[0],round(y)-(c[5] if k<4 else 12)-cam[1])); im.alpha_composite(l)
        F.append(im.convert('RGB').crop((0,40,480,220)))
    G4=[f.resize((960,360),0).quantize(256,dither=0,kmeans=1) for f in F]; G4[0].save(O/'鸽子_动图.gif',save_all=True,append_images=G4[1:],duration=100,loop=0)
    if len(sys.argv)>2:
        W=Image.new('RGB',(1930,1460)); [W.paste(F[n].resize((960,360),0),(j%2*966,j//2*364)) for j,n in enumerate((11,17,22,27,32,36,60,70))]; W.save(sys.argv[2])
