"""碎瓦坡会动的小件：补两只罐子滚的 8 格和碎底，全部换成逆光。旧光的写进 touch/（只加新名字），逆光的写进 逆光/ 下同样的位置，图名、尺寸、格数不变。
重跑过这个，接着跑 后二旗.py --交 和 滑槽.py（它们改的是这里写出去的「后二」「后一」）。"""
import 标杆交接 as J; from 标杆交接 import *
import 新土; from 新土 import backlit, KG; NEW = CLOUD / 'art/sand_town/逆光'; RAW = {}
def frames(a, n): return [a[:, i * a.shape[1] // n:(i + 1) * a.shape[1] // n] for i in range(n)]
def lit(a, n, soft):                                     # 一格一格换，免得隔壁那格的边串过来
    out = []
    for f in frames(a, n): p = np.pad(f, ((22, 0), (4, 4), (0, 0))); q = backlit(p, foot=p.shape[0], bounce=1.15, soft=soft)[22:, 4:-4]; q[..., 3] = f[..., 3]; q[f[..., 3] == 0] = 0; out.append(q)
    return np.concatenate(out, 1)
if __name__ == '__main__':
    J.save = lambda n, a: RAW.__setitem__(n, a.astype(np.uint8)); pt3 = [(0, 6.4), (1.6, 6.4), (4, 5), (7, 2.8)]
    JARS.update(浇水的小碗=(pt3, Mat(.70, .050, 64, .3, (4, 3)), 1.6), 口朝下的罐=([(0, 6), (2, 6), (3.6, 5.04), (5.88, 8), (9.8, 7.52), (14, 4.8)], Mat(.665, .058, 58, .5, (5, 4)), 2)); W = {n: roll(n) for n in ('浇水的小碗', '口朝下的罐')}
    for n in W: broken(n)
    a = RAW['口朝下的罐_滚']; RAW['口朝下的罐_滚'] = np.concatenate(frames(a, 8)[4:] + frames(a, 8)[:4], 1)      # 它本来就是倒扣着的，从倒扣那格开始滚
    for n, a in RAW.items(): assert set(np.unique(a[..., 3])) <= {0, 255}; Image.fromarray(a).save(TD / f'{n}.png')
    f = TD / '绳和滚.json'; j = json.loads(f.read_text()); j['滚一格的边长'].update({k: int(v) for k, v in W.items()}); f.write_text(json.dumps(j, ensure_ascii=False, indent=1)); print('滚', W, {k: v.shape for k, v in RAW.items()})
    N = {d['名']: d for d in json.loads((BG / '件.json').read_text())['件']}; c = 0; KN = {'停': 2, '跑': 4, '啄': 2, '飞': 4, '滚': 8}
    for src, dst, sheet in ((OUTP, NEW / '标杆_碎瓦坡/件', 1), (TD, NEW / '陶瓦镇/sand_yaopo/touch', 0)):
        dst.mkdir(parents=True, exist_ok=True)
        for p in sorted(src.glob('*.png')):
            a = np.array(Image.open(p).convert('RGBA')); n = p.stem; k = (a.shape[1] // N[n]['宽'] if n in N else 8 if n == '碎片' else 1) if sheet else KN.get(n.split('_')[-1], 1); b = lit(a, max(k, 1), n.startswith(('草', '瓜苗', '枯枝'))); assert b.shape == a.shape; Image.fromarray(b).save(dst / p.name); c += 1
    # 坡后面的慢层：后二（瓦山、老窑）掺空气 .20，后一（滑槽、大缸）.06，脚边不掺，最前压成暗的。尺寸不变
    for n, air, base, bn_ in (('后二', .20, .24, 1.2), ('后一', .06, .20, 1.15), ('脚边', 0, .185, 1.1), ('最前', 0, .13, .5)):
        a = np.array(Image.open(BG / '_层' / f'{n}.png').convert('RGBA')); b = backlit(np.pad(a, ((22, 0), (0, 0), (0, 0))), foot=a.shape[0] + 22, bounce=bn_, base=base, reach=300)[22:]; m = a[..., 3] > 0; lab = KG.rgb2lab(b[..., :3]); k = np.clip((.80 - lab[..., 0]) / .3, 0, 1); g_ = (lab[..., 1] < .012) & (k > 0); lab[..., 1] = np.where(g_, lab[..., 1] * .4 + .010, lab[..., 1]); c_ = KG.lab2rgb(lab).astype(float); c_ = c_ * (1 - air) + np.array(KG.AIR).reshape(3) * air; b[..., :3] = np.round(c_); b[..., 3] = a[..., 3]; b[~m] = 0
        for d_ in (NEW / '标杆_碎瓦坡/_层', NEW / '标杆_碎瓦坡'): d_.mkdir(parents=True, exist_ok=True); Image.fromarray(b).save(d_ / ('feet.png' if n == '脚边' and d_.name != '_层' else f'{n}.png'))
    print('换光', c, '张'); names = ['口朝下的罐_滚', '浇水的小碗_滚', '会晃的罐_滚', '矮罐_滚', '鸟_飞', '口朝下的罐_碎底', '浇水的小碗_碎底', '布二', '瓜苗', '小孩搭的房子', '松瓦08', '试火的陶圈', '草05', '吊着的泥筐', '枯枝二']; S_ = Image.new('RGB', (1400, 700), (196, 150, 120)); x = y = 6; hm = 0
    for n in names:
        for r in (TD, NEW / '陶瓦镇/sand_yaopo/touch'):
            im = Image.open(r / f'{n}.png').convert('RGBA'); im = im.resize((im.width * 4, im.height * 4), 0)
            if x + im.width > 1394: x, y, hm = 6, y + hm + 8, 0
            S_.paste(im, (x, y), im); x += im.width + 10; hm = max(hm, im.height)
    S_.save('/private/tmp/claude-501/s/078176767025/scratchpad/t.png')
