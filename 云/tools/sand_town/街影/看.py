"""三屏对照：左没有影子、右有；上中午、下傍晚。python3 -B 看.py 街|牲口市|木廊；
自己看连着几屏：python3 -B 看.py 连 noon|evening 出图 x,y x,y …（只有加了影子的样子，下面是地面放大）"""
from 影 import *
屏=dict(街=(7420,130),牲口市=(6800,790),木廊=(7150,470))
if __name__=='__main__':
    if sys.argv[1]=='连':
        段,出,点=sys.argv[2],sys.argv[3],[tuple(map(int,q.split(','))) for q in sys.argv[4:]]; Q=拼(段,点); n=(len(Q)+1)//2; W=Image.new('RGB',(1928,n*548),(12,8,8))
        for i,(_,q) in enumerate(Q): W.paste(q.resize((960,540),0),(i%2*968,i//2*548))
        W.save(出); sys.exit()
    for 名 in sys.argv[1:]:
        W=Image.new('RGB',(1928,1088),(12,8,8))
        for j,段 in enumerate(('noon','evening')):
            for i,q in enumerate(拼(段,[屏[名]])[0]): W.paste(q.resize((960,540),0),(i*968,j*548))
        W.save(O/f'对照_{名}.png')
