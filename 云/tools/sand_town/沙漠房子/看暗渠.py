"""python 看暗渠.py <图所在文件夹|空> <输出png> <左上x> <左上y> [屋里] [章鱼x,y]：暗渠任一屏（480×270），四块地一起拼。房子图按 说明.json 贴；写「空」只看地。"""
import sys,json,importlib.util; from pathlib import Path; import numpy as np; from PIL import Image
H=Path(__file__).resolve(); f=H.parents[1]/'把关/拼屏.py'; sys.path.insert(0,str(f.parent)); A=sys.argv[1:]; sys.argv=[sys.argv[0]]
sp=importlib.util.spec_from_file_location('拼屏_',f); K=importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
ART=H.parents[3]/'art/sand_town'; Q=ART/'逆光/暗渠'; CW=ART.parents[2]/'cloud_steam/art/areas'; op=lambda p: Image.open(p).convert('RGBA')
块={'s1':(0,0),'s2':(1200,0),'s3':(2400,0),'s4':(3600,0),'x1':(0,560),'x2':(1200,560),'x3':(2400,560),'x4':(3600,560)}
def 屏(D,cx,cy,里=False,章=None):
    im=Image.new('RGBA',(480,270)); K.S.ids=np.zeros((270,480),int); K.S.mode='露天'; K.backdrop(im,-1040,181) if cy<420 else im.paste((40,20,18,255),(0,0,480,270))
    def 贴(t,x,y,加=False):
        c=Image.new('RGBA',im.size); c.paste(t,(int(x-cx),int(y-cy)))
        if 加: b=np.array(im).astype(int); d=np.array(c).astype(int); b[...,:3]=np.minimum(255,b[...,:3]+d[...,:3]*d[...,3:]//255); im.paste(Image.fromarray(b.astype(np.uint8)))
        else: im.alpha_composite(c)
    bs=[(n,x,y) for n,(x,y) in 块.items() if x<cx+480 and x+1200>cx and y<cy+270 and y+560>cy]
    for l in('cliff','lower','影','main'):
        for n,x,y in bs:
            p=Q/f'sand_qu_{n}/{l}.png'; p.exists() and 贴(op(p),x,y)
    偏=lambda n,l: next(((a['x'],a['y']) for k,a in json.loads((Q/f'sand_qu_{n}/位置.json').read_text()).get('动画',{}).items() if l.startswith(k+'_')),(0,0))
    for n,x,y in bs:
        p=Q/f'sand_qu_{n}/水_0.png'; p.exists() and 贴(op(p),x+偏(n,'水_0')[0],y+偏(n,'水_0')[1])
    J=json.loads((D/'说明.json').read_text()) if D else None
    if D: [贴(op(D/f'{n}.png'),*J['at']) for n in('屋身','室内')]
    def 件(屋内):
        for n,x,y in bs:
            at=json.loads((Q/f'sand_qu_{n}/位置.json').read_text())['props'] if (Q/f'sand_qu_{n}/位置.json').exists() else {}
            for p in json.loads((CW/f'sand_qu_{n}/walk.json').read_text())['props']:
                if (p['zone']=='indoor')!=屋内 or (里 and p.get('fades')): continue
                q=next((q for q in(Q/f"sand_qu_{n}/props/{p['id']}.png",CW/f"sand_qu_{n}/props/{p['id']}.png") if q.exists()),None); a=at.get(p['id'],p['at']); q and 贴(op(q),x+a[0],y+a[1])
    if D: 件(True); 里 or 贴(op(D/'前墙.png'),*J['at'])
    件(False)
    if 章: t=K.D.octo_lit(); t=t if hasattr(t,'getbbox') else Image.fromarray(np.asarray(t).astype(np.uint8)); 贴(t,章[0]-48,章[1]-61)
    for n,x,y in bs:
        for l in('近岸',):
            p=Q/f'sand_qu_{n}/{l}.png'; p.exists() and 贴(op(p),x,y)
        for l in('波光_0','灯火_0','光柱'):
            p=Q/f'sand_qu_{n}/{l}.png'; p.exists() and 贴(op(p),x+偏(n,l)[0],y+偏(n,l)[1],True)
    return im.convert('RGB')
if __name__=='__main__':
    D=None if A[0]=='空' else Path(A[0]); 里='屋里' in A; c=[tuple(map(int,q.split(','))) for q in A[4:] if ',' in q]; im=屏(D,int(A[2]),int(A[3]),里,c[0] if c else None); im.save(A[1]); a=np.array(im); L=a@np.array([.299,.587,.114]); m=K.measure(a,'露天' if int(A[3])<420 else '地下'); print(Path(A[1]).stem,m)
    if 里:
        J=json.loads((D/'说明.json').read_text())['房间']; x0,y0,x1,y1=[int(v) for v in J]; r=L[max(y0-int(A[3]),0):y1-int(A[3]),max(x0-int(A[2]),0):x1-int(A[2])]; print('  房间 中',round(float(np.median(r))),'暗占',round(float((r<45).mean()*100),1),'到230',round(float((r>=230).mean()*100),2))
