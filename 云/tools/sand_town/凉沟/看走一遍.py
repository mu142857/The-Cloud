"""把 走一遍 的几张小图照游戏的接法叠进去拍一屏（借 把关/连着走.py 和 lianggou_look.py，不写 云/planets）。拍(镇x, 镇y, 晚, 旧, 净, 格) 回一张图。
  python3 -B 看走一遍.py 底     重拍 底_第二坎.png（底图变了先跑这个，再跑 走一遍.py）"""
import sys, json, types, tempfile; from pathlib import Path; sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / '把关')); A = sys.argv[1:]; sys.argv = ['看']
import 连着走 as W, 打磨 as M; from PIL import Image
V, P, G = M.book(); 夹 = H.parents[2] / 'art/sand_town/凉沟/走一遍'
暖 = [1., 1., 1.]      # 远谷傍晚乘的颜色，从 lianggou_dusk.py 里读
def 远处(m, T):
    """远处几层换成待审的。图先抄到临时夹的 newlook/lianggou/ 底下：lianggou_look.py 看这一段路径认傍晚跟哪一档，不然远处会照近处变色"""
    import re; 临 = Path(tempfile.gettempdir()) / 'newlook/lianggou'; 临.mkdir(parents=True, exist_ok=True); L = []; t = (W.R / 'tools/lianggou_dusk.py').read_text(); g = re.search(r'"远谷": \[([^\]]+)\]', t); v = [float(k) for k in g[1].split(',')] if g else 暖
    m.TONE.update({'远谷': 1 + (m.np.array(v) - 1) * m.night}); 多 = json.loads((夹 / '位置.json').read_text()).get('远处', {}); [m.DUSK['tones'].update({n: '远谷'}) for n in 多]
    for q in m.G['far']:
        if q['n'] in 多: continue                                 # 已经装进游戏了：照待审的重放
        if q['n'] == '2_远崖':
            for n, e in 多.items(): im = Image.open(夹 / f'{n}.png').convert('RGBA'); w, h = e['大小']; k = int(T / e.get('每格秒', 1)) % e['格']; im.crop((0, k * h, w, k * h + h)).save(临 / f'{n}.png'); L.append(dict(n=n, pic='res://planets/' + str(临 / f'{n}.png'), size=[w, h], cells=1, at=e['左上'], speed=e['速度']))
        if (夹 / (q['n'] + '.png')).exists(): Image.open(夹 / (q['n'] + '.png')).save(临 / (q['n'] + '.png')); q = q | dict(pic='res://planets/' + str(临 / (q['n'] + '.png')))
        L.append(q)
    return L
def 拍(x, y, 晚=False, 旧=False, 净=False, T=None, 镜=None, 多=(), 底=False):
    y = M.snap(P, x, y); cx, cy = 镜 or W.镜(V, G, x, y); t = W.R / 'tools/lianggou_look.py'; f = Path(tempfile.gettempdir()) / '走一遍_.png'; old = sys.argv
    sys.argv = [str(t), str(f), str(cx - 5440), str(cy + 3445), '--脚', str(x - 5440), str(y + 3445), '--通', *(['--晚', '1'] if 晚 else []), *(['--镇'] if y > -900 else []), *多]
    try:
        m = types.ModuleType('沟图'); m.__file__ = str(t); exec(W.码(t), m.__dict__)
        if T is not None: m.T = T
        if (夹 / '位置.json').exists() and (not 旧 or 底):      # 已经装进游戏的同名旧图先撤下，不然新旧叠在一起
            有 = set(json.loads((夹 / '位置.json').read_text()))
            for k in ('still', 'anim'): m.G[k][:] = [e for e in m.G[k] if e['n'] not in 有]
        if not 旧 and (夹 / '位置.json').exists():
            for n, q in json.loads((夹 / '位置.json').read_text()).items():
                if n == '远处': continue
                e = dict(n=n, pic='res://planets/../art/sand_town/凉沟/走一遍/' + n + '.png', size=q['大小'], cells=q['格'], at=q['沟'], z=q['over'], ms=100); m.G['anim' if q['格'] > 1 else 'still'].append(e)
        if not 旧:
            m.G['far'][:] = 远处(m, T or 0.)
            for q in m.G['front']:                                    # 沟底前景叶边改过的，待审
                f = 夹 / '沟30叶子' / (q['n'].removeprefix('沟底_') + '.png')
                if f.exists() and q['n'].startswith('沟底_'): im = Image.open(f).convert('RGBA'); b = im.getbbox(); t_ = Path(tempfile.gettempdir()) / 'newlook/lianggou' / (q['n'] + '.png'); t_.parent.mkdir(parents=True, exist_ok=True); im.crop(b).save(t_); q.update(pic='res://planets/' + str(t_), size=[b[2] - b[0], b[3] - b[1]], at=[{'10': -60, '12': 629}[f.name[:2]] + b[0], {'10': 2259, '12': 2277}[f.name[:2]] + b[1]]); m.FRONT.add(q['pic'])
        if 净: m.person = lambda: (Image.new('RGBA', (1, 1)), 0, 0)
        else: a, u, v = W.人(m, dict(脚=[x, y]), P); m.person = lambda: (m.dye(Image.fromarray(a), '近') if m.night else Image.fromarray(a), x - u, y - v)
        return m.shot().convert('RGB')
    finally: sys.argv = old
if __name__ == '__main__' and '底' in A: 拍(7400, -895, 旧=True, 净=True, 底=True).save(夹 / '底_第二坎.png')
