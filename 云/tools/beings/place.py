"""把借壳居民放进新画面里他们真正站的地方看（不开 Godot）。
  python3 -B place.py 输出文件夹            四个人各一屏，左旧右新，再加傍晚
背景照 cloud_steam 里接好的图拼（town_map.py 屏 --newlook，只读），镜头用 docs/砂岩星球/打磨/镜头.json。
人身上的光照 cloud_steam/scripts/sun_body.gdshader 一句一句搬过来，参数读 data/sun.json，影子图读 art/sun/；脚下的扁影子照 sun_puddle.gdshader。
这几个人站的块全填好了太阳光，所以游戏里用的是「_素」那张。"""
import sys, json, types; sys.dont_write_bytecode = True
from pathlib import Path; import numpy as np; from PIL import Image as I, ImageDraw, ImageFont
云 = Path(__file__).resolve().parents[2]; 游 = 云.parent / 'cloud_steam'; 正 = 云 / 'art/characters/_新设计/正式'
J = lambda f: json.loads(Path(f).read_text())
SUN = J(游 / 'data/sun.json'); MAP = J(游 / 'data/sun/taowa.json'); SHEET = J(游 / 'art/sun/sheets.json'); SKY = J(游 / 'data/sky.json')
BLOCK = {'sand_huaishu': (0, 0), 'sand_yaopo': (1440, -270)}
M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
def to_lab(c): l = np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); return np.cbrt(np.maximum(l @ M1.T, 0)) @ M2.T
def to_rgb(z): q = z @ np.linalg.inv(M2).T; c = np.clip(q**3 @ np.linalg.inv(M1).T, 0, 1); return np.where(c <= .0031308, 12.92*c, 1.055*np.maximum(c, 1e-9)**(1/2.4)-.055)
def tone(z, k): o = z.copy(); L = z[..., 0]; o[..., 0] = np.where(L > .8, L*k[2], np.clip(L*k[0]+k[1], 0, .93)); o[..., 1:] = z[..., 1:]*k[3]+np.array(k[4:6]); return o
def smooth(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def sun_at(cam, night):
    """scripts/sky.gd 的 sun：太阳在角色那一层的哪儿（槐树下坐标）"""
    s = next(q for q in SKY['走法']['地上']['段'] if cam[0] < q['到']); v = SKY['图']['天']['速']; r = lambda x: np.floor(abs(x)+.5)*np.sign(x)
    return np.array([cam[0]+s['日'][0]-r((cam[0]-s['起'])*v[0]), cam[1]+s['日'][1]+r(SKY['傍晚下移']*night)-r((cam[1]-181)*v[1])])
class Mask:
    def __init__(s, block): s.box = MAP['块'][block]['框']; s.a = np.array(I.open(游 / f'art/sun/taowa_{block}.png').convert('RGB'))/255.
    def __call__(s, x, y): X = np.clip(np.floor(x-s.box[0]).astype(int), 0, s.box[2]-1); Y = np.clip(np.floor(y-s.box[1]).astype(int), 0, s.box[3]-1); return s.a[Y, X]
def shine(q, x, y, flip, cam, block, night=0., room=None, kind='人'):
    """q = 一格「素」图（RGBA，朝右）；x, y = 脚底点（地面那一行）的槐树下坐标。返回照好光的一格（已经翻好）"""
    T = SUN['时段']['evening' if night else 'noon']; K = SUN['种类'][kind]; m = Mask(block); h, w = q.shape[:2]; fx, fy = K['中'][0], K['脚']
    a = q[:, ::-1] if flip else q; ox = x-(w-1-fx if flip else fx); oy = y+1-fy; al = np.pad(a[..., 3] > 127, 2); sh = lambda dx, dy: ~al[2+dy:2+dy+h, 2+dx:2+dx+w]
    yy, xx = np.mgrid[0:h, 0:w]; px, py = xx+ox, yy+oy; sun = sun_at(cam, night); lab = to_lab(a[..., :3]/255.); c3 = lambda k: np.array(T[k])/255.
    look = lambda X, Y: m(X+np.clip((sun[0]-X)*.05, -7, 7), Y+np.clip((sun[1]-Y)*.05, -7, 0))
    soft = look(np.array(ox+w*.5), np.array(oy+float(K['中'][1])))[2]; L = look(px.astype(float), py.astype(float)); r = L[..., 0]; hid = r > .55; street = ~hid & (r > .3); deep = r > .8; up = oy+fy-py; head = K['头']
    top = sh(0, -1); k = np.where(deep, soft, np.where(hid, 1, np.where(street, .5, .45*np.floor(soft*5+.5)/5)))[..., None]
    c = to_rgb(tone(lab, K['晒'])*(1-k)+tone(lab, K['影'])*k)*(np.array(T['亮'])*(1-k)+np.where(deep[..., None], 1., np.array(T['暗']))*k)
    to = sun[0]-x; R = (to > -14) & sh(1, 0); Lf = (to < 14) & sh(-1, 0); rim = ~deep & (top | ((R | Lf) & (up > 8))); und = ~rim & ~hid & ~street & (up > head*.6) & sh(0, -2)
    e = np.where(hid[..., None], c3('影边'), np.where(street[..., None], c3('影边')*.4+c3('侧边')*.6, np.where((top & (up > head) & ((px-x)*np.sign(to) > -10))[..., None], c3('亮边'), c3('侧边'))))
    c = np.where(rim[..., None], e, np.where(und[..., None], c3('边下'), c))
    g = m(px, py)[..., 1] > .25; c = np.where(g[..., None], np.where(top[..., None], np.where((up > head)[..., None], c3('亮边'), c3('侧边')), to_rgb(tone(lab, K['柱']))*np.array(T['亮'])), c)
    if room:
        n = 'taowa_屋_'+room.replace('/', '_'); b = SHEET[n]; t = np.array(I.open(游 / f'art/sun/{n}.png').convert('RGB'))/255.
        def ra(X, Y): X = np.clip(X-b[0], 0, b[2]-1).astype(int); Y = np.clip(Y-b[1], 0, b[3]-1).astype(int); return t[Y, X, 2], t[Y+b[3], X, 1], t[Y+b[3], X, 0]
        br = lambda X, Y: np.clip(np.maximum(np.maximum(ra(X, Y)[0], ra(X, Y)[1]*night), ra(X, Y)[2]*T['窗光']), 0, 1)
        B = br(px, py); v = ra(px, py); warm = np.maximum(v[0], v[1]*night)[..., None]; d0 = list(K['影']); d0[0] *= .86; f = (np.floor(B*6+.5)/6)[..., None]
        d = to_rgb(tone(lab, d0)*(1-f)+tone(lab, K['晒'])*f)*(1-warm+np.array(SUN['屋']['人灯'])*warm); side = br(px+9, py)-br(px-9, py)
        E = (((side > .01) & sh(1, 0)) | ((side < -.01) & sh(-1, 0)) | (top & (up > head))) & (B > .25) & (up > 8); t_ = (.75*np.minimum(B*1.3, 1)*E)[..., None]; c = d*(1-t_)+np.array(SUN['屋']['人边'])/255.*t_
    o = np.zeros_like(a); o[..., :3] = np.round(np.clip(c, 0, 1)*255); o[..., 3] = a[..., 3]; o[a[..., 3] < 128] = 0; return o, ox, oy, float(m(np.array(float(x)), np.array(y-21.))[2])
def world(cam, part='noon', people=None, opened=None):
    """town_map.py 拼一屏。people = None 用旧的人；不然是 [(图, 脚x, 脚y, 影子半宽, 在哪栋屋里, 影子深)]"""
    old = sys.argv, list(sys.path); sys.argv = ['town_map.py', '屏', *map(str, cam), '/dev/null', '--newlook', '--时段', part]; sys.path.insert(0, str(游 / 'tools')); s = (游 / 'tools/town_map.py').read_text()
    try:
        P = [('    def folk(inside):\n', '    def folk(inside):\n        if 放 is not None: return 放(im, inside)\n')]
        if opened: P += [('for h in b["w"].get("houses", []): pic(', 'for h in b["w"].get("houses", []): (part in ("前墙", "前景") and h["id"] == 开) or pic('), ('if not open_: houses("前墙")', 'houses("前墙")'), ('if not open_: houses("前景")', 'houses("前景")'), ('(open_ and p.get("fades"))', 'p.get("fades") == 开')]
        for a, b in P: assert a in s, a; s = s.replace(a, b)
        m = types.ModuleType('镇图'); m.__file__ = str(游 / 'tools/town_map.py'); m.开 = opened; m.放 = None; exec(compile(s, m.__file__, 'exec'), m.__dict__)
        def lay(im, inside):
            for q, ox, oy, x, y, wide, room, dark in people:
                if bool(room) != inside: continue
                a = np.array(im.crop((x-m.X0-60, y-m.Y0-4, x-m.X0+60, y-m.Y0+12)).convert('RGB')).astype(float); Y, X = np.mgrid[-4:12, -60:60]; r = ((X+.5)/(wide+3))**2+((Y-2+.5)/2.8)**2
                k = (SUN['扁影透']*(1-.35*dark)*np.where(r > .62, .72, 1)*(r < 1))[..., None]; ink = np.array([0x29, 0x0c, 0x13]); im.paste(I.fromarray(np.round(a*(1-k)+ink*k).astype(np.uint8)), (x-m.X0-60, y-m.Y0-4)); im.alpha_composite(I.fromarray(q), (int(ox-m.X0), int(oy-m.Y0)))
        if people is not None: m.放 = lay
        im = m.whole(bool(opened)); return im.crop((cam[0]-m.X0, cam[1]-m.Y0, cam[0]-m.X0+480, cam[1]-m.Y0+270)).convert('RGB')
    finally: sys.argv, sys.path[:] = old[0], old[1]
def octo(im, cam, x, y, block, night=0., room=None):
    """章鱼照「章鱼」那一行打光，和人用同一套算法"""
    o = J(游 / 'art/octo/octo.json'); w, h = o['frame']; q = np.array(I.open(游 / 'art/octo/octo.png').convert('RGBA').crop((0, 0, w, h))); c, ox, oy, _ = shine(q, x, y-1, False, cam, block, night, room, '章鱼')
    im = im.convert('RGBA'); im.alpha_composite(I.fromarray(c), (int(ox-cam[0]), int(oy-cam[1]))); return im.convert('RGB')
def cell(n, i, bare=True): j = J(正 / n / f'{n}.json'); q = np.array(I.open(正 / n / f"{n}{'_素' if bare else ''}.png").convert('RGBA')); c = j['cols']; return q[i//c*68:i//c*68+68, i % c*80:i % c*80+80]
# 谁: (块, 脚x, 地面y（槐树下）, 朝哪, 屋, 影子半宽, 镜头号, 章鱼站哪 x y)
WHERE = {'sand_counter': ('sand_huaishu', 516, 400, -1, None, 12, '镇07', (610, 401)), 'sand_zhengyi': ('sand_huaishu', 287, 400, -1, 'sand_huaishu/mian', 12, '镇07', (416, 400)),
         'sand_kid': ('sand_huaishu', 896, 400, 1, None, 12, '镇08', (820, 400)), 'sand_jiaoshu': ('sand_yaopo', 1680, 394, 1, None, 12, '镇11', (1790, 392))}
SHOTS = {q['号']: q for q in J(云 / 'docs/砂岩星球/打磨/镜头.json')['镜头']}
def spot(n, i, night=0., wide=None):
    b, x, y, f, room, w, no, _ = WHERE[n]; q, ox, oy, dark = shine(cell(n, i), x, y, f < 0, SHOTS[no]['镜头'], b, night, room); return q, ox, oy, x, y, wide or w, room, dark
def ink(im, mask):
    """一块东西有多跳：它和周围 6 格的明暗差、彩度差，乘上面积开方"""
    from scipy import ndimage as nd
    z = to_lab(np.array(im)/255.); r = nd.binary_dilation(mask, iterations=6) & ~mask; d = z[mask].mean(0)-z[r].mean(0); return float(np.hypot(d[0], np.hypot(d[1], d[2]))*np.sqrt(mask.sum()))
if __name__ == '__main__':
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); S = []; 名 = {'sand_counter': '缸婆', 'sand_zhengyi': '蒸姨', 'sand_kid': '豆子', 'sand_jiaoshu': '焦叔'}
    # 名, 镜头, 开哪栋的前墙, 谁做第几帧, 章鱼站哪
    for t, cam, op, F, ox in (('缸婆、蒸姨_镇07', SHOTS['镇07']['镜头'], None, {'sand_counter': 0, 'sand_zhengyi': 7}, (430, 400)), ('蒸姨_面铺屋里', [119, 198], 'mian', {'sand_zhengyi': 5}, (395, 401)),
                              ('豆子_镇08', SHOTS['镇08']['镜头'], None, {'sand_kid': 5}, (820, 400)), ('焦叔_镇11', SHOTS['镇11']['镜头'], None, {'sand_jiaoshu': 8}, (1790, 392))):
        b0 = WHERE[next(iter(F))][0]; h0 = 'sand_huaishu/'+op if op else None; r = [octo(world(cam, opened=op), cam, *ox, b0, 0., h0)]
        for part, night in (('noon', 0.), ('evening', 1.)):
            G = [spot(n, i, night) for n, i in F.items()]; r.append(octo(world(cam, part, G, op), cam, *ox, b0, night, h0))
            if night: continue
            e = np.array(r[-1]); b = np.array(world(cam, part, G, op)); o = (e != b).any(-1); W = []
            for (n, i), q in zip(F.items(), G):
                m = np.zeros((270, 480), bool); y, x = np.where(q[0][..., 3] > 127); y = y+int(q[2])-cam[1]; x = x+int(q[1])-cam[0]; k = (x >= 0) & (x < 480) & (y < 270); m[y[k], x[k]] = True
                if q[6] and not op: m &= (np.arange(270)[:, None] < 376-cam[1]) & (np.arange(480)[None] >= 245-cam[0]) & (np.arange(480)[None] < 336-cam[0])
                W.append(f'{名[n]} {ink(e, m & ~o):.1f}')
            print(t, '多跳：章鱼 %.1f，' % ink(e, o), '，'.join(W))
        S.append((t, r)); r[1].resize((1920, 1080), 0).save(out / f'{t}_4倍.png')
    ft = ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 26); w = I.new('RGB', (2900, len(S)*580+10), (34, 22, 24)); d = ImageDraw.Draw(w)
    for j, (t, r) in enumerate(S):
        for i, (q, l) in enumerate(zip(r, ('现在', '换上新的，晌午', '换上新的，傍晚'))): d.text((10+i*965, 8+j*580), t.replace('_', '  ')+'  '+l, font=ft, fill=(255, 214, 150)); w.paste(q.resize((960, 540), 0), (5+i*965, 42+j*580))
    w.save(out / '总览_左现在_中晌午_右傍晚.png')
