"""暗渠的木盆（照原来 58×18 的大小重画，换图就行，起伏是 under.gd 的 _bob）；集市木廊面摊的炉口火和蒸笼热气。出 会动/暗渠_木盆.png、会动/面摊_火和气.png + 面摊.json。python3 -B 盆和面摊.py"""
import sys; from 底 import *; from 火 import 柴火,拍,压晚,碎
木=[(30,16,12),(46,25,18),(66,37,25),(90,53,34),(118,73,45),(152,99,60),(196,142,88),(240,206,146)]
def 盆():
    H,W=18,58; a=np.zeros((H,W,4),np.uint8); r=np.random.RandomState(12); 缝=[3,8,14,19,25,31,36,42,47,53]; 板=r.randint(-1,2,12)
    def p(x,y,c): 
        if 0<=x<W and 0<=y<H: a[y,x]=(*木[int(np.clip(c,0,7))],255)
    for x in range(W):
        u=(x-28.5)/28.5; 弧=np.sqrt(max(0,1-u*u)); 后=int(round(4-3.4*弧)); 前=int(round(4+1.6*弧)); 右=x/57
        for y in range(后,前+1): p(x,y,0 if y>后+1 else 1)                                           # 盆里头：黑的
        p(x,后,2+(right:=int(右>.35))+int(右>.6)); 
        if .30<右<.86: p(x,后+1,2+int(右>.55))                                                   # 对面那一圈盆沿的里侧，照到一点
        底=17-int(round(abs(u)**6*5)); 
        for y in range(前,底+1):
            t=(y-前)/12; 边=2.2*(abs(u)**3.2)
            if abs(u)*28.5>28.6-t*3.4: continue
            k=np.searchsorted(缝,x); c=2.5+板[k%12]*.55+1.6*(右>.62)-.9*(右<.22)-1.7*t+.5*((x*7+y*3)%11==0)
            if x in 缝: c-=1.1
            if y-前 in(4,9): c=3.4+1.1*(右>.62)-1.0*(右<.2)-.8*(y-前>5)                               # 两道箍
            if y-前 in(5,10): c-=1.0
            p(x,y,round(c))
        p(x,前,3+int(右>.15)+int(右>.42)+int(.55<右<.93)); 
        if .62<右<.84 and x not in(41,42,49): p(x,前,7)                                              # 天光从井口下来，只在右半边盆沿上亮一小段
        p(x,前+1,2+int(右>.5))
    for x in (14,15,16): p(x,3+(x==15),5)                                                       # 搭在沿上的一小截绳头
    for y in range(4,10): p(15,y,4 if y%2 else 5)
    o=np.zeros((H+16,W,4),np.uint8); o[8:8+H]=a; 宽=np.nonzero(a[-2,:,3])[0]; l,r_=宽.min(),宽.max()                      # 上下各多 8 行，中心还在原处
    for j in range(8):                                                     # 倒影：一行行错开、越往下越碎，带水的绿
        偏=(0,1,-1,2,-2,1,3,-1)[j]
        for x in range(l-1,r_+2):
            q=a[max(H-2-j,6),min(max(x-偏,l),r_)]; 
            if not q[3] or (j>1 and np.sin(x*.55+j*2.3)+.6*np.sin(x*.23+j*4.1)<-1.1+j*.27): continue
            o[8+H+j,x]=(*np.round(q[:3]*(.42,.44,.46)+np.array((12,17,10))).astype(int),255)
    for x in list(range(l-3,l+9))+list(range(l+13,l+19))+list(range(r_-20,r_-9))+list(range(r_-5,r_+4)): o[8+H-1+(x%13==0),x]=(*((96,104,74) if x<34 else (150,140,96)),255)       # 水线
    return o
def 面摊():
    im=Image.open(G/'art/newlook/areas/sand_ji_x2/props/摊_木廊里的面.png').convert('RGBA'); at=(6670+616,420+158); HH=98; A=取(at[0],at[1]-29,101,HH).copy(); A[:90]=0; q=np.array(im); z=np.zeros((HH,101),bool); z[29:90]=q[...,3]>0; A[29:90][q[...,3]>0]=q[q[...,3]>0]; m=A.astype(int); Y,X=np.mgrid[0:HH,0:101]; N=16
    洞=((X>=75)&(X<=81)&(Y>=29+52)&(Y<=29+60)&(m[...,:3].sum(-1)<120)|(m[...,0]>220)&(Y>=29+55)&(X>=75)&(X<=82)); F=[]; v=拍(N,14); 晚版=[]
    实=(A[...,3]>0)&~洞; 晚A=压晚(A); 乱=碎(HH,101,9,7,2)
    for n in range(N):
        D=汽(n,N,HH,101,((75.5,57.5,0.,1.,-2.6),(82.,57.5,2.4,.62,1.6)));                 # 蒸笼盖两边各漏一缕，左边那缕大，往面条和笼子中间的空当飘
        上头=np.clip((57-Y)/14,0,1); 檐=np.zeros_like(D,bool); 檐[:29+17]=A[:29+17,:,3]>0
        for 晚 in (0,1):
            f=np.zeros_like(A); t=A.copy(); 柴火(t,洞,n,N,4,v[n],1,晚); f[洞]=t[洞]
            底_=晚A if 晚 else A; R=(34 if 晚 else 11)*(1+.10*v[n]); 桥=Y>=90; 距=np.hypot(X-78.5,np.where(桥,(Y-90)*3.2,(Y-86)*1.05)); 亮=np.floor(np.clip(1.08-距/np.where(桥,R*1.15,R)+.10*乱,0,1)*5+.5)/5*(.92 if 晚 else .45)*(1+.28*v[n])
            亮=np.where((X>84)&(Y<76),亮*.55,亮); g=np.clip(底_[...,:3]*(1+.42*亮[...,None])+np.array((92,38,6))*亮[...,None],0,255).astype(np.uint8); z=实&(亮>.05); f[z,:3]=g[z]; f[z,3]=255
            for 阈,色_,力 in ((.13,(214,204,180),105),(.24,(234,224,200),200),(.40+.18*上头,(246,238,218),240),(.66+.7*上头,(255,252,242),255)):
                if 晚: 色_=tuple(int(c*q) for c,q in zip(色_,(1.,.88,.78)))
                z=(D>阈)&~檐; f[z]=(*色_,力)
            f[np.broadcast_to(np.arange(HH)[:,None]<29+16,D.shape)]=0; (晚版 if 晚 else F).append(f)
    k=dict(layer='火',look='new',over=['main',7],sway=list(range(N))); p=(at[0],at[1]-29)
    return A,存('面摊_火和气',F,p,when=['noon'],**k),存('面摊_火和气_晚',晚版,p,when=['evening'],dusk=[1,1,1],**k)
if __name__=='__main__':
    Image.fromarray(盆()).save(O/'暗渠_木盆.png'); A,*e=面摊(); (O/'面摊.json').write_text(json.dumps(e,ensure_ascii=False,indent=1)+'\n'); print(e)
    if len(sys.argv)>1:
        底图=Image.fromarray(取(7270,530,130,120)); 天=Image.new('RGBA',底图.size,(232,214,190,255)); 天.alpha_composite(底图); 天.alpha_composite(Image.fromarray(A),(16,19)); W=Image.new('RGB',(1600,1010))
        for i in range(8):
            c=天.copy(); q=e[i//4 and 1]; s=Image.open(O/q['pic']); w,h=q['size']; n=(i%4)*4; l=Image.new('RGBA',c.size); l.paste(s.crop((n*w,0,n*w+w,h)),(q['at'][0]-7270,q['at'][1]-530)); c.alpha_composite(l); W.paste(c.convert('RGB').crop((60,30,125,112)).resize((390,492),0),(i%4*400,i//4*505))
        W.save(sys.argv[1])
