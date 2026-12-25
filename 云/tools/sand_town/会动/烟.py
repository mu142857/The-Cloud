"""大烟囱、面铺烟囱、集市三顶帐篷的烟。样子照远处那股窑烟（背景/逆光/窑烟.png）：整片的带子，两三档平色，边上撕开、越远越碎。
一圈 48 格 × 0.1 秒，往东飘，头尾接得上。颜色不管时段，挂上去以后由 air.gd 乘（和别的 wide 一样）。python3 -B 烟.py → 会动/烟/*.png + 烟.json"""
from 底 import *
N=48; 圈=4.8; 出=O/'烟'
def 流(n,H,W,x0,y0,命,飘,升,粗,sd,细=.02,起伏=1.,包=0,碎=1.):
    """浓淡场：每一缕从口子冒出来，跟着风走；同一缕的抖法只看它是一圈里第几秒冒的，所以隔一圈一模一样"""
    Z=2; h,w=H*Z,W*Z; D=np.zeros((h,w),np.float32); r=np.random.RandomState(sd); K=5; 幅=r.randn(3,K)*.9; 相=r.rand(3,K)*6.283; 轮=lambda i,s: sum(幅[i,k]*np.sin(2*np.pi*(k+1)*s/圈+相[i,k])/(k+1)**.6 for k in range(K))
    块_=r.rand(3,24); 鼓=r.rand(4,max(包,1)); 点=[]
    for s in np.arange(0,圈,细):
        for 几 in range(int(命/圈)+2):
            老=n*圈/N-s+圈*几
            if not 0<=老<命: continue
            k=老/命; 口气=.72+.28*np.sin(2*np.pi*s/圈*3+相[0,0])+.16*np.sin(2*np.pi*s/圈*7+相[1,0])
            x=x0+飘*k**1.3+k*起伏*粗[1]*.55*轮(0,s); y=y0-升*(1-(1-k)**1.9)+k*起伏*粗[1]*.60*轮(1,s); R=(粗[0]+(粗[1]-粗[0])*k**.75)*(1+.35*k*轮(2,s)*.6)
            if 包:                                                           # 一团一团拱出去：每团有自己的中心，前后两团咬着
                i=int(s/圈*包)%包; u=(s/圈*包)%1-.5; R*=(.62+.75*np.sqrt(max(1-(2*u)**2,0)))*(.75+.55*鼓[0,i]); y+=(鼓[1,i]-.55)*k**.6*粗[1]*1.5; x+=(鼓[2,i]-.5)*k*粗[1]*1.1
            点.append((x,y,max(R,.6),max(口气,.2)*(1-k)**.55/max(R,.6),k,s))
    for x,y,R,q,k,s in 点:
        for j in range(1 if k<.12 else 3):                                     # 出口以后一股分三缕，各拧各的
            a=2*np.pi*(s/圈*4+j/3)+3.2*k; xx=(x+(R*.75*np.cos(a) if j or k>=.12 else 0))*Z; yy=(y+(R*.62*np.sin(a) if j or k>=.12 else 0))*Z; rr=R*Z*(.62 if k>=.12 else .8)
            q_=q*max(0,1-碎*np.clip((k-.38)/.45,0,1)*块_[j,int(s/圈*24)%24]*1.7)   # 走远了一块块断开
            if q_<=0: continue
            x1,x2,y1,y2=int(max(xx-3*rr,0)),int(min(xx+3*rr+1,w)),int(max(yy-3*rr,0)),int(min(yy+3*rr+1,h))
            if x1>=x2 or y1>=y2: continue
            X=np.arange(x1,x2)-xx; Y=np.arange(y1,y2)-yy; D[y1:y2,x1:x2]+=q_*np.exp(-(X*X)[None]/(2*(rr*1.25)**2)-(Y*Y)[:,None]/(2*(rr*.8)**2))*(1 if k<.12 else .5)
    return D.reshape(H,Z,W,Z).mean((1,3))*细/.02
def 股(名,口,命,飘,升,粗,sd,色,浓,门,包=0,碎=1.,撕=1.,**k):
    x0,y0=int(粗[1]*2)+6,int(升+粗[1]*2)+8; W,H=int(x0+飘+粗[1]*2.5)+6,y0+3; D=np.array([流(n,H,W,x0,y0,命,飘,升,粗,sd,包=包,碎=碎) for n in range(N)]); X=np.arange(W)[None]; k_=np.clip((X-x0)/飘,0,1); F=[]
    D/=np.percentile(D[D>.02],80); P=int(round(飘/命*圈*1.15)); r=np.random.RandomState(sd+5)       # 碎纹：横着拉长，跟着风走，一圈正好走一个自己的宽
    def 纹(gy,gx):
        m=max(P//gx,3); t=r.randn(H//gy+3,m); t=np.concatenate([t]*4,1); q=np.array(Image.fromarray(t.astype(np.float32)).resize((P*4,(H//gy+3)*gy),Image.BICUBIC))[:H]; return q[:,P:2*P]
    粗纹,细纹=纹(5,17),纹(2,8); 斜=(np.arange(H)[:,None]-y0+升*(1-(1-k_)**1.9)).astype(int)                       # 碎纹顺着烟的走向弯
    for n in range(N):
        列=(X-x0-int(round(n*P/N)))%P; 行=np.clip(斜+H//2,0,H-1); 乱=.65*粗纹[行,np.broadcast_to(列,(H,W))]+.45*细纹[行,np.broadcast_to(列,(H,W))]
        d=D[n]*(1+乱*(.10+.95*撕*k_)); 门_=门*(1+.6*k_); f=np.zeros((H,W,4),np.uint8); 体=d>门_
        上=np.roll(D[n],2,0)*.6+np.roll(D[n],1,1)*.4; 暗=体&(上-D[n]>.10*D[n]+.02-.05*乱)&(乱>-.55-.5*(1-k_)); 厚=体&(d>门_*(2.0+.6*乱))&~暗   # 太阳在后头：上边和薄的地方亮，兜底一截一截的暗
        淡=np.floor(np.clip((1-k_)*1.25+.16*乱,0,1)*5+.5)/5
        for z,c,a in ((体,色[1],浓*.80),(厚,色[0],浓),(暗,色[2],浓*.72)): f[z,:3]=c; f[z,3]=(a*(.40+.60*淡)*255)[z]
        f[y0+1:]=0; 小=体&~(np.roll(体,1,0)|np.roll(体,-1,0)|np.roll(体,1,1)|np.roll(体,-1,1)); f[小]=0
        F.append(f)
    e=存(名,F,(口[0]-x0,口[1]-y0),出,layer='烟',**k); print(名,e['at'],e['size'],e['cells']); return e
def 团烟(名,口,命,飘,升,粗,sd,色,浓,每圈=6,直=.30,啃=1.,**k_):
    """帐篷顶上那种小炊烟：一小团一小团冒，先直着上去，再被风带走；越远越大、越淡，边上啃碎。股() 太细的时候会成一根实条，像骨头"""
    r=np.random.RandomState(sd); x0,y0=int(粗[1]*2)+5,int(升+粗[1]*2)+6; W,H=int(x0+飘+粗[1]*2.6)+6,y0+3; Y,X=np.mgrid[0:H,0:W].astype(float); F=[]
    生=(np.arange(每圈)+r.uniform(-.34,.34,每圈))*圈/每圈; 大=r.uniform(.72,1.25,每圈); 偏=r.uniform(-1,1,(每圈,2)); 瓣=r.uniform(-1,1,(每圈,4,3)); 相=r.rand(每圈,3)*6.283; 长=r.uniform(.82,1.08,每圈)
    纹=np.array(Image.fromarray(r.randn(40,40).astype(np.float32)).resize((160,120),Image.BICUBIC)); 细=np.array(Image.fromarray(r.randn(70,60).astype(np.float32)).resize((160,120),Image.BICUBIC))
    for n in range(N):
        体=np.zeros((H,W)); 老=np.ones((H,W)); 上=np.zeros((H,W))
        for i in range(每圈):
            for 几 in range(int(命/圈)+2):
                t=n*圈/N-生[i]+圈*几; k=t/(命*长[i])
                if not 0<=k<1: continue
                弯=max(k-直,0)/(1-直); x=x0+飘*弯**1.25+偏[i,0]*k*粗[1]*.9+.6*np.sin(k*7+相[i,0]); y=y0-升*(1-(1-k)**1.6)+偏[i,1]*k*粗[1]*.8
                R=(粗[0]+(粗[1]-粗[0])*k**.7)*大[i]; f=np.full((H,W),-9.)
                for j,(u,v,w) in enumerate(瓣[i]):
                    a=相[i,1]+j*1.57+k*2.2; cx,cy=x+R*(.85*np.cos(a)+.3*u)*min(k*4,1),y+R*(.5*np.sin(a)+.25*v)*min(k*4,1); q=R*(.78+.22*w); f=np.maximum(f,1-np.hypot((X-cx)/1.25,Y-cy)/max(q,.7))
                xi=(X-x+60).astype(int)%160; yi=(Y-y+50).astype(int)%120; f=f+(.20*纹[yi,xi]+.09*细[yi,xi])*min(k*2.2,1)*啃-.06-max(k-.5,0)*1.1
                m=f>0; 新=m&((k<老)|(体<=0)); 老[新]=k; 上=np.where(m,np.maximum(上,f),上); 体=np.where(m,1.,体)
        体=体>0; g=np.zeros((H,W,4),np.uint8); 空上=体&~np.roll(体,1,0); 空上2=体&~np.roll(np.roll(体,1,0),1,1); 底下=体&(~np.roll(体,-1,0)|~np.roll(体,-2,0))&~空上
        级=np.where(老<.22,1.,np.where(老<.42,.82,np.where(老<.62,.6,np.where(老<.8,.42,.28))))
        亮=(空上|空上2|(上>.34))&(老<.72)
        for z,c in ((体,色[1]),(底下&(老<.5),色[2]),(亮,色[0])): g[z,:3]=c
        
        for _ in range(2):                                                     # 团里头单个的杂点：上下左右都不是它这个颜色，就跟着左边那格
            同=lambda d,轴: (g[...,:3]==np.roll(g[...,:3],d,轴)).all(-1); 孤=体&~(同(1,0)|同(-1,0)|同(1,1)|同(-1,1))&np.roll(体,1,1); g[孤,:3]=np.roll(g,1,1)[孤,:3]
        g[体,3]=(浓*级*255)[体]; g[y0+1:]=0; 小=体&~(np.roll(体,1,0)|np.roll(体,-1,0)|np.roll(体,1,1)|np.roll(体,-1,1)); g[小]=0; F.append(g)
    e=存(名,F,(口[0]-x0,口[1]-y0),出,layer='烟',**k_); print(名,e['at'],e['size'],e['cells']); return e
def 劈(e,份=3):
    """太长的横条劈成几张，各自一条，同一个钟"""
    a=Image.open(出/e['pic']); W,H=e['size']; c=e['cells']; L=[]; 名=e['pic'][:-4]
    for i in range(份):
        x1,x2=W*i//份,W*(i+1)//份; o=Image.new('RGBA',((x2-x1)*c,H)); [o.paste(a.crop((W*n+x1,0,W*n+x2,H)),((x2-x1)*n,0)) for n in range(c)]; p=f'{名}_{i+1}.png'; o.save(出/p,optimize=True); L.append({**e,'pic':p,'at':[e['at'][0]+x1,e['at'][1]],'size':[x2-x1,H]})
    (出/e['pic']).unlink(); return L
窑色=((250,232,206),(238,212,186),(206,170,152)); 灶色=((226,196,172),(198,160,138),(156,112,94)); 炊色=((236,202,174),(206,164,138),(168,122,102)); 糖铺色=((240,208,182),(196,152,128),(146,102,84))      # 糖铺背后是中间色的帐篷：亮面留着，底下压一道深的才看得见
def 主():
    J=劈(股('大烟囱',(2507,-46),12.,214,62,(2.4,9.5),3,窑色,.84,.20,包=9,碎=.95,over=['cliff',1]))
    # 根要对着后排图里帐篷的杆子尖（世界坐标，后排重画了要跟着挪）。三缕三个样。帐篷2 差不多直着上去，用 团烟() 会散成碎点，还是用 股()
    帐2=股('炊烟_帐篷2',(7369,230),9.0,26,74,(.7,4.2),23,炊色,.78,.30,碎=.7,over=['cliff',1])
    for 名,口,命,飘,升,粗,sd,色,浓,每圈,直 in (('帐篷1',(6477,294),6.8,58,36,(1.5,5.4),61,糖铺色,.86,12,.20),      # 往东拖
                                      ('帐篷3',(8300,219),5.4,36,27,(1.3,3.6),37,炊色,.80,12,.20)):             # 短的一小股，快灭了
        J.append(团烟('炊烟_'+名,口,命,飘,升,粗,sd,色,浓,每圈,直,over=['cliff',1]))
    J.insert(-1,帐2)
    J.append(股('面铺烟囱',(247,257),6.4,44,34,(1.3,5.2),51,灶色,.74,.24,包=7,碎=.9,over=['main',2]))          # 原来那股从半空里冒，还盖在草帘前头
    (出/'烟.json').write_text(json.dumps(J,ensure_ascii=False,indent=1))
if __name__=='__main__': 主()
