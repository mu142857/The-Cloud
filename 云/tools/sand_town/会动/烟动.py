"""烟的动图：真的整屏里飘。python3 -B 烟动.py 临时夹（里头要有 town_map 出的 y1/y1e/y3/y4/y2…）"""
import sys; from 动图 import *
T=sys.argv[1]+'/'
def 屏(f,x,y,n,晚=False,前=None):
    im=Image.open(T+f+'.png').convert('RGBA'); J=json.loads((O/'烟/烟.json').read_text()); o=Image.new('RGBA',im.size)
    for e in J: o=放(o,e,n,x,y,O/'烟')
    if 晚: a=np.array(o); a[...,:3]=np.round(a[...,:3]*np.array((1.,.80,.66))); o=Image.fromarray(a)
    if 前 is not None: a=np.array(o); a[前(np.array(im)[...,:3].astype(int))]=0; o=Image.fromarray(a)      # 只为了看：把画在烟前头的东西让出来
    im.alpha_composite(o); return im
def 帘(x,y):
    """最前那层的席檐跟着镜头视差走，位置不好算：拿图在一屏里对，对上的地方就是它"""
    e=next(q for q in json.loads((G/'data/maps/sand_jing.json').read_text())['wide'] if '席檐_动' in q['pic']); im=np.array(Image.open(T+'晚_mian_noon.png').convert('RGB')).astype(int); s_=np.array(Image.open(G/e['pic'].replace('res://planets/','')).convert('RGBA')).astype(int); w,h=e['size']; best=(-1,)
    for c in range(e['cells']):
        a=s_[:,c*w:c*w+w]; ys,xs=np.where(a[...,3]>200); r=np.random.RandomState(1); 挑=r.choice(len(ys),90); ys,xs=ys[挑],xs[挑]; col=a[ys,xs,:3]; 大=np.full((270+2*h,480+2*w,3),-999); 大[h:h+270,w:w+480]=im; DX=np.arange(0,480+w)
        for dy in range(0,270+h):
            q=大[ys[:,None]+dy,xs[:,None]+DX]; 在=q[...,0]>=0; t=((np.abs(q-col[:,None]).max(-1)<4)&在).sum(0)/np.maximum(在.sum(0),1)*(在.sum(0)>30); i=int(t.argmax())
            if t[i]>best[0]: best=(float(t[i]),c,int(DX[i])-w,dy-h)
        if best[0]>.9: break
    t,c,dx,dy=best; print('席檐',best); m=Image.new('L',(480,270)); m.paste(Image.fromarray(((s_[:,c*w:c*w+w,3]>0)*255).astype(np.uint8)),(dx,dy)); m=np.array(m)>0; return lambda p:m
深=lambda p:p[...,0]<152
表=[('大烟囱','y1',2300,-170,(170,30,250,150),None),('大烟囱_傍晚','y1e',2300,-170,(170,30,250,150),None),('炊烟1','y2',6240,130,(200,80,160,100),深),('炊烟2','y3',7180,90,(130,50,160,100),深),('炊烟3','y4',8120,80,(140,60,160,100),深),('面铺烟囱','晚_mian_noon',60,190,(140,10,170,110),0)]
if __name__=='__main__':
    挡帘=帘(60,190)
    for k,L in (('大烟囱',表[:2]),('炊烟和面铺',表[2:])):
        F=[]
        for n in range(48):
            w,h=max(q[4][2] for q in L),max(q[4][3] for q in L); W=Image.new('RGBA',(2*w+4,(h+4)*((len(L)+1)//2)-4),(12,8,8,255))
            for i,(名,f,x,y,(a,b,c,d),前) in enumerate(L): W.paste(屏(f,x,y,n,'傍晚' in 名,挡帘 if 前==0 else 前).crop((a,b,a+c,b+d)),(i%2*(w+4),i//2*(h+4)))
            F.append(W)
        存动(f'烟_{k}_动图.gif',F,3)
