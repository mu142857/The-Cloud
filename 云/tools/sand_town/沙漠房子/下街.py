import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).parent))
from 上街 import *
OFF={**NONE,'缸婆_墙':None,'缸婆_沉':None,'下街_沉':None,'缸婆_影':None,'拉坯铺_沉':None,'屋影':None}; del OFF['最前_']; OFF['最前_上街']=None
def beam(a,P,k,col=(255,214,150)):
    """漏下来的一道光：P 屏幕多边形。中间亮两边淡，两档，硬边。"""
    o=a.astype(float); L=D.lum(a)
    for p in P:
        m=D.poly(480,270,p); q=m*1.; e=box(q,3)>.93; w=(m*k*.6+(m&e)*k*.5)[...,None]*np.clip((250-L)/120,.2,1)[...,None]; o=o*(1-w)+np.array(col,float)*w
    return np.round(o).astype(np.uint8)
def pool(a,cx,cy,rx,ry,k=.5,seed=3):
    X,Y=np.meshgrid(np.arange(480),np.arange(270)); z=((X-cx)/rx)**2+((Y-cy)/ry)**2+(D.noise(480,270,9,2.5,seed)-.5)*.9; o=a.astype(float)
    for r,q in((1.,.5),(.55,.6)): m=(z<r)[...,None]; o=np.where(m,o*(1-k*q)+np.array([255,216,150])*k*q,o)
    return np.round(o).astype(np.uint8)
def lower(mian,gang,cliff,px=330,mat=True):
    a,n=台.show(px,400,{**OFF,'叠顶.png':at_(cliff,185,45)},dict(mian=(mian.出(shade=True),mian.x0,mian.y0),gang=(gang.出(shade=True),gang.x0,gang.y0))); return a,n
def 席(h):
    h.杆([(168,303),(200,308),(232,302)],v=.40); h.棚([(166,300),(232,298),(234,303),(214,309),(200,307),(184,309),(166,305)],'席',.46); return h
def 甲(): a,n=lower(席(房.面_甲()),房.缸_甲(),房.崖_('甲')); return 光_(a),n
def 乙(): a,n=lower(席(房.面_乙()),房.缸_乙(),房.崖_('乙')); return 光_(a),n
def 光_(a):
    """太阳从上街边沿漏下来一道，被巷子上头的草席切成几条，落在巷口。"""
    a=D.sat(np.dstack([a,np.full(a.shape[:2],255,np.uint8)]),.93)[...,:3]
    a=beam(a,[[(158,-1),(200,-1),(126,100),(90,100)],[(91,104),(101,104),(62,204),(48,204)],[(106,104),(112,104),(77,204),(68,204)],[(116,104),(128,104),(100,204),(84,204)]],.20); return pool(a,72,205,36,4.5,.62)
if __name__=='__main__':
    a,_=dict(甲=甲,乙=乙)[sys.argv[2]](); print(台.K.measure(a,'街里')); Image.fromarray(a).save(sys.argv[1]); Image.fromarray(a).resize((1920,1080),0).save(sys.argv[1][:-4]+'_4倍.png')
