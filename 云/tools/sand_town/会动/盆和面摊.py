"""暗渠的木盆（照原来 58×18 的大小重画，换图就行，起伏是 under.gd 的 _bob）；集市木廊面摊的炉口火和蒸笼热气。出 会动/暗渠_木盆.png、会动/面摊_火和气.png + 面摊.json。python3 -B 盆和面摊.py"""
from 底 import *; from 火 import 炉膛,拍,炭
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
    return a
def 面摊():
    im=Image.open(G/'art/newlook/areas/sand_ji_x2/props/摊_木廊里的面.png').convert('RGBA'); at=(6670+616,420+158); A=np.zeros((90,101,4),np.uint8); A[29:]=np.array(im); m=A.astype(int); Y,X=np.mgrid[0:90,0:101]; N=16
    洞=(X>=75)&(X<=81)&(Y>=29+52)&(Y<=29+60)&(m[...,:3].sum(-1)<120)|(m[...,0]>220)&(Y>=29+55)&(X>=75)&(X<=82); r=np.random.RandomState(3); F=[]
    背=A[...,3]>0; YY,XX=np.mgrid[0:180,0:202]/2.
    口=[(76,.0,.9,.9,0.),(82,.85,.6,.7,2.)]                                    # 两缕，从蒸笼盖两边漏出来
    for n in range(N):
        f=np.zeros_like(A); 炉膛(t:=A.copy(),(0,0),洞,n,N,4,炭); f[洞]=t[洞]; D=np.zeros(XX.shape)
        for x0,t0,d,浓,相 in 口:
            for 几 in range(3):
                for s in np.arange(0,d,.03):
                    老=n*.1-t0-s+N*.1*几
                    if not 0<=老<1.9: continue
                    高=4*(1-np.exp(-老/.2))+15*老; x=x0+(.4+2.4*老)*np.sin(2*np.pi*s/.7+相+老)+2.2*老; y=29+28-高; w=.9+.95*老; D+=浓*min(1,(s+.05)/.15,(d-s)/.2+.1)*np.clip(1.15-老*.62,0,1)*.7/(1+老)*np.exp(-((XX-x)**2+(YY-y)**2)/(2*w*w))
        D=D.reshape(90,2,101,2).mean((1,3))
        for 阈,色,力 in ((.20,(236,214,186),.30),(.42,(244,226,200),.52),(.75,(252,240,218),.78)):      # 汽是透的：后头是什么就往亮里提一档，三档
            z=(D>阈)&~洞; f[z]=(*色,int(255*力))
        F.append(f)
    return A,存('面摊_火和气',F,(at[0],at[1]-29),layer='火',look='new',over=['main',7],sway=list(range(N)),when=['noon','evening'])
if __name__=='__main__':
    b=盆(); Image.fromarray(b).save(O/'暗渠_木盆.png'); A,e=面摊(); (O/'面摊.json').write_text(json.dumps(e,ensure_ascii=False)+'\n'); print(e)
    T='/private/tmp/claude-501/s/258972481156/scratchpad/door/'; x=Image.open(T+'x.png'); W=Image.new('RGB',(1600,1080),(0,0,0))
    B=Image.fromarray(b); B8=B.resize((58*9,18*9),0); W.paste((52,40,34),(0,0,560,180)); W.paste(B8,(10,10),B8)
    旧=Image.open(G/'art/areas/sand_qu_s1/木盆.png').convert('RGBA').resize((58*9,18*9),0); W.paste(旧,(600,10),旧)
    s=Image.open(O/'面摊_火和气.png'); w,h=e['size']; 底图=Image.fromarray(取(7270,530,130,120)); 天=Image.new('RGBA',底图.size,(232,214,190,255)); 天.alpha_composite(底图); 摊=Image.fromarray(A); 天.alpha_composite(摊,(7286-7270,578-29-530))
    for i,n in enumerate((0,4,8,12)): c=天.copy(); l=Image.new('RGBA',c.size); l.paste(s.crop((n*w,0,n*w+w,h)),(e['at'][0]-7270,e['at'][1]-530)); c.alpha_composite(l); W.paste(c.convert('RGB').crop((55,20,125,110)).resize((390,501),0),(i*400,200))
    W.save(T+'see.png')
