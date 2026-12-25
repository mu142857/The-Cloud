"""把新路人放进集市里看（不开 Godot）。人站哪照 cloud_steam/tools/town_map.py 的 crowd 排，密度照 sand_ji.json，不是游戏里那一批位置。
  python3 -B crowd_place.py 输出文件夹    三屏（外加缝补桥洞），白天、傍晚，旧的和新的
集市的街还没填太阳光，游戏里直接用图上的颜色（sun_body.gdshader 里 raw 那一支），傍晚乘 air_new.json 的 亮 / 地下色；脚下也没有影子（sun.gd 的 _shadows 在没填的块里不画）。这里照同一条算，混色当成已经关掉。"""
import sys, types, json, random; sys.dont_write_bytecode = True
from place import *
import crowd as C
sys.path.insert(0, str(游 / 'tools')); import crowd_spots as spots; sys.path.pop(0)
AIR = J(游 / 'data/air_new.json')
def plain(q, x, y, part):
    """plain_at()：傍晚街上乘 亮，桥洞底下乘 地下色"""
    if part != 'evening': return q
    T = AIR['时段']['evening']; G = np.array(AIR['地下'], float); line = np.interp(x, G[:, 0], G[:, 1]); h, w = q.shape[:2]; yy = np.arange(h)+y
    d = np.clip(np.floor((yy-line)/7)/3, 0, 1)[:, None, None]; k = np.array(T['亮'])*(1-d)+np.array(T['地下色'])*d; o = q.copy(); o[..., :3] = np.round(np.clip(q[..., :3]*k, 0, 255)); return o
SKIP = []; INSIDE = False                                       # INSIDE：前墙去掉，看屋里
def hero(K=[]):
    """现在的主角：穿大衣戴礼帽的章鱼，平地上站着。184×150，脚底在 (92, 100)"""
    if not K:
        sys.path.insert(0, str(云 / 'art/sand_town/主角/_design')); import hero_sim as H; sys.path.pop(0); h = H.Hero(lambda x, y: y >= 200, 300, 199, -1); [h.step(1/60) for _ in range(30)]; K.append(h.paint(.05))
    return K[0].copy()
def shot(cam, part, sheet=None, goose=None, octo_at=None, quiet=False):
    """sheet(n) -> (json, 图) 换掉路人；None = 用现在的（带混色）。octo_at = 章鱼脚底"""
    old = sys.argv, list(sys.path); sys.argv = ['town_map.py', '屏', *map(str, cam), '/dev/null', '--newlook', '--时段', part]; sys.path.insert(0, str(游 / 'tools')); s = (游 / 'tools/town_map.py').read_text()
    try:
        a = s.index('        k = crowd_spots.book(p["who"])[1]["cols"]'); b = s.index('        put(im, c, b["x"] - X0 + round(x)'); b2 = s.index('\n', b)
        new = '        新图(im, p["who"] + 1, q, b["x"] + round(x), b["y"] + round(y), f)'
        if sheet: s = s[:a]+new+s[b2:]
        m = types.ModuleType('镇图'); m.__file__ = str(游 / 'tools/town_map.py'); seen = []
        def put_new(im, i, q, x, y, f):
            c = sheet(i, q); c = c[:, ::-1] if f < 0 else c; X = x-(43 if f < 0 else 36); Y = y-63; c = plain(c, X, Y, part)
            if cam[0]-60 < x < cam[0]+540 and cam[1]-20 < y < cam[1]+330:
                im.alpha_composite(I.fromarray(c), (X-m.X0, Y-m.Y0)); seen.append((i, X, Y, c[..., 3] > 0))
        for n_ in SKIP:                                                                                     # 这几件摆设先不画，等着换新的
            k_ = 'for p in b["w"].get("props", []):\n'; assert s.count(k_) == 1; s = s.replace(k_, k_+'                if p["id"] in 不画: continue\n'); m.不画 = SKIP; break
        m.新图 = put_new
        if goose is not None: assert '    t, x, y = person(s)' not in s
        exec(compile(s, m.__file__, 'exec'), m.__dict__)
        if goose is not None:
            per = m.person
            def person(q):
                t, x, y = per(q)
                if isinstance(goose, dict):
                    if q['who'] not in goose or not goose[q['who']]: return t, x, y
                    c, fc = goose[q['who']]; return I.fromarray(c[:, ::-1] if fc < 0 else c), x, y
                if q['who'] != 'sand_goose': return t, x, y
                c = goose(0); return I.fromarray(c[:, ::-1] if q.get('facing', 1) < 0 else c), x, y
            m.person = person
        im = m.whole(INSIDE); im = im.crop((cam[0]-m.X0, cam[1]-m.Y0, cam[0]-m.X0+480, cam[1]-m.Y0+270)).convert('RGBA'); clean = np.array(im.convert('RGB'))
        if octo_at:
            q = hero(); Kc = SUN['种类']['主角']; z = to_lab(q[..., :3]/255.); q[..., :3] = np.round(to_rgb((tone(z, Kc['晒'])+tone(z, Kc['影']))/2)*255); q = plain(q, octo_at[0]-92, octo_at[1]-100, part)
            im.alpha_composite(I.fromarray(q).crop((max(0, cam[0]-octo_at[0]+92), max(0, cam[1]-octo_at[1]+100), 184, 150)), (max(0, octo_at[0]-92-cam[0]), max(0, octo_at[1]-100-cam[1])))
        return im.convert('RGB'), clean, seen
    finally: sys.argv, sys.path[:] = old[0], old[1]
SH = {q['号']: q['镜头'] for q in J(云 / 'docs/砂岩星球/打磨/镜头.json')['镜头']}
新 = 正 / '路人'
def cellof(root, n, i): j = J(root / n / f'{n}.json'); q = np.array(I.open(root / n / f'{n}.png').convert('RGBA')); c = j['cols']; return q[i//c*68:i//c*68+68, i % c*80:i % c*80+80]
旧 = 游 / 'art/patrol'                                       # 旧的：混两成四土色（air.gd 的 HAZE），和游戏里现在一样
def crowd_old(i, q): c = cellof(旧, f'sand_crowd_{i:02d}', q); c[..., :3] = np.round(c[..., :3]*.76+np.array([204, 176, 145])*.24); c[c[..., 3] < 128] = 0; return c
def crowd_new(i, q): return cellof(旧, f'sand_crowd_{i:02d}', q)                    # 12-25 起新图已经在游戏里
VIEW = [('集05 街上最挤', '集05', (7440, 291), 'afternoon'), ('集21 牲口市', '集21', (6840, 950), 'morning'), ('集22 牲口市东头，鹅', '集22', (7330, 966), 'morning'), ('集16 木廊', '集16', (7560, 638), 'afternoon'), ('缝补桥洞', [9240, 467], (9330, 670), 'afternoon')]
# 赶集路填过太阳光，走 sun_body.gdshader 重新打光。sun.json「路人」照这样改，不然会被加成橙红，和章鱼抢
ROAD = {'晒': [.78, .045, .97, .78, .008, .014], '影': [.6, .03, .82, .74, .006, .006], '柱': [1.0, 0, .99, .85, .004, .006]}
def ganji(f):
    cam = [4300, 190]; K = SUN['种类']['路人']; keep = dict(K); W = I.new('RGB', (1920, 2170)); L = [(p[0]+5240, p[1]-292) for p in J(游 / 'data/maps/sand_ji.json')['flow'][0]['line']]
    for r, (night, part) in enumerate(((0., 'morning'), (1., 'evening'))):
        K.update(ROAD); G = []
        for p in spots.people(part):
            n, q, fc, x, y = spots.now(p, 20.); x += 5240; y -= 292
            if not cam[0]-60 < x < cam[0]+540: continue
            x, y = round(x), round(y); c, ox, oy, dk = shine(cellof(旧, n, q), x, y, fc < 0, cam, 'sand_ganji', night, None, '路人'); G.append((c, ox, oy, x, y, 12, None, dk))
        real = Path.read_text                                  # 只在内存里：把 town_map 自己排的旧路人关掉
        Path.read_text = lambda s, *a, **k: real(s, *a, **k).replace('    if b is None: return\n    for p in crowd_spots', '    return\n    for p in crowd_spots') if s.name == 'town_map.py' else real(s, *a, **k)
        try: b = octo(world(cam, part, G), cam, 4610, int(round(np.interp(4610, *zip(*L)))), 'sand_ganji', night)
        finally: Path.read_text = real; K.update(keep)
        W.paste(b.resize((1920, 1080), 0), (0, r*1090))
    W.save(f)
if __name__ == '__main__':
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); R = []; g = lambda i: cellof(新, 'sand_goose', i)
    for t, c, o, p in VIEW:
        cam = SH[c] if isinstance(c, str) else c; row = []
        for part in (p, 'evening'):
            a = shot(cam, part, crowd_old, None, o)[0]; b, clean, seen = shot(cam, part, crowd_new, g, o); row += [a, b]; e = np.array(b); m = (e != clean).any(-1); W = []
            for i, X, Y, k in seen:
                q = np.zeros((270, 480), bool); ys, xs = np.where(k); ys = ys+Y-cam[1]; xs = xs+X-cam[0]; z = (xs >= 0) & (xs < 480) & (ys >= 0) & (ys < 270); q[ys[z], xs[z]] = True; q &= ~m
                if q.sum() > 200: W.append(ink(e, q))
            print(t, part, '人数', len(W), '章鱼 %.1f' % ink(e, m), '路人 中间 %.1f 最高 %.1f' % (np.median(W), max(W)) if W else '')
            b.resize((1920, 1080), 0).save(out / f"{t.replace(' ', '_')}_{'白天' if part != 'evening' else '傍晚'}_4倍.png")
        R.append((t, row))
    ganji(out / '赶集路_填了光的_4倍.png')
    ft = ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 26); w = I.new('RGB', (4*725+5, len(R)*450+5), (34, 22, 24)); d = ImageDraw.Draw(w)
    for j, (t, r) in enumerate(R):
        for i, (q, l) in enumerate(zip(r, ('现在，白天', '换上新的，白天', '现在，傍晚', '换上新的，傍晚'))): d.text((8+i*725, 8+j*450), t+'  '+l, font=ft, fill=(255, 214, 150)); w.paste(q.resize((720, 405), 0), (5+i*725, 42+j*450))
    w.save(out / '总览.png')
