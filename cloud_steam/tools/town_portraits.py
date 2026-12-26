"""槐树下三位店主的摸包立绘。python3 -B tools/town_portraits.py [gangpo manyi zhengyi]
沿用云/tools/beings 的半身像画笔、手指骨架和眼珠规格。全部按原生坐标落笔，旧图不参与生成。
"""
import json
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "云/tools/beings"))
import face_han as rig
from face_kit import Cv

OUT = ROOT / "art/steal/新"
RIM = ["#dda270", "#f7ce99", "#fff1c9"]
FUR = "#321d21 #452627 #5c3330 #754238 #8c5141 #aa6a52 #c78c66 #dda782 #ebc298".split()
CHEEK = "#572e2b #774338 #895143 #a6644c #c37f5c #d99c75 #e9ba8d #ffdaa7".split()
HAIR = "#51403a #6e584b #927866 #b69b81 #d1b499 #eed1ad #ffe4be #fff0cb".split()
GLAZE = "#202728 #333c37 #485144 #627559 #8c9c73 #b5c097 #e5ddaf".split()
NOSE = "#461c20 #722e2b #924437 #b05847 #d67561 #eea080 #ffd6a0".split()
CLAY = "#331b1c #572925 #76352a #93442d #b65d3f #d08050 #eda16a #ffc58a".split()
CROC = "#202121 #34342a #424531 #525940 #6a7147 #888955 #a8a268 #c5bd81 #ebd799".split()
BELLY = "#40322b #5b4531 #816240 #a88859 #c1a373 #e8c387 #fedb99".split()
ROSE = "#472329 #603236 #833f40 #9a534c #b97561 #d39376 #ebb994".split()
OCHRE = "#472b20 #684321 #915523 #aa6b2a #ce8e3e #e6ae59 #ffcf83 #ffe2a5".split()
BUN = "#6e432e #875538 #a76e48 #bb835a #d59e6f #e8b887 #f6d2a2 #ffe6bd #fff3cf".split()
BAMBOO = "#40251c #633b20 #805226 #aa7033 #c69147 #e8b66a #ffd691".split()
MOUTH = "#36171a"
EYES = {"gangpo": ((142,65),(177,62)), "manyi": ((134,60),(173,58)), "zhengyi": ((138,69),(180,69))}
SKIN = {"gangpo": CHEEK, "manyi": CROC, "zhengyi": BUN}
SHIFT = [(0,0)] * 3 + [(-3,0),(1,-1),(0,-1)]


def shape(c, points, colors, depth=.68, light=0, rough=0, **opts):
    m = c.mask(points)
    z = c.puff(m,depth,1.35)
    if rough:
        z += c.noise(4,3,33)*rough
    return c.paint(m,z,colors,tone=light,rim=RIM,edge=1,**opts)


def cord(c, points, colors, light=0, **opts):
    m,z = c.tube(points)
    return c.paint(m,z,colors,tone=light,rim=RIM,**opts)


def pleat(c, line, mask, value=-2):
    c.line(line,value,mask)
    c.line([(x+.5,y+1.5) for x,y in line],1,mask)


def mole(c):
    # 鼹鼠的银发髻、插碎瓷的发簪和铲子一样的手，见 pai.py。
    knot = shape(c,"89,49 80,39 82,26 92,17 107,16 119,23 121,36 111,47",HAIR,rough=.7)
    for k in range(4):
        pleat(c,[(78,31+k*5),(91,38+k*3),(107,34+k*3),(117,20+k*4)],knot)
    cord(c,[(78,17,2),(97,31,2),(118,48,1)],OCHRE)
    shape(c,"73,21! 70,11! 78,9! 86,15! 81,24!",GLAZE)
    c.line("72,12 77,15 80,21",HAIR[6])
    m = c.mask("99,58 111,39 139,30 164,32 185,43 193,62 189,87 176,100 149,110 119,103 103,90")
    z = c.puff(m,.72,2.7)+c.noise(3,2,8)*.45
    for x,y in EYES["gangpo"]:
        z -= 7*np.exp(-((c.U-x)/11)**2-((c.V-y)/8)**2)
    c.paint(m,z,FUR,tone=.3+c.noise(7,4,3)*.55,rim=RIM,edge=1)
    hair = shape(c,"104,86 94,73 92,54 97,39 115,25 132,21 151,23 166,31 145,34 121,50 113,72",HAIR,.58,-.3,.75)
    for k in range(6):
        pleat(c,[(96+3*k,81),(94+3*k,56),(108+4*k,36),(143+4*k,22+2*k)],hair,-1)
    shape(c,"105,83 98,77 98,67 105,62 114,65 116,75 112,82",CHEEK,.82)
    c.line("104,77 103,70 108,68 111,72",FUR[1])
    cord(c,[(103,80,2.8),(103,84,2),(105,88,3.6)],GLAZE)
    for j in range(2):
        pleat(c,[(136,44+j*5),(151,40+j*5),(165,42+j*5)],m,-1)
    mask = shape(c,"117,84 130,76 148,81 164,91 159,101 139,104 122,98",CHEEK,.5,-.7,.45)
    pleat(c,[(119,85),(128,94),(138,96)],mask)
    shape(c,"149,83 158,70 170,69 183,74 202,77 209,83 203,90 181,94 157,93",CHEEK,.74,.4,.32)
    shape(c,"190,80 195,74 206,73 214,78 211,85 202,90 193,87",NOSE,.85)
    c.line("196,81 199,83 200,85",MOUTH)
    c.line("207,83 210,80",MOUTH)
    for j in range(3):
        c.line([(164,84+3*j),(145,82+5*j),(118-5*j,78+j*10)],HAIR[3-j])
        c.line([(188,86+2*j),(205,88+3*j),(222,85+6*j)],HAIR[4-j])


def gator(c):
    # 满姨头巾压住后脑，鼻孔长在吻尖。嘴下排小牙随下颌动。
    shape(c,"93,62 71,54 60,33 81,37 96,52 79,24 96,26 104,45",OCHRE,.76)
    head = c.mask("85,78 93,50 118,38 134,38 148,48 156,48 170,36 186,40 194,59 208,67 236,64 248,58 261,64 264,78 255,88 223,92 180,94 138,101 109,103 90,95")
    scales,tone = c.scales(8.4,1.85,19,1.12,.83)
    z = c.puff(head,.72,2)+scales
    for x,y in EYES["manyi"]:
        z += 6*np.exp(-((c.U-x)/14)**2-((c.V-y+7)/9)**2)
    c.paint(head,z,CROC,tone=tone*.7-.5*c.gap,rim=RIM,edge=1)
    scarf = shape(c,"88,92 78,78 81,53 90,35 109,25 128,25 142,33 143,39 121,47 108,65 99,91 93,100",OCHRE,.7,rough=.35)
    for i in range(3):
        pleat(c,[(82+i*5,90),(90+i*5,53),(107+i*6,36),(132+i*5,25)],scarf)
    shape(c,"78,46 78,36 88,32 96,38 96,49 85,53",OCHRE)
    cord(c,[(186,74,6),(204,76,7),(229,74,8),(250,69,9)],CROC,1.1)
    for x,y in [(235,69),(254,64)]:
        shape(c,[(x-6,y+3),(x-5,y-4),(x+2,y-6),(x+6,y+2)],CROC,1)
        c.line([(x-4,y+1),(x,y-2),(x+3,y)],CROC[0])
        c.line([(x-2,y+1),(x,y),(x+2,y)],CROC[0])
    for x,y in [(165,78),(172,75),(179,80),(194,84),(226,81),(245,78),(210,82),(155,83)]:
        c.line([(x-2,y),(x,y-1),(x+2,y)],-2,head)
    for i in range(2):
        pleat(c,[(110,78+i*6),(119,84+i*6),(132,84+i*6)],head,-1)


def dumpling(c):
    # 面团顶部捏出七道长短不一的褶，顺着褶的起伏打光。
    m = c.mask("83,89 85,65 98,42 121,30 140,22 153,19 178,28 199,36 217,54 226,78 223,99 208,111 174,118 128,116 98,108")
    z = c.puff(m,.79,3)+c.noise(6,4,5)*.36
    lines = []
    for x,y in [(87,62),(108,54),(127,47),(150,54),(174,46),(196,49),(215,61)]:
        start=148+(x-148)*.13
        q=[(start,24),((start+x)/2+4,33),(x,y)]
        z += c.groove(q,2.6,4.3)
        lines.append(q)
    for x,y in EYES["zhengyi"]:
        z -= 3.7*np.exp(-((c.U-x)/12)**2-((c.V-y)/7)**2)
    c.paint(m,z,BUN,tone=c.noise(10,7,9)*.55,rim=RIM,edge=1)
    for q in lines:
        pleat(c,q,m,-1)
    shape(c,"132,29 136,18 144,17 147,13 154,15 159,19 166,22 159,30 148,32",BUN,.8,.3,.45)
    c.line("142,24 149,21 157,23 149,26 146,24",BUN[2])
    for x in [110,192]:
        blush = c.mask([(x-10,86),(x-2,80),(x+10,80),(x+13,86),(x+2,91),(x-9,90)])
        c.rid[blush] = c.rix(CHEEK)
        for j in range(3):
            c.line([(x-5+j*5,87),(x-3+j*5,83)],1,blush)
    pleat(c,[(95,95),(111,104),(127,105)],m,-1)


def expressions(who, angle):
    base = Cv(deg=angle)
    {"gangpo":mole, "manyi":gator, "zhengyi":dumpling}[who](base)
    frames = []
    for ex,(dx,dy) in enumerate(SHIFT):
        # 和游戏里的 EYE_SHIFT 同步，眼白由游戏从透明眼眶后面透出来。
        c = Cv(dx=dx,dy=dy,deg=angle)
        c.R = base.R.copy()
        c.rid = np.roll(base.rid,(dy,dx),(0,1))
        c.idx = np.roll(base.idx,(dy,dx),(0,1))
        for side,(x,y) in enumerate(EYES[who]):
            w = 8 if side==0 else 7
            h = [3.6,1.6,0,3.3,1.8 if not side else 4,4.8][ex]
            lift = (4 if side else -3) if ex==4 else (2 if ex==5 else 0)
            brow = {"gangpo":HAIR,"manyi":CROC,"zhengyi":BAMBOO}[who]
            cord(c,[(x-w-3,y-8-lift,1),(x-2,y-11-lift,3),(x+w+1,y-8,1.4)],brow,0 if who=="gangpo" else -1.2)
            bottom=[(x-w,y),(x-2,y+h),(x+3,y+h),(x+w,y-1)]
            c.line([(x-w-2,y+5),(x-2,y+7),(x+6,y+5)],-2)
            c.line([(x-w-1,y+6),(x-2,y+8),(x+5,y+6)],1)
            if h:
                upper=[(x-w,y),(x-3,y-h),(x+3,y-h),(x+w,y-1)]
                c.cut(c.mask(upper+bottom[-2:0:-1]))
                c.line(upper,MOUTH)
                c.line([(u,v-1) for u,v in upper],MOUTH)
                c.line(bottom,-2)
            else:
                line=[(x-w-1,y),(x,y+2),(x+w,y)]
                c.line(line,MOUTH)
                c.line([(a,b-1) for a,b in line],MOUTH)
        frames.append(c)
    return frames


def jaw(who,i,angle):
    c = Cv(deg=angle)
    gap = (0,3,6,11,8)[i]
    if who=="manyi":
        # 牙错开排列，颌骨在嘴角处开合。
        lip = [(125,92),(154,94),(205,91),(246,87),(261,84)]
        low = [(x,y+1+gap*(x-125)/136) for x,y in lip]
        c.flat(c.mask(lip+low[::-1]), MOUTH)
        shape(c,low+[(256,94+gap),(227,103+gap),(177,111+gap/2),(141,112),(121,104)],BELLY,.63,rough=.44)
        c.line(lip,MOUTH)
        for x,y,tip in [(147,94,6),(164,94,-6),(182,92,7),(200,91,5),(217,91,-8),(231,89,7),(250,86,4)]:
            y += (gap*(x-125)/136+2) if tip<0 else -1
            c.flat(c.mask([(x-3,y),(x+1,y+tip),(x+3,y)],False),HAIR[6])
            c.line([(x-3,y),(x+1,y+tip)],HAIR[3])
    else:
        x,y,w = (173,95,18) if who=="gangpo" else (161,91,14)
        if i==4: w=7
        if who=="gangpo":
            shape(c,[(x-w-4,y),(x,y+1),(x+w,y-2),(x+w-5,y+8+gap),(x-5,y+11+gap),(x-w,y+7)],CHEEK,.52,-1,.3)
        top=[(x-w,y-3),(x-4,y),(x+6,y),(x+w,y-2)]
        c.line(top,MOUTH)
        if gap:
            c.flat(c.mask(top+[(x+w-3,y+gap-2),(x,y+gap),(x-w+4,y+gap-2)]),MOUTH)
            if gap>=6:
                c.flat(c.mask([(x-w*.58,y+gap-1),(x-1,y+gap-4),(x+w*.65,y+gap-2),(x+1,y+gap)]),NOSE[4])
            if who=="gangpo":
                for xx in [x,x+5]:
                    c.flat(c.mask([(xx,y),(xx+4,y),(xx+3,y+3),(xx,y+3)],False),HAIR[6])
        c.line([(x-6,y+gap+3),(x+2,y+gap+4),(x+7,y+gap+3)],SKIN[who][3])
    return c


def body(who,i):
    c=Cv(300,160,dy=-i)
    if who=="gangpo":
        shape(c,"68,166 68,126 85,95 119,84 169,86 201,101 222,134 228,167",FUR,.71,-.9,.5)
        jar=shape(c,"49,168! 52,115! 64,105! 78,117! 92,115! 112,129! 134,125! 153,133! 174,123! 205,124! 225,114! 238,132! 244,170!",CLAY,.67,-.6,.55)
        c.line("55,115 65,108 78,120 90,118 111,131 135,128 154,136 173,126 204,126",HAIR[5],jar,False)
        shape(c,"105,152! 122,134! 137,138! 148,166! 103,168!",GLAZE,.47,clip=jar)
        c.line("160,136 178,141 171,150 191,161",CLAY[0],jar,False)
        for x,y in [(115,141),(141,147),(174,142),(177,155)]:
            cord(c,[(x-5,y+2,1.4),(x-4,y,1.4),(x+5,y-3,1.5),(x+6,y,1.3)],HAIR,-1)
    elif who=="manyi":
        for x in range(54,99,14):
            shape(c,[(x-9,130),(x-6,99-(x-54)*.4),(x+8,114-(x-54)*.4)],CROC,.65)
        shape(c,"49,171 54,124 79,99 109,84 144,88 192,101 218,128 215,166",CROC,.66,rough=.72)
        vest=shape(c,"60,167 56,122 75,100 102,89 123,91 128,116 151,139 167,141 196,116 217,124 228,166",ROSE,.6,-.4,.6)
        for j in range(3):
            pleat(c,[(112-j*5,86),(121-j*5,120),(158-j*5,148+j*3)],vest)
    else:
        dough=shape(c,"57,131 65,113 81,96 107,92 157,91 194,92 219,96 240,111 242,135 206,148 95,146",BUN,.8,.15,.3)
        pleat(c,[(82,108),(110,119),(150,124),(200,120),(223,112)],dough)
        for y in (127,147):
            band=shape(c,[(56,y-8),(92,y-3),(160,y),(211,y-2),(246,y-9),(243,y+10),(203,y+17),(140,y+19),(67,y+12)],BAMBOO,.63,-.4,.4)
            for d in (3,13):
                pleat(c,[(60,y-8+d),(118,y+d),(186,y+d),(245,y-8+d)],band)
            for x in [105,113,188,196]:
                cord(c,[(x,y-1,1.6),(x+2,y+16,1.6)],BAMBOO,.8)
    return c


def arm(who,i):
    c=Cv(300,160)
    _,e,w,deg,back,fingers=rig.POSE[i]
    skin=SKIN[who]
    if i==0:
        cord(c,[(87,121,11),(74,136,16),(67,163,13)],skin,-.7)
    else:
        cord(c,[(87,121,11),(77,129,14),(*e,13)],skin,-1)
        m,z=c.tube([(*e,13),((e[0]+w[0])/2,(e[1]+w[1])/2,12),(*w,9)])
        rig.paw(c,*w,deg,fingers,back,arm=(m,z,-.4))
    return c


def hold(who,i):
    # 缸婆掂补缸的碎瓷，满姨护着湿泥，蒸姨端着一碗面。
    up=(0,0,0,4,8)[i]
    c=Cv(300,160,dy=-up)
    skin=SKIN[who]
    cord(c,[(211,128,11),(241,130,13),(266,144,14),(272,171,15)],skin,-1)
    if who=="gangpo":
        shape(c,"223,149! 212,120! 221,112! 220,101! 241,94! 250,109! 243,132! 239,145!",GLAZE,.63,.2,.5)
        c.line("217,115 229,112 236,100 246,102",HAIR[7],smooth=False)
        c.line("217,120 224,117 236,115 248,108",HAIR[4])
    elif who=="manyi":
        mud=shape(c,"179,171 184,136 205,121 238,119 256,134 258,167",BELLY,.6,-.8,.8)
        for j in range(3):
            pleat(c,[(187+j*6,127),(214+j*7,143),(239+j*4,157)],mud)
        cord(c,[(203,121,2),(218,140,2),(231,161,2)],CLAY,-1)
    else:
        shape(c,"193,119 220,116 268,118 264,136 248,151 221,152 201,138",GLAZE,.6)
        cord(c,[(193,118,3),(226,122,4),(267,118,3)],HAIR)
        for k in range(6):
            x=205+k*8
            cord(c,[(x,118,2),(x+3,111+k%3*2,2),(x+9,117,2)],BAMBOO,1)
        for x in (257,264):
            cord(c,[(239,118,1.5),(x,84,1.7)],CLAY,.7)
    for j in range(3):
        y=133+j*9-(4 if i==j+1 and i<3 else 0)
        cord(c,[(265,y+7,7),(251,y,6),(232+j*4,y+2,5)],skin,-.3)
    return c


def create(who):
    folder=OUT/who
    folder.mkdir(exist_ok=True)
    # 共用手势骨架、眼球和取物动作，分别给绒毛、鳞片和面皮配色。
    rig.SKN=SKIN[who]
    rig.HRN={"gangpo":HAIR,"manyi":BELLY,"zhengyi":BUN}[who]
    sheets = {
        "portrait_head": rig.grid([expressions(who,t) for t in rig.TILT]),
        "portrait_jaw": rig.grid([[jaw(who,i,t) for i in range(5)] for t in rig.TILT]),
        "portrait_body": rig.grid([[body(who,i) for i in range(3)]]),
        "portrait_arm": rig.grid([[arm(who,i) for i in range(16)]]),
        "portrait_basket": rig.grid([[hold(who,i) for i in range(5)]]),
        "portrait_eyes": rig.eyes(),
        "reach": rig.grid([[rig.reach(i) for i in range(6)]])
    }
    near,far=EYES[who]
    (folder/'位置.json').write_text(json.dumps(dict(eye_near=near,eye_far=far,neck=[157,116]))+'\n')
    for name,atlas in sheets.items():
        atlas.save(folder/(name+'.png'))
    print(who, "ready",flush=True)


if __name__=="__main__":
    for owner in sys.argv[1:] or list(EYES):
        create(owner)
