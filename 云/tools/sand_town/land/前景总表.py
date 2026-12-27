"""街、荒地、崖顶、渠上、河滩、大桥的前景：sand-land、sand-key、sand-far 三家改过的合成一张。每条都是最后的绝对数，套几遍都一样。
python3 -B 前景总表.py            从工程里现在的 sand_jing.json 出发，合出 云/art/sand_town/整条街/前景总表.json，并核对
python3 -B 前景总表.py 套 旧.json 新.json    把总表套到一份 sand_jing 上（图要先拷好）
python3 -B 前景总表.py 拷 <云/planets>    把 22 张图拷进去
别处调：import 前景总表; wide = 前景总表.套(wide)"""
import json, sys, copy; from pathlib import Path
根 = Path(__file__).resolve().parents[4]; S = 根 / '云/art/sand_town'; 出 = S / '整条街/前景总表.json'; 前 = 'res://planets/art/jing/前/'
读 = lambda p: json.loads(Path(p).read_text())
def 套(wide, 表=None):
    """拿掉 → 改 → 加。改：只盖表里写了的字段；加：有同名同层的就盖掉，没有就插到「跟在」后面"""
    表 = 表 or 读(出); W = [copy.deepcopy(w) for w in wide if w['pic'] not in {q['pic'] for q in 表['拿掉']}]
    for q in 表['改']:
        i = [k for k, w in enumerate(W) if w['pic'] in (q['pic'], q.get('原来的pic'))]; assert len(i) == 1, (q['pic'], len(i)); W[i[0]].update(copy.deepcopy(q['条']))
    for q in 表['加']:
        W = [w for w in W if w['pic'] != q['条']['pic']]
        if q['跟在'] == '第一条街影前面': k = next(k for k, w in enumerate(W) if '街影/' in w['pic'])
        elif q['跟在'] == '末尾': k = len(W)
        else: k = max(k for k, w in enumerate(W) if w['pic'] == q['跟在']) + 1
        W.insert(k, copy.deepcopy(q['条']))
    return W
def 实(条, f):
    """和 jing_make.py 的 solid 一样，8 格一块：警察的脸被它挡住就淡掉，靠这个认"""
    import numpy as np; from PIL import Image; sys.path.insert(0, str(根 / '云/planets/tools')); import swing
    im = Image.open(f).convert('RGBA'); w, h = 条['size']; a = np.concatenate([np.asarray(swing.pose(im, (w, h), 条['hang'], flat=v)) for v in (-1, 0, 1)], 1) if 'hang' in 条 else np.asarray(im)
    a = np.stack([a[:, i:i + w, 3] > 0 for i in range(0, a.shape[1], w)]) * 1.; a = np.pad(a, ((0, 0), (0, -h % 8), (0, -w % 8))); k = a.reshape(len(a), a.shape[1] // 8, 8, a.shape[2] // 8, 8).mean((2, 4)).max(0) >= .25
    return [''.join('.#'[int(v)] for v in r) for r in k]
def 合():
    J = 读(根 / '云/planets/data/maps/sand_jing.json')['wide']; 基 = {w['pic']: w for w in J}; assert sum('/前/' in w['pic'] for w in J) == len({w['pic'] for w in J if '/前/' in w['pic']})
    改, 加, 拿, 图, 盖 = {}, [], {}, [], []; K = S / '最不像壁纸'
    def 记改(pic, 条, 谁, 原=None):
        q = 改.setdefault(pic, {'pic': pic, '谁': [], '条': {}}); 原 and q.update(原来的pic=原)
        for k, v in 条.items():
            if k in q['条'] and q['条'][k] != v: 盖.append((Path(pic).stem, k, q['条'][k], v, 谁))
            q['条'][k] = v
        谁 in q['谁'] or q['谁'].append(谁)
    def 记拿(pic, 谁): 拿.setdefault(pic, {'pic': pic, '谁': []}); 谁 in 拿[pic]['谁'] or 拿[pic]['谁'].append(谁)
    def 记图(源, 到, 谁): 图[:] = [q for q in 图 if q['到'] != 到]; assert (根 / 源).exists(), 源; 图.append({'从': str(源), '到': 到, '谁': 谁})
    相 = lambda p: str(p.relative_to(根))
    # sand-key 第 5～8 轮
    d = 读(K / '第5轮/位置.json')
    for q in d['改条']: assert 基[q['图']]['at'] == q['at_原'], q; 记改(q['图'], {'at': q['at_新']}, 'sand-key 5')
    for q in d['拿掉']: '/前/' in q['图'] and 记拿(q['图'], 'sand-key 5')
    for q in d['件']: 加.append({'跟在': 前 + q['跟在'] + '.png' if q['跟在'] != '旧桅_帆角' else 'res://planets/art/jing/新/壁纸/旧桅_帆角.png', '谁': 'sand-key 5', '条': q['条']}); 记图(相(K / '第5轮' / Path(q['条']['pic']).name), q['条']['pic'].removeprefix('res://planets/'), 'sand-key 5')
    晚 = lambda b: '晚/' if b else ''
    for q in 读(K / '第6轮/位置.json')['条']:
        条 = {k: v for k, v in q.items() if k not in ('名', '傍晚叠的那张', 'pic')}; b = 晚(q['傍晚叠的那张'])
        if q['名'] == '旧船肋': 肋 = 前 + b + ('旧船肋.png' if b else '旧船肋_动.png'); 记改(肋, 条 | {'pic': 肋}, 'sand-key 6', 前 + b + '兽骨.png')
        else: 记改(前 + b + q['名'] + '.png', 条, 'sand-key 6')
    七 = 读(K / '第7轮/位置.json')
    for q in 七['船肋']: 记改(q['pic'], {k: v for k, v in q.items() if k != '傍晚叠的那张'}, 'sand-key 7')
    记改(前 + '倒罐.png', {'solid': 七['倒罐_solid']}, 'sand-key 7')
    for n in (7, 8):
        for q in 读(K / f'第{n}轮/位置.json')['换图']:
            记图(相(K / f'第{n}轮' / q['图']), q['换掉'], f'sand-key {n}'); 'solid' in q and 记改('res://planets/' + q['换掉'], {'solid': q['solid']}, 'sand-key 8')
    记图(相(K / '第7轮/旧船肋_动.png'), 'art/jing/前/旧船肋_动.png', 'sand-key 7'); 记图(相(K / '第7轮/晚/旧船肋.png'), 'art/jing/前/晚/旧船肋.png', 'sand-key 7')
    # sand-land 六轮
    for n, b in (('前景_草捆', ''), ('前景_草捆', '晚/')): p = 前 + b + n + '.png'; 记改(p, {'at': [基[p]['at'][0] + 120, 基[p]['at'][1]]}, 'sand-land 5')
    记改(前 + '染线_动.png', {'at': [8751, 370]}, 'sand-land 4')
    for n in ('石柱', '鱼篓', '沙筛'):
        for b in ('', '晚/'): 记拿(前 + b + n + '.png', 'sand-land ' + ('6' if n == '沙筛' else '4'))
    for 夹, 谁 in (('大墙_第2版', 'sand-land 3'), ('匣钵_第2版', 'sand-land 3'), ('旧渔网', 'sand-land 4')):
        for q in 读(S / '整条街' / 夹 / '件.json')['件']:
            p = q['pic']; 跟 = '第一条街影前面' if q['layer'].startswith('大墙_') else (前 + '晚/吊板_动.png' if '渔网' in p else '末尾'); 跟 = 前 + '旧渔网_动.png' if p.endswith('晚/旧渔网_动.png') else 跟; 加.append({'跟在': 跟, '谁': 谁, '条': q})
            名 = Path(p).stem; 源 = S / '整条街' / 夹 / (f'前景_{名}{"_晚" if "/晚/" in p else ""}.png' if '/前/' in p else 名 + '.png'); 记图(相(源), p.removeprefix('res://planets/'), 谁)
    # sand-far：挪开、拿走、桥头两件、升沉放长
    册 = 读(S / '前景/挪开_第2轮.json'); 长 = 110
    for n, m in 册['挪'].items():
        for w in J:
            if '/前/' not in w['pic'] or Path(w['pic']).stem != n: continue
            if 'with' in w: 条 = {'at': [w['at'][i] + m['到'][i] - m['从'][i] for i in (0, 1)], 'ref': m['ref']}
            else: assert w['at'] == m['从'], n; 条 = {'at': m['到'], 'ref': m['ref']} | ({'fade_y': m['fade_y']} if 'fade_y' in m else {})
            记改(w['pic'], 条, 'sand-far')
    for n in 册['拿走']: [记拿(w['pic'], 'sand-far') for w in J if '/前/' in w['pic'] and Path(w['pic']).stem == n]
    for q in 读(S / '前景/桥头两件/位置.json')['件']:
        n = q['图']; 主 = {k: v for k, v in q.items() if k != '图'} | {'pic': 前 + n + '.png'}; 夜 = {'layer': '近前_晚', 'pic': 前 + '晚/' + n + '.png', 'eve': True, 'with': 主['pic'], 'look': 'new', 'over': [q['over'][0], q['over'][1] + 1]} | {k: q[k] for k in ('at', 'size', 'ref', 'speed', 'sheet', 'hang', 'cells', 'wind') if k in q}
        for 条, t in ((主, ''), (夜, '_傍晚')): 加.append({'跟在': '末尾', '谁': 'sand-far', '条': 条}); 记图(相(S / f'前景/桥头两件/{n}{t}.png'), 条['pic'].removeprefix('res://planets/'), 'sand-far')
    for p in 拿: 改.pop(p, None)
    源 = {q['到']: 根 / q['从'] for q in 图}
    for q in 加:
        条 = q['条']
        if 'fade_y' in 条 and 'solid' not in 条: 条['solid'] = 实(条, 源[条['pic'].removeprefix('res://planets/')]); print('补了 solid', Path(条['pic']).stem, len(条['solid'][0]), '×', len(条['solid']))
    表 = {'_说明': '云/tools/sand_town/land/前景总表.py 出的，别手改。先拿掉，再改，再加。数都是最后的绝对数，套几遍都一样。fade_y 是没放长的，放长归 sand-far 的 jing_make 那段（RISE），要排在这张表后面', '拿掉': list(拿.values()), '改': list(改.values()), '加': 加, '拷图': 图}
    return J, 表, 盖
if __name__ == '__main__':
    if sys.argv[1:2] == ['套']: J = 读(sys.argv[2]); J['wide'] = 套(J['wide']); Path(sys.argv[3]).write_text(json.dumps(J, ensure_ascii=False)); sys.exit()
    if sys.argv[1:2] == ['拷']:
        for q in 读(出)['拷图']: d = Path(sys.argv[2]) / q['到']; d.parent.mkdir(parents=True, exist_ok=True); d.unlink(missing_ok=True); d.write_bytes((根 / q['从']).read_bytes())
        sys.exit()
    J, 表, 盖 = 合(); 出.write_text(json.dumps(表, ensure_ascii=False, indent=1)); 一 = 套(J, 表); 二 = 套(一, 表)
    键 = lambda W: sorted(json.dumps(w, ensure_ascii=False, sort_keys=True) for w in W); print('套两遍一样', 键(一) == 键(二), '｜件数', len(J), '→', len(一), '｜拿', len(表['拿掉']), '改', len(表['改']), '加', len(表['加']), '图', len(表['拷图'])); print('同一个数两家都写过：', *[(a, k, '前', str(b)[:40], '后', str(c)[:40], w) for a, k, b, c, w in 盖], sep='\n  ')
    for w in 一: assert '/前/' not in w['pic'] and '壁纸/' not in w['pic'] or 'with' in w or 'fade_y' not in w or 'solid' in w, ('没有 solid', w['pic'])
    for w in 一: assert 'with' not in w or any(v['pic'] == w['with'] for v in 一), ('傍晚那张没有主图', w['pic'])
