"""出全集市的图，一次出齐（约 20 秒）：python3 -B 出.py
  影_白天_N.png / 影_傍晚_N.png + 影.json   贴在地面上的影子，照 sand_jing.json 的 wide 写好了，over main 1
  平_<块>.png                              哪里能铺人的长影（给 data/sun/taowa.json 的「平地」）
  棚_<块>.png                              头上有遮的那几列（给「棚」，人的亮边在里头暗到三成）
  遮_<块>.png                              人影到这儿停（给「地影」）"""
from 影 import *
import 影
宽=400
def 条(P,名,when):
    out=[]; n=0
    for y0,y1 in ((0,460),(460,760),(760,1100)):                      # 街面、木廊、牲口市各自切，不带中间的空
        for x in range(X1,X2,宽):
            q=P[y0-Y0:y1-Y0,x-X0:min(x+宽,X2)-X0]; r=np.nonzero(q[...,3].any(1))[0]; c=np.nonzero(q[...,3].any(0))[0]
            if not len(r): continue
            t=q[r[0]:r[-1]+1,c[0]:c[-1]+1]; n+=1; f=f'影_{名}_{n}'; Image.fromarray(t).save(O/(f+'.png'),optimize=True)
            out.append(dict(layer='街影_'+名,pic=f'云/art/sand_town/街影/{f}.png',at=[int(x+c[0]),int(y0+r[0])],size=[t.shape[1],t.shape[0]],over=['main',1],look='new',when=when))
    return out
if __name__=='__main__':
    T,P1,S1,平,已=算((7420,130),'noon'); print('布的影子',int((P1[...,3]==250).sum()),'边外',int((P1[...,3]==4).sum())); 棚1=影.棚图; T,P2,S2,_,_=算((7420,130),'evening'); 棚=棚1&影.棚图; X0,Y0=T.X0,T.Y0
    for f in O.glob('影_*_*.png'): f.unlink()                          # 只删自己上一回出的
    P3=算((7420,130),'morning')[1]; A=条(P1,'白天',['noon','afternoon'])+条(P2,'傍晚',['evening'])+条(P3,'早上',['morning']); (O/'影.json').write_text(json.dumps(A,ensure_ascii=False,indent=1))
    print(len(A),'条，显存',round(sum(q['size'][0]*q['size'][1]*4 for q in A)/1e6,2),'MB'); f1,f2=填满(S1,平)|已,填满(S2,平)|已; 街=np.zeros_like(平); 街[:460-Y0]=1
    for 名,z in (('街',街),('下层',~街)): print(名,'地面',int((平&z).sum()),'白天影',int((f1&z).sum()),'傍晚影',int((f2&z).sum()),'两个时段都有',int((f1&f2&z).sum()),'亮着',round(float(((S1==0)&平&z).sum()/(平&z).sum()),2),round(float(((S2==0)&平&z).sum()/(平&z).sum()),2))
    for b in T.B:
        if not b['id'].startswith('sand_ji'): continue
        x,y=b['x']-X0,b['y']-Y0; w,h=b['w']['size']; p=平[y:y+h,x:x+w]; g=(f1&f2)[y:y+h,x:x+w]
        if p.sum()<400: print(b['id'],'没有平地'); continue
        for 名,m in (('平',p),('遮',g),('棚',棚[y:y+h,x:x+w])): im=np.zeros(m.shape+(4,),np.uint8); im[m]=(255,255,255,255); Image.fromarray(im).save(O/f"{名}_{b['id']}.png",optimize=True)
        r=np.nonzero(p.any(1))[0]; c=np.nonzero(p.any(0))[0]; print(b['id'],'在',[b['x'],b['y']],'平地 x',b['x']+c[0],b['x']+c[-1],'y',b['y']+r[0],b['y']+r[-1],[int(v)+b['y'] for v in r[np.r_[True,np.diff(r)>1]]])
