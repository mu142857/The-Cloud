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
def 劈(e,份=3):
    """太长的横条劈成几张，各自一条，同一个钟"""
    a=Image.open(出/e['pic']); W,H=e['size']; c=e['cells']; L=[]; 名=e['pic'][:-4]
    for i in range(份):
        x1,x2=W*i//份,W*(i+1)//份; o=Image.new('RGBA',((x2-x1)*c,H)); [o.paste(a.crop((W*n+x1,0,W*n+x2,H)),((x2-x1)*n,0)) for n in range(c)]; p=f'{名}_{i+1}.png'; o.save(出/p,optimize=True); L.append({**e,'pic':p,'at':[e['at'][0]+x1,e['at'][1]],'size':[x2-x1,H]})
    (出/e['pic']).unlink(); return L
窑色=((250,232,206),(238,212,186),(206,170,152)); 灶色=((226,196,172),(198,160,138),(156,112,94)); 炊色=((236,202,174),(206,164,138),(168,122,102)); 糖铺色=((236,202,174),(176,128,106),(118,78,66))      # 糖铺背后是中间色的帐篷：亮面留着，底下压一道深的才看得见
def 主():
    J=劈(股('大烟囱',(2507,-46),12.,214,62,(2.4,9.5),3,窑色,.84,.20,包=9,碎=.95,over=['cliff',1]))
    for 名,口,sd,命,飘,升,粗,碎,色,浓 in (('帐篷1',(6486,287),11,9.6,86,20,(1.1,4.0),.8,糖铺色,.88),      # 三缕三个样：贴着棚顶往东拖
                              ('帐篷2',(7350,225),23,9.0,26,74,(.7,4.2),.7,炊色,.78),           # 差不多直着上去
                              ('帐篷3',(8300,219),37,6.2,44,27,(1.1,2.8),1.6,炊色,.78)):        # 短的一小股，快灭了
        J.append(股('炊烟_'+名,口,命,飘,升,粗,sd,色,浓,.30,碎=碎,over=['cliff',1]))
    J.append(股('面铺烟囱',(247,257),6.4,44,34,(1.3,5.2),51,灶色,.74,.24,包=7,碎=.9,over=['main',2]))          # 原来那股从半空里冒，还盖在草帘前头
    (出/'烟.json').write_text(json.dumps(J,ensure_ascii=False,indent=1))
if __name__=='__main__': 主()
