"""说话和目送（12-25，动起来第 3 轮）：八位常说话的居民，各有各的习惯；说完她走开，看她两秒再干活。
从装着的那份拿全部格子，新的接在最后面，别的格子一个像素不动。
  python3 -B shuo.py 条 图.png 倍 [谁…] / 动 图.gif 倍 [谁…] / 脸 图.png [谁…] / 查 / 出      写到 正式/说话/<谁>/"""
import sys, json, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw
_V = sys.argv[:]; sys.argv = _V[:1]
import pai as PA; _b6 = PA.bake6
import liu as LI, dong as D, tou as T, mian as M, ju as J, piaoshui as PS, yu as YU_, shou as H; from scipy import ndimage as ndi
from kit import *; from formal import v, lm, rot
OUT = Path(__file__).resolve().parents[2]/'art/characters/_新设计/正式/说话'
W = dict(han='sand_potseller', chi='sand_clothseller', cui='sand_greens', tang='sand_candy', shen='sand_roper', yuan='sand_zhiyuan', gang='sand_counter', tuo='sand_porter')
BASE = dict(han=25, chi=34, cui=25, tang=36, shen=61, yuan=15, gang=18, tuo=34)      # 驼叔接在「平时动作」那版后头（第 24 趟一起装），所以从 34 起
U = lambda a, **k: {**a, **k}
SH0 = T.SHEN[0]; YU = M.YUAN[2]; TU = J.TUO[0]; TG = T.TANG[0]
sit3 = lambda **k: dict(near=H.NB, bit=12, **k)
P_ = dict(
 # 鼾叔：话说到一半眼皮就掉下来，嘴还在动，猛地一抬头，接着说
 han=[dict(head=(43.8, 29.4), hat=-.4, eyes='o', tilt=-3, mouth=1, breath=-.2, far=((46.4, 49), (54, 43.6))), dict(head=(44.8, 32.2), hat=.4, eyes='s', tilt=5, mouth=1, far=((46, 50), (53, 46))), dict(head=(44.6, 35.6), hat=1, eyes='-', tilt=13, mouth=1, breath=.4), dict(head=(43, 27.6), hat=-1, hop=1.4, eyes='O', tilt=-5, breath=-.7, far=((47, 47.6), (54, 43.4)))],
 # 尺叔：竖一根指头，一下一下点着数
 chi=[sit3(head=(40, 27), eyes='o', brow=1, feel=.5, chew=1, sg=((50.8, 46.4), 57.4, 37.4, -8, 1)), sit3(head=(40.8, 28.4), eyes='s', brow=0, feel=-.4, breath=.4, sg=((51.4, 47.6), 60.4, 41, 18, 2)), sit3(head=(39.6, 26.6), eyes='o', brow=1, feel=1, chew=2, sway=.4, breath=-.3, sg=((52, 45.6), 59, 34.4, -2, 3)), sit3(head=(41.4, 28), eyes='^', brow=1, feel=-.6, chew=1, breath=.2, sg=((51.6, 47), 61.4, 39, 24, 3))],
 # 脆哥：嘴里嚼着菜说话，拿啃了一半的菜叶一下一下点人
 cui=[dict(near=((41, 50.6), (51, 41.4)), head=(38.4, 34.6), lean=.2, mouth=1, eyes='o', leaf=.8), dict(near=((41.6, 51), (53.6, 46)), head=(40.2, 36.2), lean=.9, mouth=3, puff=.4, eyes='s', leaf=-.8), dict(near=((39, 51), (48.6, 47.4)), head=(37.2, 34.4), lean=-.6, mouth=1, puff=.25, eyes='^', leaf=1.2)],
 # 糖嫂：手里糖照拉，头歪过来歪过去，说完舔一下眼睛
 tang=[U(TG, head=(41.6, 27.4), tilt=-3, mouth=.9, lean=.3), U(TG, near=(43.4, 46.8), far=(54.4, 44), pull=1.2, head=(42.6, 28.4), tilt=11, mouth=.5, lean=.8, tail=.8), U(TG, near=(44, 47), far=(52.6, 45), pull=.9, yaw=1, side=1, head=(43.4, 28.6), tilt=30, lean=.7, tail=-.8, snout=2.2),
       U(T.TANG[26], head=(45, 28), tilt=1, lean=.4, near=(44.4, 47), far=(50.4, 46.2), tail=2.4)],
 # 绳姨：一只手攥着绳，腾出近手拍肩上那盘绳
 shen=[U(SH0, head=(43, 25), tilt=1, chew=1.6, rope=(53, 31), hands=((20, 36), (53, 38)), elbows=((21.6, 43.6), (49.6, 45.4))), U(SH0, head=(43.4, 27), tilt=12, dy=.6, sway=2, rope=(53, 32), hands=((28.4, 46), (53, 39.4)), elbows=((21.4, 43.6), (49.6, 46))), U(SH0, head=(41, 25.4), face=1, rope=(53, 32), hands=((28.4, 45.4), (53, 39)), elbows=((21.4, 43), (49.6, 45.8)))],
 # 小职员：一只手端着碗，一只手去扶眼镜
 yuan=[U(YU, mouth=1, tilt=-4, near=((32, 33), (37.4, 41.4), (46, 38.4))), U(YU, mouth=0, tilt=8, shut=1, near=((32, 33), (43, 37), (40, 24.6)), fg=(40.6, 21.4)), U(YU, mouth=1, tilt=-2, near=((32, 33), (43.4, 36.6), (40, 23.4)), fg=(40.8, 19.6)), U(YU, mouth=1, tilt=5, ln=.8, near=((32, 33), (41.6, 40), (47, 32.6)))],
 # 缸婆：一边说一边拿手拍缸沿
 gang=[dict(k=6, sh=0, el=(56.4, 54.4), h=(59, 41.8), eyes='o', head=-1, tilt=-.4, mo=1, so=(0, -1)), dict(k=6, sh=0, el=(55.6, 55.4), h=(51.2, 49), eyes='u', head=.8, tilt=.8, mo=0, so=(.4, .8)), dict(k=6, sh=0, el=(55.6, 55.4), h=(51.2, 49), eyes='o', head=0, tilt=1.4, mo=1)],
 # 驼叔：嚼一口说一句，说着说着伸长脖子看一眼天，赶紧缩回来
 tuo=[U(TU, head=(57.2, 24.6), tilt=-3, lip=2.2, shut=0), U(TU, head=(58, 28), tilt=9, lip=.1, puff=.7, shut=2, dy=.5, bask=(0, -.2, .4)), U(TU, head=(53.6, 20.4), tilt=-30, lip=.6, shut=0, dy=-.8, bask=(-.4, .3, -1.8)), U(TU, head=(55, 30), tilt=12, lip=.9, shut=0, dy=2, k=.8, bask=(0, -.6, 1.4), sway=.8), U(TU, head=(58.4, 24.6), tilt=1, lip=.2, shut=0, dy=-.3)])
# ── 第 4 轮八位
B0, D0, K0_, W0, C0, MO0 = T.BIAN[0], T.DIAN[0], {}, J.DUN[0], T.CONG[28], M.MO[0]; ZW = dict(near=((32, 38), (35.4, 47), (47, 43)), pen=(48, 42.6, -62, 11))
P_ |= dict(
 # 鞭叔：说着说着背上痒，尾巴梢绕过来挠两下，眼睛都眯上了
 bian=[U(B0, mouth=3.4, head=(43.6, 30), tilt=2, lean=.4, hands=.6), U(B0, mouth=1.4, head=(43.2, 31.8), tilt=11, dy=.5, hands=-.4, tail=((27, 54), (16.4, 53.6), (9.8, 45), (11, 33.6), (17, 24.6)), lash=((17, 24.6), (21, 18.6), (26.6, 21), (26.8, 31.6))),
       U(B0, mouth=0, head=(41.4, 32.4), tilt=14, dy=.8, lean=-.8, shut=1, hands=1, tail=((27, 54), (15.6, 52), (9, 42), (11, 31), (20, 27.4)), lash=((20, 27.4), (24.4, 26.2), (28.8, 28.6), (31.4, 34.4))), U(B0, mouth=1.2, head=(41, 31.4), tilt=8, dy=.4, lean=-1.2, shut=1, hands=1, tail=((27, 54), (15.6, 52), (9, 43), (10, 32.6), (18, 30.4)), lash=((18, 30.4), (22.4, 29.8), (26.4, 32.4), (28.4, 38)))],
 # 店嫂：说一半嫌碍事，从腮帮子里抠出一粒谷，说完又塞回去
 dian=[U(D0, mouth=1.4, chew=1, head=(37.6, 26.4), tilt=-3), U(D0, mouth=.4, chew=.2, head=(37, 27.8), tilt=5, dy=.5, sway=1), U(D0, near=(43.6, 35), far=(47, 48.6), chew=1.6, mouth=.6, shut=1, head=(36.4, 27.2), tilt=4, dy=.3), U(D0, near=(50.6, 39.6), far=(47, 48.6), chew=0, mouth=1.6, head=(38, 26.4), tilt=-4, lean=.6, seed=1)],
 # 满姨：只睁一条缝，嘴里含含糊糊，说完打个大哈欠
 man=[U(M.M0, shut=2, jaw=3.4, br=.4, tilt=-6), U(M.M0, shut=2, jaw=.4, br=.8, tilt=0, tail=1), U(M.M0, shut=1, jaw=7, br=1.6, tilt=-15, head=(53, 51), tail=2.6)],
 # 豆子：说到要紧的地方往杯子里一缩，只剩两只眼睛，看看左右再冒出来小声接着说
 dou=[dict(mouth=1.4, h=(48.4, 47), sh=0, st=.6), dict(mouth=.5, h=(51.6, 44.4), sh=0, eyes='u', lean=1, dy=.4), dict(st=-5.6, h=(47.6, 46), sh=0, eyes='o', curl=2.4, dy=.8), dict(st=-4.8, h=(47.6, 46), sh=0, eyes='u', curl=1, dy=.8, lean=-1)],
 # 墩子：说干了，举起瓢来灌一口
 dun=[U(W0, mouth=2, head=(41.6, 33), tilt=-3, tail=(1, .6)), U(W0, mouth=.6, head=(41, 35), tilt=6, dy=.6, puff=.6, sway=.5), U(W0, shut=1, mouth=1.6, head=(39.4, 34), tilt=-15, lean=-.8, puff=.8, hands=((43.4, 48), (46.6, 45)), elbows=((35.6, 51), (46.6, 51)), gour=(-42, 1), full=1, tail=(3, 2)), U(W0, shut=1, mouth=0, head=(40.6, 34), tilt=2, puff=2, hands=((46.4, 47.6), (50.4, 46.6)), gour=(-2, 1), tail=(0, 0), sway=-.5), U(W0, head=(40.6, 33), tilt=-1, lean=-.7, tail=(6, 3), sway=.8)],
 # 阿瓢：瓢在盆里打着圈搅，两只耳朵轮着往后转，听哪只罐子满了
 pia=[dict(hand=(48, 39.6), mouth=1.8, head=(46.4, 18.4), t=10, ear=(-52, 4), ripple=1), dict(hand=(49.6, 40), mouth=.5, head=(46.6, 19.6), t=20, ear=(6, 26), lad=74, ripple=4, br=.6), dict(hand=(46.6, 39.4), el=(42, 42), mouth=1.2, head=(46, 18.8), t=13, ear=(-30, -20), lad=58, ripple=2, tail=1.6), dict(hand=(48, 39.6), head=(45.6, 17.6), t=-2, ear=(-54, 6), tail=1.4)],
 # 葱爷：说急了自己辣自己，抹眼泪
 cong=[U(C0, mouth=2, shut=0, up=.6, brow=.6, sway=2), U(C0, mouth=2, shut=2, up=1.4, brow=-.6, perk=.5, sway=-4, lean=C0['lean']+3), U(C0, mouth=0, shut=1, up=0, brow=-1, sway=6, hands=((30.4, 37.6), C0['hands'][1]), elbows=((23.4, 46.4), C0['elbows'][1])), U(C0, mouth=2, shut=1, up=.4, brow=-.8, sway=9, hands=((27, 36.6), C0['hands'][1]), elbows=((21, 45.4), C0['elbows'][1]))],
 # 墨哥：她说的话顺手记一笔，写两个字抬眼看看她
 mo=[U(ZW, mouth=1.6, head=(40.4, 27.4), tilt=2, puff=.4), U(ZW, mouth=.4, head=(40, 28.4), tilt=9, shut=2, near=((32, 38), (36.4, 46.4), (52, 39.6)), pen=(53, 39, -70, 11)), U(ZW, mouth=0, head=(41, 29.4), tilt=17, near=((32, 38), (35.8, 47), (50, 43)), pen=(51, 42.6, -58, 11), long=2)])
W |= dict(bian='sand_bianshu', dian='sand_diansao', man='sand_manyi', dou='sand_kid', dun='sand_dunzi', cong='sand_cong', mo='sand_scribe'); BASE |= dict(bian=32, dian=22, man=14, dou=13, dun=11, cong=44, mo=26)
# 一拍一格。b 起头的是新格子，整数是原来就有的
TALK = dict(
 han=['b0', 'b0', 8, 'b0', 'b0', 8, 'b0', 'b1', 'b1', 'b1', 3, 'b2', 'b2', 3, 3, 1, 1, 1, 'b3', 'b3', 'b3', 8, 'b0', 'b0', 8, 'b0', 8, 8],
 chi=[8, 9, 10, 'b0', 'b0', 'b0', 'b1', 'b1', 'b1', 'b2', 'b2', 'b2', 'b3', 'b3', 'b2', 'b2', 'b3', 'b3', 'b3', 'b1', 'b1', 'b0', 'b0', 10, 9, 8],
 cui=['b0', 'b0', 'b1', 'b1', 'b0', 'b0', 'b1', 'b1', 2, 3, 2, 3, 'b2', 'b2', 'b0', 'b0', 'b1', 'b1', 'b1', 'b0', 'b2', 'b2', 2, 3, 2, 0],
 tang=['b0', 'b0', 'b1', 'b1', 'b0', 'b1', 'b1', 0, 'b2', 'b2', 'b2', 'b2', 'b2', 0, 'b0', 'b1', 'b1', 'b0', 'b0', 0, 0, 8, 9, 9, 8, 0],
 shen=['b0', 'b0', 'b1', 'b1', 'b0', 'b1', 'b1', 'b2', 'b2', 'b2', 'b2', 'b2', 'b0', 'b0', 'b1', 'b1', 'b1', 'b0', 'b1', 'b1', 2, 0, 0, 0],
 yuan=['b0', 'b0', 2, 'b0', 'b0', 2, 'b3', 'b1', 'b1', 'b1', 'b2', 'b2', 'b2', 'b3', 2, 'b0', 'b0', 2, 'b0', 4, 4, 4, 'b0', 'b0', 2, 2],
 gang=['b0', 'b0', 'b1', 'b1', 'b2', 'b0', 'b1', 'b1', 'b2', 'b2', 'b2', 'b0', 'b1', 'b2', 'b0', 'b1', 'b1', 'b2', 'b2', 'b2', 'b1', 'b1', 3, 0],
 tuo=['b0', 'b0', 'b1', 'b0', 'b0', 'b1', 'b1', 'b0', 'b1', 'b2', 'b2', 'b2', 'b2', 'b2', 'b2', 'b3', 'b3', 'b3', 'b0', 'b0', 'b1', 'b0', 'b1', 'b1', 0, 0],
 **{k: [int(z) if z.isdigit() else z for z in q.split()] for k, q in dict(
  bian='b0 b0 b1 b1 b0 b1 b0 b0 b1 b2 b2 b3 b3 b2 b2 b3 b3 b0 b0 b1 b1 b0 b1 1 0 0', dian='b0 b0 b1 b0 b0 b1 b1 b2 b2 b2 b3 b3 b3 b1 b3 b3 b3 b2 b2 b2 1 1 0 1 1 0', man='b0 b0 b1 b1 b0 b1 b0 b0 b1 b1 12 12 b2 b2 b2 b2 b2 b2 b1 b1 12 12 13 0',
  dou='b0 b0 0 b0 b0 b1 b1 b2 b2 b2 b3 b3 b3 b2 b2 b1 b1 0 b1 b1 b0 b0 0 1 0', dun='b0 b0 b1 b0 b0 b1 b1 b0 b1 b2 b2 b2 b2 b2 b3 b3 b3 b3 b0 b0 b1 b1 b0 b1 0 0', pia='b11 b11 b12 b12 b13 b13 b12 b11 b11 b12 b12 b13 b13 b11 b12 b12 b13 b11 b11 b12 b12 b13 b13 0 2 0',
  cong='b0 b0 b1 b1 b0 b1 b1 b0 b1 b2 b2 b3 b3 b2 b2 b3 b3 29 29 b0 b0 b1 b0 31 30 30', mo='b0 b0 b1 b1 b0 b1 b2 b2 1 1 2 b2 b1 b1 b1 b0 b0 b1 b2 b2 1 1 3 3 4 0').items()})
GAZE = dict(han=[8]*9+[11, 11, 3, 3, 3, 1, 1, 1, 2, 2, 1], chi=[0]*4+[2]*2+[0]*14, cui=[0]*14+[2, 3, 2, 3, 2, 0], tang=[26]*6+['b3']*6+[0, 8, 9, 9, 8, 0, 0, 0], shen=[9]*6+['b5']*7+[9]*4+[1, 1, 0], yuan=[2]*8+[3, 3]+[2]*10, gang=[4]*9+[5, 5]+[4]*5+[7, 7, 4, 4], tuo=['b4']*9+[1, 1]+['b4']*7+[0, 0],
 bian=[0]*5+[1]*6+[0]*3+[3]*2+[0]*4, dian=[0]*6+[1]*4+[2]+[0]*5+[1]*3+[0], man=[12]*6+['b1']*5+[12]*5+[13]*2+[0]*2, dou=[0]*6+[1]*4+[0]*4+[1]*3+[0]*3, dun=[0]*5+['b4']*3+[0]*6+[1]*3+[0]*3, pia=['b14']*7+[19]*3+[20]+['b14']*5+[2]*2+[0]*2, cong=[28]*7+[31]*4+[28]*5+[29]+[30]*3, mo=['b1']*6+[4]+[3]*7+['b1']*3+[0]*3)
SAY = dict(bian='说着说着背上痒，尾巴梢绕过来挠两下，眯着眼', dian='从腮帮子里抠出一粒谷捏着说，说完塞回去接着嚼', man='只睁一条缝，嘴里含含糊糊，说完打个大哈欠', dou='说到要紧的地方缩进杯子里，只露两只眼睛，再冒出来小声接着说', dun='说干了，举起瓢灌一口，抹抹嘴接着说', pia='瓢在盆里打着圈搅，两只耳朵轮着往后转', cong='说急了自己辣自己，抬手抹眼泪。桥放下以后坐在小凳上用', mo='她说的话顺手记一笔，写两个字抬眼看看她', han='说到一半打个盹，猛一抬头接着说', chi='先叠好布，掰着指头数：一根、两根、三根，数一根点一下头', cui='嘴里嚼着，拿菜叶子一下一下点人', tang='手里糖照拉，头歪过来歪过去，说完舔一下眼睛', shen='一只手攥着井绳，近手拍肩上那盘绳，扭过脸来盯一眼。只在井口用', yuan='扶两回眼镜，说到一半回头瞟一眼', gang='一边说一边拍缸沿', tuo='嚼一口说一句，说着伸长脖子看一眼天，赶紧缩回来')
def poke(q):
    """小职员那根食指：从手背上伸出来，顶在眼镜框底下"""
    s = S(80, 68); (x, y), (a, b) = q['near'][2], q['fg']; C = M.MEE[:3]; z = f'{x+.4},{y-.4},1.7 {(x+a)/2+.9},{(y+b)/2},1.3 {a},{b},1.1'
    s.fill(s.limb(' '.join(f'{float(p.split(",")[0])+1},{float(p.split(",")[1])+.4},{float(p.split(",")[2])+.2}' for p in z.split())), M.MASK[0]); lm(s, f'{x-.4},{y+.6},2.2 {x+1.4},{y+.2},2', C, 2); lm(s, z, C, 2); s.line(s.a, f'{x-1.4},{y-1} {x+.4},{y-1.6} {x+1.8},{y-1.2}', M.MEE[5]); return s
# ── 别的对话要的格子：淘叔、绳姨、郎中抬头看一眼（sand-things），阿瓢不带盆的几格（sand-lift）
TS, SS = T.TAO[16], T.SHEN[10]; Q0 = dict(pan=0, rub=1)
LOOK = dict(
 tao=[U(TS, head=(42.4, 30.6), tilt=2, eyes='O', ears=(4, 18)), U(TS, head=(38.6, 31), tilt=4, eyes='O', ears=(4, 18), turn=1)],
 shen=[U(SS, head=(43, 21.4), tilt=-4), U(SS, head=(37.4, 22), tilt=0, face=-1), U(T.SHEN[9], dy=1.2, head=(42.2, 26.4), tilt=-3, sway=2.4)],
 hea=[dict(lie=1, br=1, shut=0, t=-6, hx=20.4, hy=47.6, crest=2), dict(lie=1, br=1, shut=0, t=-30, hx=21, hy=50.6, back=1, crest=0)],
 pia=[dict(Q0, hop=1, a=30, hip=3, head=(50, 25), t=20, hand=(49, 44.6), el=(43.4, 47.6), far=(51.6, 45), ear=(-24, -18), tail=0, sag=(.6, 1)),
      dict(Q0, hop=2, a=8, hip=-5, head=(44.8, 15.8), t=4, hand=(47.4, 33), el=(41, 36), far=(49.6, 32), ear=(-34, -24), tail=5, bag=-2, drop=2.6, sag=(-1.6, 4)),      # 往上蹦：水袋和腰包慢半拍，往后往下坠
      dict(Q0, hop=1, a=36, hip=3.6, head=(53, 27.6), t=30, hand=(50.6, 47), el=(45, 49), far=(54, 47), ear=(18, 10), tail=1.6, shut=1, bag=3, drop=-1.4, sag=(-.8, 3.4))]      # 落地：水袋往下一墩，腰包甩到前头
   + [U(PS.APIAO[k], pan=0, fat=1, **q) for k, q in ((11, dict(hand=(54.6, 45), el=(46.4, 46.4), far=(57, 45.6))), (12, dict(hand=(57, 49), el=(49.6, 49), far=(60, 49.6))), (13, dict(hand=(57, 49), el=(49.6, 49), far=(60, 49.6))), (14, dict(hand=(57, 49.6), el=(49.6, 49.6), far=(60, 50))),
      (15, dict(hand=(52, 40.4), el=(45, 45.6), far=(43.6, 43))), (16, dict(hand=(57.4, 45.4), el=(48.4, 48.4), far=(43.6, 43))), (17, dict(hand=(54, 43.6), el=(46.6, 47.2), far=(43.6, 43))), (18, dict(hand=(54, 44), el=(46.6, 47.2), far=(43.6, 43))))])
# ── 第 4 轮补：名单和 sand-design 对过以后换进来的四位，加鞭叔站着的一套（早上招呼她的时候他是站着的）
import formal as FO
BS, LS, TT = T.BIAN[12], LI._S, T.TAO[24]; LQ = dict(LS, near=(42, 46, 0), far=(46, 46.6, 0)); D9 = LI.DONG[9]; UB = ((27.6, 51), (18.6, 52), (11.6, 46.6), (8.4, 39.4), (8.6, 33.6))
P_['bian'] += [U(BS, mouth=3.4, head=(44.6, 28.8), tilt=3, lean=.4, hands=.6), U(BS, mouth=1.4, head=(44, 30.2), tilt=10, dy=.4, hands=-.4),
    U(BS, mouth=3, head=(44.4, 29), tilt=2, lean=.8, tail=((27.6, 51), (20.4, 50.8), (14, 47), (9.4, 42)), lash=((9.4, 42), (6.6, 39), (3.4, 38.6), (1.4, 40.4))), U(BS, mouth=1.2, head=(44.2, 30), tilt=8, dy=.3, lean=.4, tail=((27.6, 51), (20, 51.6), (13, 48.6), (8.6, 43.4)), lash=((8.6, 43.4), (6, 41.6), (3.6, 42.6), (2, 45))),
    U(BS, mouth=3, head=(44.6, 28.8), tilt=3, lean=.6, point=(52, 44.6)), U(BS, mouth=1.2, head=(44.2, 30), tilt=9, dy=.3, lean=.6, point=(53.4, 46)), U(BS, dy=1, lean=-1, head=(42.6, 30.6), tilt=6, ear=1.6, tail=tuple((x-.8*i, y+.7*i) for i, (x, y) in enumerate(T.UPT)), lash=tuple((x-2.6, y+2) for x, y in T.UPL))]
P_ |= dict(
 # 咚伯：自己听不见，就当人人都听不见，仰着头喊；喊完把折着的耳朵扶起来等你回话
 dong=[dict(mouth=2.6, head=(39.6, 25.8), t=-9, ear=-10, perk=.7, br=.8, brow=.8, dy=-.4), dict(mouth=.8, head=(39.4, 27.6), t=7, ear=4, perk=.1), U(D9, mouth=1.6), dict(dy=.8, lean=-1, head=(38, 27.8), t=2, ear=8)],
 # 小渠：袖子太长，说到「吼」就拿袖子捂住两只耳朵，再放下来笑
 qu=[dict(mouth=1.6, head=(38, 38.4), t=2, near=(42, 50, 0), ear=6, tail=2), dict(mouth=.6, head=(37.4, 39.4), t=12, near=(39, 56, 0), ear=-2), dict(squat=2, head=(37.6, 39.6), t=14, wide=1, mouth=1.4, ear=-46, hip=1, near=(34.6, 37, 0), far=(44.6, 36, 0), tail=4), dict(head=(37.6, 39), t=-6, shut=1, mouth=1, near=(40, 54, 0), ear=8, tail=3), dict(head=(37, 39.6), t=8, lean=-.6, dy=.4, ear=-16, tail=3),
     U(LQ, mouth=1.6, head=(37.8, 32.4), t=2, near=(43.6, 43, 0), ear=6, sw=1.4, tail=2), U(LQ, mouth=.6, head=(37.2, 33.4), t=12, ear=-2, sw=-1.4), U(LQ, head=(37.4, 33.8), t=14, wide=1, mouth=1.4, ear=-46, hip=1, near=(34.4, 31, 0), far=(44.4, 30, 0), sw=.4, tail=4), U(LQ, head=(37.4, 33), t=-6, shut=1, mouth=1, ear=8, sw=-1, tail=3), U(LQ, head=(37, 33.4), t=8, ear=-16, sw=1.6, tail=3)],
 # 淘叔：说完话两只手搭在杆头上，下巴往手上一搁，看水
 tao=[U(TT, mouth=2.6, head=(40.6, 29.4), tilt=-12, eyes='o', ears=(-12, 2)), U(TT, mouth=1.6, head=(41.4, 30.6), tilt=0, eyes='o', ears=(-8, 8), dip=.4), dict(head=(43.6, 27), tilt=3, lean=1.6, eyes='-', pole=(57, 38, 90), hands=(-3.4, -5.4), ears=(-16, 0), tail=1), dict(head=(43.6, 26), tilt=-1, lean=1.6, eyes='o', pole=(57, 38, 90), hands=(-3.4, -5.4), ears=(-10, 10), mouth=1.8, lamp=2, tail=1.6)],
 # 蒸姨：说一句鼓起来一下，说完慢慢塌下去，脸往一边坠，拿手托回去
 zy=[dict(h=(55, 36), mouth=1.8, puff=1.8), dict(h=(55, 37.4), mouth=.4, puff=.2, sway=.4, eyes='s'), dict(h=(55, 38.6), puff=-1.8, sway=-1.4, eyes='-', pat=(20, 28.6)), dict(h=(55, 37), puff=.6, sway=.6, eyes='^', pat=(21, 25), mouth=.4), dict(h=(56, 37.4), puff=-.6, sway=1.8, eyes='s')])
W |= dict(dong='sand_drummer', qu='sand_canalkid', zy='sand_zhengyi'); BASE |= dict(dong=57, qu=32, zy=14)
g_ = lambda **k: {a: [int(z) if z.isdigit() else z for z in q.split()] for a, q in k.items()}
TALK |= g_(dong='b0 b0 b0 b1 b0 b0 b1 b1 b0 b0 b1 b2 b2 b2 9 9 10 10 b2 b2 b0 b0 b1 b1 0 0', qu='b0 b0 b1 b1 b0 b1 b2 b2 b2 b2 b2 b1 b0 b0 b1 b0 b3 b3 b3 b1 b0 b1 0 0',
 tao='24 b2 b2 b3 b3 b2 b2 b3 b2 b3 b3 0 b4 b4 b4 b5 b5 b4 b4 b4 b5 b5 b4 b4 0 0', zy='b0 b0 b1 b1 b0 b0 b1 b2 b2 b2 b3 b3 b0 b0 b1 b0 b0 b1 b2 b2 b2 b3 b3 b1 0 0')
GAZE |= g_(dong='0 0 0 0 0 b3 b3 b3 b3 2 b3 b3 0 0 0 1 1 1 0 0', qu='0 0 0 0 b4 b4 b4 b4 4 0 0 0 1 1 1 1 0 0 0 0', tao='0 0 0 1 1 1 1 2 2 0 0 0 3 1 1 1 0 0 0 0', zy='0 0 0 0 b4 b4 b4 b4 b4 0 0 0 2 2 3 3 0 0 0 0')
SAY |= dict(dong='自己听不见就当人人都听不见，仰着头喊；喊完把折着的耳朵扶起来等她回话', qu='说到吼，拿长袖子捂住两只耳朵，再放下来笑', tao='抬头说完，两只手搭在杆头上，下巴搁上去看水', zy='说一句鼓起来一下，说完慢慢塌下去，脸往一边坠，拿手托回去')
# 平时的底子不是 idle 的，名字后头加底子的名字：talk_stand、talk_sit
ALSO = {'bian': dict(talk_stand=('b4 b4 b5 b4 b4 b5 b6 b6 b6 b7 b7 b6 b6 b7 b7 b6 b6 b5 b4 b4 b5 b5 12 12', '早上站着招呼她：脸朝着她，尾巴往身后甩出去，指身后。集市在东边，他脸朝西的时候放这段'),
                     talk_stand_front=('b4 b4 b5 b4 b4 b5 b8 b8 b8 b9 b9 b8 b8 b9 b9 b8 b8 b5 b4 b4 b5 b5 12 12', '同上，手往前指。他脸朝东的时候放这段'), gaze_stand=('12 12 12 12 12 b10 b10 b10 b10 b10 13 b10 b10 12 12 12 12 13 12 12', '站着目送')),
        'qu': dict(talk_sit=('b5 b5 b6 b6 b5 b6 b7 b7 b7 b7 b7 b6 b5 b5 b6 b5 b8 b8 b8 b6 b5 b6 b9 b9', '坐着说，糖吃完了才放'), gaze_sit=('b9 b9 b9 b6 b6 b9 b9 b9 b9 b6 b6 b6 b9 b9 b9 b9 b6 b6 b9 b9', '坐着目送，手里没有碗'))}
W |= dict(tao='sand_dredger', hea='sand_healer', pia='sand_apiao'); BASE |= dict(tao=26, hea=18, pia=23)
MOREA = dict(tao=dict(sit_look_front=(['b0'], '坐着吃饭，抬头朝前看一眼'), sit_look_back=(['b1'], '坐着吃饭，扭头朝身后看一眼')), shen=dict(sit_look_front=(['b3'], '坐着吃饭，抬头朝前看一眼'), sit_look_back=(['b4'], '坐着吃饭，扭头朝身后看一眼')), hea=dict(lie_look_front=(['b0'], '躺着，撑起脖子朝脚那头看'), lie_look_back=(['b1'], '躺着，头歪到枕头外头那边看')),
 pia=dict(hop=(['b0', 'b1', 'b2'], '蹲一下，蹦起来，落地蹲一下。三格脚底都画在 63，高低由代码挪。没有盆，手里没有瓢'), peer=(['b3', 'b4', 'b4', 'b5', 'b5', 'b5', 'b6', 'b6', 'b6', 'b5', 'b4', 'b3'], '弯腰往罐口里瞧，同 bend，没有盆。1.2 秒'), tap=(['b7', 'b7', 'b8', 'b7', 'b8', 'b7']+['b9']*5+['b10', 'b10', 'b7'], '敲两下，竖起耳朵听，同 knock，没有盆。响声在 0.2 和 0.4 秒')))
def cells(n):
    if n == 'pia': return [tuple(T.bake(PS.apiao(q))) for q in LOOK[n]+P_[n]]
    if n == 'hea': return [tuple(T.bake(YU_.hea(q))) for q in LOOK[n]]
    if n == 'tao': return [tuple(T.bake(T.tao(q))) for q in LOOK[n]+P_[n]]
    return talkers(n)+([tuple(T.bake(T.shen(q))) for q in LOOK[n]] if n in LOOK else [])
def talkers(n):
    if n in ('han', 'chi', 'cui'):
        old = H.P_[n]; H.P_[n] = P_[n]; o = H.seat(n); H.P_[n] = old; return o
    if n == 'gang':
        A = [np.array(PA.gang(q).im()) for q in P_[n]]; return [(a, PA.lit(a, -1)) for a in A]
    if n == 'yuan': return [tuple(T.bake(M.yuan({k: z for k, z in q.items() if k != 'fg'})+([poke(q)] if q.get('fg') else []))) for q in P_[n]]
    if n == 'dou': A = [np.array(PA.dou(q).im()) for q in P_[n]]; return [(a, PA.lit(a, 1)) for a in A]
    if n == 'zy': A = [np.array(FO.zhengyi(q).im()) for q in P_[n]]; return [(a, FO.lit(a, 1)) for a in A]
    if n == 'dun': return [tuple(q) for q in J.bakes(J.dunhe, P_[n])]
    f = dict(tang=T.gek, shen=T.shen, yuan=M.yuan, tuo=J.tuo, bian=T.bian, dian=T.dian, man=M.man, cong=T.cong, mo=M.mo, dong=LI.dong, qu=LI.qu)[n]; return [tuple(T.bake(f(q))) for q in P_[n]]
REDO = dict(dong=(9, 10))          # 装着的旧格里要一起换掉的：咚伯扶耳朵那两格，补上别在后腰的槌子
def load_(w):
    """驼叔的底子是「平时动作」那版；别人还是装着的"""
    d = OUT.parent/'平时动作'
    if w != 'sand_porter' or not (d/w/f'{w}.json').exists(): return D.load(w)
    o = D.P[:]; D.P[:] = [d]+o
    try: return D.load(w)
    finally: D.P[:] = o
def new(n):
    """回来 (装着的 json 接好的, 全部格子 [(素, 带光)], 有没有素的那张, 从第几格起是新的)"""
    w = W[n]; j, C = load_(w); C = [np.array(q) for q in C][:BASE[n]]; f = D.P[0]/w/f'{w}_素.png'; raw = C
    if f.exists(): im = Image.open(f).convert('RGBA'); c = j['cols']; raw = [np.array(im.crop((k % c*80, k//c*68, k % c*80+80, k//c*68+68))) for k in range(BASE[n])]
    for k in REDO.get(n, ()): raw[k], C[k] = T.bake(LI.dong2(LI.DONG[k]))
    b = len(C); L = list(zip(raw, C))+cells(n); A = j['anims']; g = lambda q: [b+int(k[1:]) if str(k)[0] == 'b' else int(k) for k in q]
    for k, (z_, t) in MOREA.get(n, {}).items(): A[k] = dict(frames=g(z_), loop=False, note=t)
    for k, (q, t) in ALSO.get(n, {}).items(): A[k] = dict(frames=g([z if z[0] == 'b' else int(z) for z in q.split()]), loop=False, note=t)
    if n == 'cong': j['rope'] = j['rope'][:b]+['5_留下的']*len(P_[n])      # 新格子都坐在小凳上，绳已经留在柱子上
    if n == 'pia': PS.HOLD.clear(); [PS.apiao(q) for q in LOOK[n]+P_[n]]; j['handle'] = j['handle'][:b]+[list(q) for q in PS.HOLD]
    if n in TALK: A['talk'] = dict(frames=g(TALK[n]), loop=False, note=f'跟她说话的时候：{SAY[n]}。脸朝着她放')
    if n in TALK: A['gaze'] = dict(frames=g(GAZE[n]), loop=False, note='话说完她走开：看着她两秒，再接着干活。脸朝着她放')
    j['count'] = len(L); [j.__setitem__(k, (j[k][:b]+[z]*len(L))[:len(L)]) for k, z in (('eyes', None), ('look', 0)) if k in j]
    if 'tops' in j: j['tops'] = [int(np.where(q[1][..., 3].any(1))[0][0]) for q in L]
    return w, j, L, f.exists(), b
def check(n):
    w, j, L, _, b = new(n); bad = 0; assert all((np.array(a) == q[1]).all() for i, (a, q) in enumerate(zip(load_(w)[1], L)) if i not in REDO.get(n, ()))
    for i in range(b, len(L)):
        a, q = L[i]; m = q[..., 3] > 0; ys, xs = np.where(m); r = []; lab, c = ndi.label(m, np.ones((3, 3))); z = sorted(int(k) for k in ndi.sum(m, lab, range(1, c+1)))[:-1]
        if set(np.unique(q[..., 3]))-{0, 255}: r.append('半透明')
        if ys.min() < 1 or xs.min() < 1 or xs.max() > 78: r.append(f'碰边 {xs.min()} {xs.max()} {ys.min()}')
        if ys.max() != (62 if n == 'qu' and i-b > 4 else 63): r.append(f'脚底 {ys.max()}')
        if z: r.append(f'碎块 {z}')
        if ((a[..., 3] > 0) != m).any(): r.append('素的和带光的轮廓不一样')
        if r: print(w, i, r); bad += 1
    print(w, b, '→', len(L), '格', '毛病', bad); return bad
def out(n):
    w, j, L, two, b = new(n); d = (OUT.parent/'手势' if n == 'pia' else OUT)/w; d.mkdir(parents=True, exist_ok=True); c = j['cols']
    for k, x in ((1, ''), (0, '_素'))[:1+two]: o = Image.new('RGBA', (c*80, 68*-(-len(L)//c))); [o.paste(Image.fromarray(q[k]), (i % c*80, i//c*68)) for i, q in enumerate(L)]; o.save(d/f'{w}{x}.png')
    json.dump(j, open(d/f'{w}.json', 'w'), ensure_ascii=False, indent=1); print(w, len(L))
    if n == 'tao':                                          # 没塞布的那一套，格子和原来那张一模一样，新格子也要有
        g = Image.open(OUT.parents[5]/'cloud_steam/art/patrol'/w/f'{w}_没塞布.png').convert('RGBA'); o = Image.new('RGBA', (c*80, 68*-(-len(L)//c))); o.paste(g, (0, 0)); T.PLUGS = False
        for i, q in enumerate(cells(n)): o.paste(Image.fromarray(q[1]), ((b+i) % c*80, (b+i)//c*68))
        T.PLUGS = True; o.save(d/f'{w}_没塞布.png')
    if n == 'pia':                                          # 盆单独一张，瓢搁在里头；位置和格子里一样
        q = PS.APIAO[12]; P, E = PS.apiao(q), PS.apiao(U(q, pan=0)); k = [i for i, (x, y) in enumerate(zip(P, E)) if (x.a != y.a).any()]; assert len(k) == 1, k
        for z, x in zip(T.bake([P[k[0]]]), ('_素', '')): Image.fromarray(z).save(d/f'盆{x}.png')
if __name__ == '__main__':
    N = _V[4 if _V[1] in ('条', '动') else 3 if _V[1] == '脸' else 2:] or list(TALK)
    if _V[1] in ('查', '出'): b = sum(check(n) for n in N); assert not b
    if _V[1] == '出': [out(n) for n in N]
    if _V[1] == '条':                                       # 一位一行：原来站着的那格，再是说话用到的格子，按先后
        z = int(_V[3]); o = Image.new('RGB', (9*76*z, 66*z*len(N)), D.BG); d = ImageDraw.Draw(o)
        for r, n in enumerate(N):
            w, j, L, _, b = new(n); f = j['anims']['talk']['frames']
            for i, k in enumerate(([0]+sorted(set(f), key=f.index))[:9]): c = Image.fromarray(L[k][1]).crop((3, 0, 79, 65)).resize((76*z, 65*z), 0); o.paste(c, (i*76*z, r*66*z), c); d.text((i*76*z+4, r*66*z+2), f'{D.name(w, j)} {k}{"新" if k >= b else ""}', font=D.F, fill='#2a1a14')
        o.save(_V[2])
    if _V[1] == '脸':                                       # 只看头和手，放 8 倍
        o = Image.new('RGB', (4*54*8, 44*8*len(N)), D.BG)
        for r, n in enumerate(N):
            w, j, L, _, b = new(n)
            for i, q in enumerate(L[b+(11 if n == 'pia' else 0):][:4]): x0, y0 = dict(gang=(16, 14), tuo=(26, 4), yuan=(20, 4), shen=(22, 10), tang=(18, 14), bian=(12, 14), dian=(20, 12), man=(26, 20), dou=(12, 16), dun=(18, 20), pia=(24, 0), cong=(4, 18), mo=(26, 14)).get(n, (24, 16)); c = Image.fromarray(q[1]).crop((x0, y0, x0+54, y0+44)).resize((54*8, 44*8), 0); o.paste(c, (i*54*8, r*44*8), c)
        o.save(_V[2])
    if _V[1] == '动':
        Q = [new(n) for n in N]; [q[1]['anims'].__setitem__('both', dict(frames=[0]*6+q[1]['anims']['talk']['frames']+q[1]['anims']['gaze']['frames']+[0]*6)) for q in Q]; D.gif(_V[2], int(_V[3]), [(D.name(q[0], q[1]), q[1], [Image.fromarray(c[1]) for c in q[2]]) for q in Q], 'both', n=60)
