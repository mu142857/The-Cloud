"""热气的格子图和 4 倍动图。python3 -B 气看.py"""
from 底 import *
底图=Image.open(O/'底_茶棚.png').convert('RGBA'); J={e['n']:e for e in json.loads((O/'格子.json').read_text())}
_b=np.array(底图); _o=np.array(Image.open(R/'云/art/sand_town/凉沟/半腰/6b_气和水.png').convert('RGBA'))[...,3]>0      # 底图里还有那两缕定住的，拿右边的亮天补上（只为看，游戏里是抠层）
for _y,_x in zip(*np.nonzero(_o[130:176,840:870])):
    _d=next((d for d in range(1,9) if not _o[_y+130,_x+840+d]),0); _b[_y+110,_x+230]=_b[_y+110,_x+230+_d]
底图=Image.fromarray(_b)
def 贴(im,n,名,x,y): e=J[名]; w,h=e['size']; s=Image.open(O/f'{名}.png').convert('RGBA'); i=n%e['cells']; l=Image.new('RGBA',im.size); l.paste(s.crop((i*w,0,i*w+w,h)),(e['at'][0]-x,e['at'][1]-y)); im.alpha_composite(l); return im
if __name__=='__main__':
    x,y,w,h=1800,1150,120,110; b=底图.crop((x-1610,y-1060,x-1610+w,y-1060+h)); F=[]
    for n in range(48): im=贴(贴(b.copy(),n,'炉火_茶棚',x,y),n,'热气_茶壶',x,y); F.append(im.convert('RGB'))
    G4=[f.resize((w*4,h*4),0).quantize(256,dither=0,kmeans=2) for f in F]; G4[0].save(O/'热气_动图.gif',save_all=True,append_images=G4[1:],duration=100,loop=0)
    e=J['热气_茶壶']; cw,ch=60,52; S=Image.new('RGB',(8*(cw*4+8),2*(ch*4+8)),(20,14,10))
    for n in range(16): S.paste(F[n].crop((46,12,46+cw,12+ch)).resize((cw*4,ch*4),0),(n%8*(cw*4+8),n//8*(ch*4+8)))
    S.save(O/'热气_十六格放大.png'); print(e,S.size)
