"""面铺、糖铺、面摊：中午一张、傍晚一张并排，火照进真的整屏里（底是 cloud_steam/tools/town_map.py 出的一屏，先出到临时夹）。python3 -B 傍晚看.py 临时夹"""
import sys; from 动图 import *
T=sys.argv[1]+'/'; J=json.loads((FO/'火.json').read_text())+json.loads((O/'面摊.json').read_text())
房={'mian':('sand_huaishu','mian'),'tang':('sand_ji_s2','tang')}
表=[('mian','面铺炉火',60,190,(120,90,240,130)),('tang','糖铺炉火',6540,130,(110,70,240,130)),('摊','面摊_火和气',7120,420,(120,130,240,130))]
def 屏(k,名,x,y,晚,n):
    im=Image.open(T+f"晚_{k}_{'evening' if 晚 else 'noon'}.png").convert('RGBA'); e=next(q for q in J if q['pic']==名+('_晚' if 晚 else '')+'.png'); o=放(im.copy(),e,n,x,y,FO if (FO/e['pic']).exists() else O)
    if k in 房:                                                      # 挂在 main+2：屋里的箱子、人在它前面，和墙不一样的地方都让出来
        b=np.array(屋底(*房[k],x,y,480,270)).astype(float)[...,:3]*(晚色 if 晚 else 1); p=np.array(im); q=np.array(o); 挡=(np.abs(p[...,:3]-b).max(-1)>5); q[挡]=p[挡]; o=Image.fromarray(q)
        if k=='tang': o=放(o,next(q for q in J if q['pic']=='糖锅的灶'+('_晚' if 晚 else '')+'.png'),n,x,y)
    return o
if __name__=='__main__':
    for k,名,x,y,(a,b,w,h) in 表:
        F=[]
        for n in range(48):
            W=Image.new('RGBA',(2*w+4,h),(12,8,8,255))
            for i in (0,1): W.paste(屏(k,名,x,y,i,n).crop((a,b,a+w,b+h)),(i*(w+4),0))
            F.append(W)
        存动(f'{名}_中午和傍晚_动图.gif',F[:16] if k=='摊' else F[:12] if k=='mian' else F,3)
    W=Image.new('RGB',(1930,1640))
    for r,(k,名,x,y,_) in enumerate(表): [W.paste(屏(k,名,x,y,i,3).convert('RGB').resize((960,540),0),(i*964,r*546)) for i in (0,1)]
    W.save(O/'火_中午和傍晚_整屏.png')
