"""三屏对照：左没有影子、右有；上中午、下傍晚。python3 -B 看.py [街|牲口市|木廊]"""
from 影 import *
屏=dict(街=(7420,130),牲口市=(6800,790),木廊=(7150,470))
if __name__=='__main__':
    for 名 in sys.argv[1:] or list(屏):
        W=Image.new('RGB',(1928,1088),(12,8,8)); c=屏[名]
        for j,段 in enumerate(('noon','evening')):
            T=开(*c,段); n={}; b=画(T,c,段,True,数=n); T=开(*c,段); a=画(T,c,段,False)
            for i,q in enumerate((a,b)): W.paste(q.convert('RGB').resize((960,540),0),(i*968,j*548))
            z=n['S'][c[1]-T.Y0:c[1]-T.Y0+270,c[0]-T.X0:c[0]-T.X0+480]; p=n['平'][c[1]-T.Y0:c[1]-T.Y0+270,c[0]-T.X0:c[0]-T.X0+480]; print(名,段,'地面',int(p.sum()),'一档',int((z==1).sum()),'两档',int((z==2).sum()),'太阳在屏幕',日x(c[0]))
        W.save(O/f'对照_{名}.png')
