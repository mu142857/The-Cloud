"""拼玩家站在任意一处看到的一屏：新背景、镇子、房子、章鱼。一处.py 名字=px[,脚下y] … [--存 编号]
图存到草稿区 v_<名字>.png（4 倍）；加 --存 011 就把第一处另存一张 480×270 到 docs/一百遍/。"""
import sys
from 标杆看 import *
SC = Path('/private/tmp/claude-501/s/078176767025/scratchpad'); A = sys.argv[1:]; sv = A[A.index('--存') + 1] if '--存' in A else None; A = [a for a in A if '=' in a]
st = NEW(); LS = {n: layer(n) for n in (*SPEED, '脚边')}; IT = items()
for i, a in enumerate(A):
    nm, v = a.split('='); v = [float(t) for t in v.split(',')]; px = int(v[0]); y = v[1] if len(v) > 1 else float(ground(np.array([px + .5]))[0]); cx, cy = min(3660, max(-2060, px - FOOT[0])), min(510, int(round(y)) - FOOT[1])      # 镜头不出地图
    s = shot(st, px, LS, IT, False, cxy=(cx, cy)); o = Image.new('RGBA', (480, 270)); T.PI.person(o, 'octo', px - cx, y - cy, 0, False); s.alpha_composite(o); s = s.convert('RGB'); s.resize((1920, 1080), 0).save(SC / f'v_{nm}.png')
    if sv and i == 0: s.save(CLOUD / 'docs' / '一百遍' / f'{sv}_{nm}.png')
