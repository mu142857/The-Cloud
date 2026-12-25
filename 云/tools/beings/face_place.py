"""把半身像照 steal_game.gd 的 _draw_portrait 拼进 944×152 那一条里看，不开 Godot。python3 -B face_place.py jar_seller"""
import sys, re, json, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parents[3]; A = R/'cloud_steam/art/steal'; NEW = R/'云/art/steal/新'; op = lambda p: Image.open(p).convert('RGBA'); F = ImageFont.truetype(str(R/'cloud_steam/fonts/PixelFont_ui.ttf'), 28)
SH = [(0, 0)]*3+[(-3, 0), (1, -1), (0, -1)]; TILT = (-6, -3, 0, 3, 6); G = (R/'cloud_steam/scripts/steal_game.gd').read_text()
class Man:
    def __init__(s, d): s.t = {n: op(Path(d)/f'portrait_{n}.png') for n in ('body', 'basket', 'arm', 'head', 'jaw', 'eyes')}; s.bg = [op((NEW if NEW in Path(d).parents else A/'jar_seller')/n) if (NEW in Path(d).parents or '傍晚' not in n) else None for n in ('portrait_bg.png', 'portrait_bg_傍晚.png')]; s.lamp = op((NEW if NEW in Path(d).parents else A/'jar_seller')/'portrait_lamp.png'); s.top = op(A/'frame_top.png')
    def strip(s, e=0, gaze=(0, 0), jaw=0, arm=0, bask=0, head=(0, 0), tilt=2, body=(0, 0), breath=0, nod=0, dusk=0., lamp=0):
        """整条，一个像素就是一个像素；body 第二个数是抬起几像素"""
        o = s.bg[0].copy(); o = Image.blend(o, s.bg[1], dusk) if dusk and s.bg[1] else o
        for k, (x, y) in enumerate(((44, 8), (236, 14), (660, 10), (896, 4))): f = (lamp+k) % 2; o.alpha_composite(s.lamp.crop((f*28, 0, f*28+28, 34)), (x, y))
        bx, by = 322+body[0], -body[1]; cut = lambda n, i, x, y: s.put(o, s.t[n].crop((i*300, 0, i*300+300, 160)), x, y); cell = lambda n, c, x, y: s.put(o, s.t[n].crop((c*300, tilt*152, c*300+300, tilt*152+152)), x, y)
        cut('body', breath, bx, by); cut('basket', bask, bx, by-breath); hx, hy = bx+head[0], by+head[1]-nod+(1 if jaw == 3 else 0); a = np.radians(TILT[tilt])
        for (cx, cy), w, b, bw, rx in (((146, 68), 0, 40, 7, 5), ((176, 68), 20, 48, 6, 4)):
            x, y = cx-157, cy-116; X, Y = round(157+x*np.cos(a)-y*np.sin(a))+SH[e][0]+hx, round(116+x*np.sin(a)+y*np.cos(a))+SH[e][1]+hy; s.put(o, s.t['eyes'].crop((w, 0, w+20, 12)), X-10, Y-6); s.put(o, s.t['eyes'].crop((b, 0, b+bw, 8)), X+round(gaze[0]*rx)-3, Y+round(gaze[1]*2)-4)
        cell('head', e, hx, hy); cell('jaw', jaw, round(hx+SH[e][0]*.5-.01), round(hy+SH[e][1]*.5-.01)); cut('arm', arm, bx, by-breath); o.alpha_composite(s.top); return o.convert('RGB')
    def put(s, o, im, x, y): z = Image.new('RGBA', o.size); z.paste(im, (int(x), int(y))); o.alpha_composite(z)
def label(im, t): d = ImageDraw.Draw(im); d.fontmode = '1'; d.rectangle([10, 8, 22+d.textlength(t, font=F), 40], fill='#0a1415'); d.text((16, 8), t, font=F, fill='#ffd89a'); return im
def acts():
    b = G[G.index('const ACTS := {'):]; b = b[:b.index('\n}')]; r = {}
    for m in re.finditer(r'"(\w+)": \{(.*?)\]\]\}', b, re.S): r[m[1]] = {k: json.loads(q) for k, q in re.findall(r'"(in|loop)": (\[\[.*?\]\])', m[2]+']]')}
    return r
def movie(M, names, f, box=(300, 0, 660, 152)):
    """照代码里的动作表演：眼睛先往一边瞟，说话时嘴一直动"""
    J = [1, 3, 2, 4, 1, 2, 3, 1, 4, 2]; P = []; t = 0; at = np.zeros(2); bo = np.zeros(2); ti = 2.; AC = acts(); seq = [((0, 0, 0, 0, 2, 0, 0, 1.2), 0, (-1, 0), 3), ((0, 0, 0, 0, 2, 0, 0, .8), 0, (.9, 0), 0), ((0, 0, 0, 1, 2, 0, 0, .3), 0, (0, 0), 2)]
    for n in names: a = AC[n]; seq += [(q, 1, (.2, 0) if n != 'peek' else (0, 1), 0) for q in a.get('in', [])+a.get('loop', [])*2]+[((1, 0, 0, 0, 2, 0, 0, .1), 0, (0, 0), 0), ((0, 0, 0, 0, 2, 0, 0, .5), 0, (0, 0), 0)]
    for q, talk, gz, e in seq:
        for _ in range(max(1, round(q[7]/.1))):
            k = 1-np.exp(-2.2); at += (np.array(q[2:4])-at)*k; bo += (np.array([q[5], q[6]])-bo)*k; ti += (q[4]-ti)*k; b = int(t/2.2) % 8
            P.append(M.strip(e, gz, J[t % 10] if talk else 0, q[0], q[1], tuple(np.round(at).astype(int)), int(np.clip(round(ti), 0, 4)), tuple(np.round(bo).astype(int)), (0, 0, 1, 2, 2, 2, 1, 0)[b], (0, 0, 0, 1, 2, 2, 2, 1)[b], 0, t//7).crop(box).resize(((box[2]-box[0])*2, (box[3]-box[1])*2), 0)); t += 1
    pal = P[len(P)//2].quantize(255, dither=0); Q = [p.quantize(palette=pal, dither=0) for p in P]; Q[0].save(f, save_all=True, append_images=Q[1:], duration=100, loop=0, disposal=1); print(f.name, len(P))
if __name__ == '__main__':
    who = sys.argv[1]; M = Man(NEW/who); O = Man(A/who if (A/who/'portrait_head.png').exists() else A); D = NEW.parent/'看_摊主的脸'; D.mkdir(exist_ok=True); show = lambda L: (lambda o: ([o.paste(label(z.resize((1888, 304), 0), t), (0, i*312)) for i, (t, z) in enumerate(L)], o)[1])(Image.new('RGB', (1888, len(L)*312-8), (26, 16, 16)))
    L = [('往左瞟', M.strip(3, (-1, 0))), ('往右看', M.strip(0, (1, 0))), ('正看', M.strip(5, (0, 0), 1, 2, 4, (-2, -1), 1)), ('闭着', M.strip(2, breath=1, nod=1))]; show(L).save(D/f'{who}_四种眼神_整条2倍.png')
    show([('现在的', O.strip(0, (.9, 0), 2, 2)), ('换上，中午', M.strip(0, (.9, 0), 2, 2)), ('换上，傍晚', M.strip(1, (.4, 0), 0, 0, dusk=1.))]).save(D/f'{who}_新旧和傍晚_整条2倍.png')
    w = Image.new('RGB', (944, 616)); [w.paste(z.convert('L').convert('RGB') if i > 1 else z, (0, i*154)) for i, z in enumerate((O.strip(0, (.9, 0), 0, 2), M.strip(0, (.9, 0), 0, 2), O.strip(0, (.9, 0), 0, 2), M.strip(0, (.9, 0), 0, 2)))]; w.save(D/f'{who}_原大和去色.png')
    def hand(M, i, pic):                                                                                   # 整个界面，手伸进包里：照 _draw_reach 的位置和影子
        import importlib.util as u; q = u.spec_from_file_location('ui', R/'云/tools/sand_town/偷窃背景/拼界面.py'); m = u.module_from_spec(q); q.loader.exec_module(m); o = m.拼('新', '中午', '空', str(NEW/who)).convert('RGBA'); o.paste(M.strip(0, (.6, 0)), (8, 8)); t = op(pic).crop((i*160, 0, i*160+160, 480)); x, y = 560, -140+(0 if i != 2 else 30); cut = 172-y
        sh = Image.new('RGBA', t.size, (13, 5, 15, 115)); sh.putalpha(t.getchannel('A').point(lambda v: v*115//255)); [o.alpha_composite(z.crop((0, cut-d, 160, 480)), (x+d, 172)) for z, d in ((sh, 6), (t, 0))]; return o.convert('RGB')
    w = Image.new('RGB', (1920, 1080)); [w.paste(z, (k%2*960, k//2*540)) for k, z in enumerate((hand(M, 0, A/'reach.png'), hand(M, 0, NEW/who/'reach.png'), hand(M, 2, NEW/who/'reach.png'), hand(M, 4, NEW/who/'reach.png')))]; w.save(D/f'{who}_整个界面_手伸进包.png')
    N = list(acts()); print(N); movie(M, [n for n in ('show', 'beckon', 'point', 'two', 'listen', 'stroke') if n in N], D/f'动图_{who}.gif')
