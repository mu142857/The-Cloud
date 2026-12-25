"""凉沟的灯该亮才亮：每盏灯写上天黑到几成点（「点」），葱家、姐妹家、姥姥家的屋里和小东西各多一张「没点灯」的画。在 cloud_steam 下 python3 -B ../云/tools/sand_town/街影/凉沟灯.py [写到哪个夹]
不写夹 = 直接改 data/maps/sand_lg_dusk.json、往 art/newlook/lianggou_dusk/ 里加图；写了就在那个夹里照同样的路径放一份。lianggou_dusk.py 之后都要跑，换过这三家的屋里也要。跑几遍都一样。
没点灯那张 = 白天的画乘窗外下午的颜色，平均亮度配到和傍晚那张一样，所以灯点不点，屋里一样亮。lianggou.gd 的 _lit() 照着叠"""
import json, sys; from pathlib import Path; import numpy as np; from PIL import Image
出 = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('.'); 表 = 'data/maps/sand_lg_dusk.json'; 夹 = 'art/newlook/lianggou_dusk/'; 天色 = np.array([.95, .84, .74]); L = np.array([.299, .587, .114])
家 = {'cong': .42, 'jie': .5, 'lao': .32}; 外 = {'灯_姐妹家的灯笼': .49, '灯_姥姥家的灯笼': .31, '灯_码头的灯': .45, '灯_葱家的窗': .425, '灯_姐妹家的窗': .505, '灯_姥姥家的圆窗': .322, '灯_茶灶': .3, '灯_别人家的窗_一': .46, '灯_别人家的窗_二': .56, '灯_别人家的窗_三': .39}
def 没点(白, 晚):
    a = 白[..., 3] > 127; b = 晚[..., 3] > 127; 要 = (晚[..., :3][b] @ L).mean(); 低, 高 = .2, 3.
    for _ in range(24): 中 = (低 + 高) / 2; o = np.clip(白[..., :3] * 天色 * 中, 0, 255); 低, 高 = (中, 高) if (o[b] @ L).mean() < 要 else (低, 中)
    return np.dstack([np.round(o), 晚[..., 3]]).astype(np.uint8), (o[b] @ L).mean() - 要, (a != b).sum()
if __name__ == '__main__':
    d = json.loads(Path(表).read_text()); 新 = []
    for q in d['lamps']:
        if q.get('没点灯'): continue
        n = q['n']; q.pop('点', 0)
        if n in 外: q['点'] = 外[n]
        elif 'room' not in q: q['点'] = .45; print('不认得的灯，先按 0.45 点：', n, '（在「外」里给它定一个）')
        else:
            h = q['room'].split('/')[1]; 块 = q['room'].split('/')[0]; q['点'] = 家[h]
            if q['cells'] == 1:
                白 = Path(f'art/newlook/areas/{块}/houses/{h}/室内.png') if n == f'屋_{h}' else Path(f"art/newlook/areas/{块}/props/{q['prop'].split('/')[1]}.png"); w = np.array(Image.open(白).convert('RGBA')).astype(float); e = np.array(Image.open(夹 + n + '.png').convert('RGBA')).astype(float)
                assert w.shape == e.shape, (n, w.shape, e.shape); o, 差, 边 = 没点(w, e); p = 出 / 夹 / (n + '_没点灯.png'); p.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(o).save(p, optimize=True); print(n, '亮度差 %.2f' % 差, '边不一样的', int(边), '格')
                新.append(q | {'n': n + '_没点灯', 'pic': q['pic'].replace('.png', '_没点灯.png'), '没点灯': True})
        新.append(q)
    少 = set(外) - {q['n'] for q in 新}; print('表里没有的灯：', 少) if 少 else None; d['lamps'] = 新; 旧 = Path(表).read_text(); p = 出 / 表; p.parent.mkdir(parents=True, exist_ok=True); 缩 = 1 if 旧.startswith('{\n ') else None
    p.write_text(json.dumps(d, ensure_ascii=False, indent=缩) + ('\n' if 旧.endswith('\n') else '')); print(len(新), '块')
