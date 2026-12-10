"""用原生场景全部 PNG 与 walk.json 重建一段连续侧视移动。AI Oscar Python -B 本脚本 area node1 node2 ...。无 Godot 窗口。"""
from pathlib import Path
import heapq,json,math,sys,random
import numpy as np
from PIL import Image, ImageDraw, ImageOps
def render(root,n,stops):
 a=root/'art'/n;pr=a/'_preview';data=json.loads((a/'walk.json').read_text());nodes=data['nodes'];size=data['size']
 layers=[(row,Image.open(a/(row['name']+'.png')).convert('RGBA')) for row in data['layers']]
 sheet=Image.open(root/'art/characters/chen/chen_oscar.png').convert('RGBA')
 tiles={i:sheet.crop((i*68,0,i*68+68,60)) for i in [7,8,9,10,18,19,20,21,22,23]}
 def paint(f,pos,walk,flipped):
  x,y=pos;ox=int(max(0,min(size[0]-480,round(x-200))));oy=int(max(0,min(size[1]-270,round(y-203))))
  im=Image.new('RGBA',(480,270))
  for row,layer in layers:
   xx=round(ox*row['speed'][0]);yy=round(oy*row['speed'][1]);im.alpha_composite(layer.crop((xx,yy,xx+480,yy+270)))
   if row['name']=='main':
    fr=18+f%6 if walk else 7+f%4;tile=tiles[fr];tx=round(x)-ox-(40 if flipped else 28);ty=round(y)-oy-(57 if walk else 56)
    im.alpha_composite(ImageOps.mirror(tile) if flipped else tile,(tx,ty))
  return im.convert('RGB')
 # Dijkstra by physical length instead of node count, preserving each authored curve.
 adj={k:[] for k in nodes}
 for e in data['paths']:
  points=e.get('points') or [nodes[e['a']],nodes[e['b']]]
  if tuple(points[0])!=tuple(nodes[e['a']]):points=[nodes[e['a']],*points]
  if tuple(points[-1])!=tuple(nodes[e['b']]):points=[*points,nodes[e['b']]]
  length=sum(math.dist(p,q) for p,q in zip(points,points[1:]))
  # The segment may be gated; route is a showcase with the credentials indicated below.
  adj[e['a']].append((length,e['b'],points))
  if not e.get('oneway'):adj[e['b']].append((length,e['a'],points[::-1]))
 def link(a,b):
  heap=[(0,a)];prev={};dist={a:0}
  while heap:
   g,k=heapq.heappop(heap)
   if k==b:break
   for step,other,pts in adj[k]:
    if g+step<dist.get(other,float('inf')):dist[other]=g+step;prev[other]=(k,pts);heapq.heappush(heap,(g+step,other))
  result=[]
  while b!=a:
   x,pts=prev[b];result.append(pts);b=x
  return result[::-1]
 cohorts=[];dist_total=0
 for u,v in zip(stops,stops[1:]):
  pts=[list(nodes[u])]
  for piece in link(u,v):pts+=piece[1:]
  steps=[0]
  for x,y in zip(pts,pts[1:]):steps.append(steps[-1]+math.dist(x,y))
  dist_total+=steps[-1];cohorts.append((np.array(pts),np.array(steps)))
 # 10 fps, cap long journeys; no dissolves or arbitrary jumps between cameras.
 stride=max(18,dist_total/255)
 frames=[];dur=[];prev=None;left=False
 def add(xy,moving,ms):
  nonlocal prev,left
  if prev is not None and abs(xy[0]-prev[0])>0.5:left=xy[0]<prev[0]
  frames.append(paint(len(frames),xy,moving,left));dur.append(ms);prev=xy
 add(nodes[stops[0]],False,600)
 for pts,l in cohorts:
  for s in np.arange(stride,l[-1],stride):add([np.interp(s,l,pts[:,0]),np.interp(s,l,pts[:,1])],True,100)
  add(pts[-1],False,570)
 path=pr/'行走与攀爬.webp';frames[0].save(path,save_all=True,append_images=frames[1:],duration=dur,loop=0,lossless=True,method=2)
 with Image.open(path) as im:assert im.is_animated and im.n_frames>20 and im.size==(480,270)
 (pr/'动图路线.txt').write_text('用各层原图叠加的连续路线预览。每帧沿 walk.json 插值，按视差系数分别裁取，没有引擎截图。\n'+' → '.join(stops)+f'\n路程 {round(dist_total)} 个原生像素，{len(frames)} 帧，时长 {sum(dur)/1000:.1f} 秒。为便于浏览播放速度加快；静态层以外的运行时粒子和状态灯未叠入。\n')
 print(n,path.stat().st_size,len(frames))
if __name__=='__main__':render(Path.cwd(),sys.argv[1],sys.argv[2:])

