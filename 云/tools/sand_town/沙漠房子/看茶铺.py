"""python 看茶铺.py <图所在文件夹> <输出文件夹>：暗渠那边没有拼屏，自己拼。背景、章鱼、量法借 把关/拼屏.py 的，地用 逆光/暗渠/sand_qu_s2。出 门口、缸沿、屋里 三屏和一张整只缸。"""
import sys,json,importlib.util; from pathlib import Path; import numpy as np; from PIL import Image
H=Path(__file__).resolve(); f=H.parents[1]/'把关/拼屏.py'; sys.path.insert(0,str(f.parent)); sys.argv,A=[sys.argv[0]],sys.argv[1:]
sp=importlib.util.spec_from_file_location('拼屏_',f); K=importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
ART=H.parents[3]/'art/sand_town'; Q=ART/'逆光/暗渠/sand_qu_s2'; D=Path(A[0]); O=Path(A[1]); J=json.loads((D/'说明.json').read_text()); op=lambda p: Image.open(p).convert('RGBA'); CW=ART.parents[2]/'cloud_steam/art/areas/sand_qu_s2'
def 屏(cx,cy,w=480,h=270,里=False,章=None,背=(-1040,181)):
    """cx,cy：屏左上角的暗渠坐标。背：背景按镇子哪个位置取。"""
    im=Image.new('RGBA',(480,270)); K.S.ids=np.zeros((270,480),int); K.S.mode='露天'; K.backdrop(im,*背); im=im.resize((w,h),0) if (w,h)!=(480,270) else im
    P=json.loads((Q/'位置.json').read_text())['props']; W=json.loads((CW/'walk.json').read_text()); at={p['id']:p for p in W['props']}
    def 贴(t,x,y): c=Image.new('RGBA',im.size); c.paste(t,(int(x-cx),int(y-cy))); im.alpha_composite(c)
    for n in('cliff','平地','lower','影','main'):
        if n!='平地': 贴(op(Q/f'{n}.png'),1200,0)
    x,y=J['at']; 贴(op(D/'屋身.png'),x,y); 贴(op(D/'室内.png'),x,y)
    件=lambda n: next((op(p) for p in(Q/f'props/{n}.png',CW/f'props/{n}.png') if p.exists()),None)
    for n in('缸里的矮桌','缸里的茶罐','缸里的长凳'): t=件(n); a=at[n]['at']; 贴(t,1200+a[0],a[1])
    if not 里: 贴(op(D/'前墙.png'),x,y)
    for n in('缸片一','茶铺的长凳','茶铺的水缸'):
        if 里 and n=='茶铺的长凳': continue
        贴(件(n),1200+P[n][0],P[n][1])
    if 章: K.S.mode='露天'; t=K.D.octo_lit(); t=t if hasattr(t,'getbbox') else Image.fromarray(np.asarray(t).astype(np.uint8)); 贴(t,章[0]-48,章[1]-61)
    return im.convert('RGB')
if __name__=='__main__':
    for n,k in(('门口',dict(cx=1210,cy=184,章=(1376,424))),('缸沿',dict(cx=1230,cy=30,章=(1560,128),背=(-1040,120))),('屋里',dict(cx=1210,cy=184,里=True,章=(1390,424)))):
        im=屏(**k); a=np.array(im); im.save(O/f'茶_{n}.png'); m=K.measure(a,'露天'); print(n,m)
        if n=='屋里': L=a[0:241,120:357]@np.array([.299,.587,.114]); print('  房间 中',round(float(np.median(L))),'暗占',round(float((L<45).mean()*100),1),'到230',round(float((L>=230).mean()*100),2))
    屏(1210,60,540,400).save(O/'茶_整只.png'); 屏(1210,60,540,400,里=True).save(O/'茶_整只屋里.png')
