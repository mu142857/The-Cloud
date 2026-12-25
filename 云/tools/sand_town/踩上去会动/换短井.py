"""短井的两截梯子换成正式图（沙漠房子/堵路_短井.py 画的）。只动 件.json 里「短井上半截」「短井下半截」和图集里它们那几格，别的零件不碰。
  python3 -B 换短井.py      改 art/sand_town/踩上去会动/暗渠/ 的 图.png、件.json
拆暗渠.py 最后也会叫它，重出一遍还是新的。用到的图抄了一份在 暗渠/短井/：00～39 是上半截（杆子，再一档一档），整架.png、杆子.png 是下半截。
下半截拆法：杆子和铁脚单画一张，整架里和它不一样的像素就是横档和绑绳，按离哪一档近分开；叠回去和整架一格不差。"""
from 件具 import *
H = ART_ / '踩上去会动/暗渠'; 新图 = H / '短井'; 角 = (889, 721)                      # 整架的左上角：镇坐标 (1529, -1239)，减 640、加 1960
def 抄():
    """从待审里抄一份，杆子那张照 堵路_短井.py 重画"""
    S = ART_ / '沙漠房子/待审/堵路/4_短井'; 新图.mkdir(exist_ok=True)
    for i in range(40): (新图 / f'{i:02d}.png').write_bytes((S / f'上半截退后/{i:02d}.png').read_bytes())
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '沙漠房子')); import 堵路_短井 as 短
    真 = 短.硬梯; n = len(真(短.长, 短.半, 4).档); 全 = 短.纸(*短.框); 短.梯(全, 短.地 + .6)
    def 只杆(*a, **k):
        f = 真(*a, **k); return lambda u, h: [q for i, q in enumerate(f(u, h)) if i >= n and (i - n) % (n + 2) in (0, n + 1)]      # 先 n 根横档；再左右各一套：杆子、n 圈绑绳、铁脚
    短.硬梯 = 只杆; 杆 = 短.纸(*短.框); 短.梯(杆, 短.地 + .6); 短.硬梯 = 真
    v, u = 角[1] - 1960 - 短.框[1], 角[0] + 640 - 短.框[0]; 整 = 读(S / '零件/放下来的整架.png'); h, w = 整.shape[:2]; k = (slice(v, v + h), slice(u, u + w))
    assert (全.a[k] == 整).all(), '重画的整架和交上来的对不上'
    Image.fromarray(整).save(新图 / '整架.png'); Image.fromarray(杆.a[k]).save(新图 / '杆子.png')
    (新图 / '横档.json').write_text(json.dumps([round(短.地 + .6 - y + 1960, 1) for y in 真(短.长, 短.半, 4).档][::-1]))
def 格子(o):
    """这一件用到的所有 [x, y, 宽, 高]"""
    for k, v in (o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else ()):
        if k in ('cell', 'side', 'deck', 'bough', 'leaf') and isinstance(v[0], (int, float)): yield v
        else: yield from 格子(v)
def 换():
    if not (新图 / '横档.json').exists(): 抄()
    J = json.loads((H / '件.json').read_text()); 图 = 读(H / '图.png'); 上 = next(t for t in J['things'] if t['name'] == '短井上半截'); 下 = next(t for t in J['locked'] if t['name'] == '短井下半截')
    for i, (x, y, w, h) in enumerate([上['side']] + [g['cell'] for g in 上['rungs']]):
        a = 读(新图 / f'{i:02d}.png'); assert a.shape[:2] == (h, w) and (a[..., 3] == 图[y:y + h, x:x + w, 3]).all(), ('上半截轮廓变了', i); 图[y:y + h, x:x + w] = a
    for x, y, w, h in [下['side'], 下['dip']['cell']] + [g['cell'] for g in 下['rungs']]: 图[y:y + h, x:x + w] = 0
    整, 杆, Y = 读(新图 / '整架.png'), 读(新图 / '杆子.png'), json.loads((新图 / '横档.json').read_text()); 差 = (整 != 杆).any(-1); assert not (差 & (整[..., 3] == 0)).any()
    近 = np.abs(np.arange(len(整))[:, None] + .5 + 角[1] - np.array(Y)).argmin(1); T = 图集(); 下 |= dict(side=T.放(杆), side_at=list(角), rungs=[])
    for i, y in enumerate(Y): a, at = 剪(整, 差 & (近 == i)[:, None], *角); 下['rungs'].append(dict(y=y, at=at, cell=T.放(a)))
    o = 整[:下['y1'] - 角[1]][-110:].copy(); m = o[..., 3] > 0; q = lab(o[m][:, :3]); q[:, 1:] = (q[:, 1:] * .25 + np.array([-.0391, .0083]) * .74 - np.array([-.039, .008]) * .28) / .72; q[:, 0] = (q[:, 0] - .05) / .92; o[m, :3] = rgb(q)      # 水里的倒影，和 拆暗渠.py 的 倒影() 一样
    下['dip'] = dict(cell=T.放(o), foot=下['x'] - 角[0]); b = T.图(); 底 = max(y + h for t in J["things"] + [t for t in J["locked"] if t is not 下] for _, y, _, h in 格子(t)) + 1      # 从别的零件最底下那格往下接（格子底下有空行，不能照颜色找）
    格 = [下['side'], 下['dip']['cell']] + [g['cell'] for g in 下['rungs']]
    for c in 格: c[1] += 底
    图 = np.vstack([图[:底], np.zeros((max(底 - len(图), 0), 图.shape[1], 4), np.uint8), b]); Image.fromarray(图).save(H / '图.png', optimize=True); (H / '件.json').write_text(json.dumps(J, ensure_ascii=False, separators=(',', ':')))
    c = lambda r: 图[r[1]:r[1] + r[3], r[0]:r[0] + r[2]]; 回 = c(下['side']).copy()
    for g in 下['rungs']: a = c(g['cell']); u, v = g['at'][0] - 角[0], g['at'][1] - 角[1]; k = 回[v:v + a.shape[0], u:u + a.shape[1]]; k[a[..., 3] > 0] = a[a[..., 3] > 0]
    assert (回 == 整).all(), '叠回去和整架不一样'; print('短井换好了，图集', 图.shape[1::-1], '下半截', len(Y), '档')
if __name__ == '__main__': 抄(); 换()
