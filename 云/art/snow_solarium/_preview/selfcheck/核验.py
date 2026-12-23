"""AI Oscar .venv/bin/python -B 核验.py。核对正式 PNG，保存逐层图、第二轮改后图及检查器结果。"""
from pathlib import Path
from PIL import Image
from hashlib import sha256
import numpy as np,sys,json,math
root=Path(__file__).resolve().parents[4];sys.path.insert(0,'/Users/jiamulin/Desktop/程序programs/AI Oscar');sys.path.insert(0,str(root/'tools'))
from oscarkit.checks import check_image,report
import snow_solarium_art as art
p=art.OUT;s=p/'_preview/selfcheck';out=s/'分层';out.mkdir(exist_ok=True)
boxes={'sky':[(129,27,349,177)],'ridge':[(98,142,268,242),(435,133,565,234)],'far':[(194,93,326,255),(678,129,871,242)],'midfar':[(105,311,317,460),(411,319,620,460)],'mid':[(26,451,227,630),(342,504,508,644)],'main':[(1485,308,1657,460),(1604,350,1717,456),(1491,620,1659,704),(894,770,1006,833),(2808,881,2978,1000),(3136,713,3316,846)],'front':[(294,1217,434,1315),(3408,336,3560,451)]}
def components(alpha):
 par=[];rect=[];last=[]
 def rt(i):
  while par[i]!=i:par[i]=par[par[i]];i=par[i]
  return i
 for y,row in enumerate(alpha):
  e=np.flatnonzero(np.diff(np.r_[False,row,False]));cur=[];k=0
  for l,r in zip(e[::2],e[1::2]-1):
   l,r=int(l),int(r);i=len(par);par.append(i);rect.append((l,y,r))
   while k<len(last)and last[k][1]<l-1:k+=1
   j=k
   while j<len(last)and last[j][0]<=r+1:par[rt(i)]=rt(last[j][2]);j+=1
   cur.append((l,r,i))
  last=cur
 found={}
 for i,(l,y,r)in enumerate(rect):
  k=rt(i);t=found.get(k,[99999,99999,0,0,0]);found[k]=[min(l,t[0]),min(y,t[1]),max(r,t[2]),max(y,t[3]),t[4]+r-l+1]
 return sorted(found.values(),key=lambda q:-q[4])
log=[];sty=[]
for k,tiles in boxes.items():
 im=Image.open(p/(k+'.png')).convert('RGBA');h,w=im.height,im.width;arr=np.array(im)
 assert set(np.unique(arr[:,:,3]))<={0,255} and im.size==art.dims(k)
 cs=components(arr[:,:,3]>0);log.append(f'{k} {w}×{h} {len(cs)} 块（八邻） '+str(cs)+' SHA256 '+sha256((p/(k+'.png')).read_bytes()).hexdigest())
 yy,xx=np.ogrid[:h,:w];bg=np.array([(29,46,63),(40,58,72)],dtype='uint8')[((yy//20+xx//20)%2)]
 matte=Image.fromarray(bg).convert('RGBA');matte.alpha_composite(im);matte.convert('RGB').resize((min(1360,w),round(h*min(1360,w)/w)),Image.Resampling.NEAREST).save(out/(k+'_全层.png'))
 for j,b in enumerate(tiles):
  a=matte.crop(b);a.resize((a.width*4,a.height*4),Image.Resampling.NEAREST).save(out/(k+f'_{j+1}_{b[0]}_{b[1]}_四倍.png'))
  if j==0:
   crop=arr[b[1]:b[3],b[0]:b[2]];sty.append(report(check_image(crop,school='block_room'),k+' 构件 '+str(b)))
for n,b in [('池畔',(125,0,305,175)),('莲岸',(266,142,380,270)),('冰场',(0,120,174,212)),('井灯基座',(40,20,229,190)),('剧院',(145,18,315,190)),('放映机',(36,14,323,145)),('舞台',(20,8,225,174)),('露台',(200,111,462,211)),('初照台',(90,63,240,191))]:
 im=Image.open(p/'_preview'/('final_cam_'+n+'.png'));im.resize((1920,1080),Image.Resampling.NEAREST).save(s/('r2_after_'+n+'.png'));c=im.crop(b);c.resize((4*c.width,4*c.height),Image.Resampling.NEAREST).save(s/('r2_after_细部_'+n+'.png'))
 ss=check_image(np.array(im.convert('RGBA')),school='block_room');sty.append(report(ss,n+' 合成 480×270'))
book=json.loads((p/'walk.json').read_text());assert len(book['layers'])==7
for e in book['paths']:
 assert e['points'][0]==book['nodes'][e['a']] and e['points'][-1]==book['nodes'][e['b']]
 for a,b in zip(e['points'],e['points'][1:]):
  for t in np.linspace(0,1,19):
   foot=np.array(a)*(1-t)+np.array(b)*t;cam=np.round(np.clip(foot-[200,203],[0,0],[art.W-480,art.H-270]))
   for k,r in art.S.items(): assert np.all(np.rint(cam*r)+[480,270]<=art.dims(k))
for door in book['doors']:assert door['entry'] in json.loads((p.parent/door['to']/'walk.json').read_text())['nodes']
log.append(f"路线段 {len(book['paths'])}，门 {len(book['doors'])}，按每折线 19 个采样点循环测试七层完整覆盖 480×270。")
(s/'图层与路线检查.txt').write_text('\n'.join(log)+'\n');(s/'小奥斯卡检查器.txt').write_text('\n'.join(sty)+'\n');print('\n'.join(log))
