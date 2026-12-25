"""只看背后：去掉主角和前景拍一屏，不开 Godot，不碰共用文件。
python3 -B 看后头.py 镇 x y [x y …] [--晚] [--全]      镜头左上角，「槐树下」坐标。--全 = 前景也要
python3 -B 看后头.py 沟 x y [x y …] [--晚] [--全]      凉沟自己的坐标
拼成一张存到 $出（不写就是 远景层次/看.png，看完删）。一次最多六屏，多了超一分钟。
环境变量 换 = {"游戏里的图（从 art/ 写起）": "拿来换的图"}，没装进游戏的也能看；加 = [wide 里的一条…]，多垫一层"""
import json, os, subprocess, sys, tempfile; from pathlib import Path; from PIL import Image, ImageDraw
C = Path(__file__).resolve().parents[4] / 'cloud_steam'; 夹 = Path(tempfile.mkdtemp(prefix='看后头_')); 头 = 'ROOT = Path(__file__).resolve().parent.parent'
换图 = f'''ROOT = Path({str(C)!r})
import os as _os
_o = Image.open; _换 = json.loads(_os.environ.get("换", "{{}}"))
def _开(p, *a, **k): return _o(_换.get("art/" + str(p).split("cloud_steam/art/")[-1], p), *a, **k)
Image.open = _开'''
def 改(名, *换):
    s = (C / 'tools' / 名).read_text()
    for a, b in ((头, 换图), *换): assert s.count(a) == 1, a; s = s.replace(a, b)
    (夹 / 名).write_text(s)
def 备(全=False, 加=()):
    J = json.loads((C / 'data/maps/sand_jing.json').read_text()); J['wide'] = [q for q in J['wide'] if 全 or not str(q.get('layer', '')).startswith(('最前', '近前')) and not (isinstance(q.get('speed'), (int, float)) and q['speed'] > 1)] + list(加)
    M = json.loads((C / 'data/maps/sand.json').read_text()); M['scenery'] = str(夹 / 'jing.json'); (夹 / 'jing.json').write_text(json.dumps(J)); (夹 / 'sand.json').write_text(json.dumps(M)); 改('town_map.py')
    s = (C / 'tools/hang_rest.py').read_text(); s = s.replace('ROOT = Path(__file__).resolve().parents[1]', f'ROOT = Path({str(C)!r})').replace('        H.MAKE[d["type"]]', '        if d["type"] not in H.MAKE: continue\n        H.MAKE[d["type"]]'); (夹 / 'hang_rest.py').write_text(s)      # 挂件有了新类型、工具还不会画的，先跳过
    改('lianggou_look.py', *(() if 全 else (('    for q in G["front"]:', '    for q in [q for q in G["front"] if q["speed"][0] <= 1 and "粗绳" not in q["pic"]]:'),)))
def 屏(哪, x, y, 晚=False, 换={}):
    p = 夹 / 'p.png'; 令 = ['town_map.py', '屏', str(x), str(y), str(p), '--newlook', *(('--傍晚', '--时段', 'evening') if 晚 else ('--时段', 'afternoon'))] if 哪 == '镇' else ['lianggou_look.py', str(p), str(x), str(y), '--镇', *(('--晚', '1') if 晚 else ())]
    r = subprocess.run([sys.executable, '-B', '-W', 'ignore', str(夹 / 令[0]), *令[1:]], cwd=C, capture_output=True, text=True, env={**os.environ, 'PYTHONPATH': str(C / 'tools'), '换': json.dumps({**json.loads(os.environ.get('换', '{}')), **换}), **({'MAP': str(夹 / 'sand.json')} if 哪 == '镇' else {})}); assert not r.returncode, r.stderr[-900:]
    return Image.open(p).convert('RGB').resize((480, 270), 0)
def 拼(图, 列=3, 倍=1):
    w, h = 480 * 倍 + 4, 270 * 倍 + 4; W = Image.new('RGB', (列 * w, -(-len(图) // 列) * h)); D = ImageDraw.Draw(W)
    for k, (字, a) in enumerate(图): W.paste(a.resize((w - 4, h - 4), 0), (k % 列 * w, k // 列 * h)); D.text((k % 列 * w + 4, k // 列 * h + 2), 字, fill=(255, 0, 255))
    return W
if __name__ == '__main__':
    数 = [int(v) for v in sys.argv[2:] if v.lstrip('-').isdigit()]; 点 = list(zip(数[::2], 数[1::2])); assert len(点) <= 6, '一次最多六屏'; 备('--全' in sys.argv, json.loads(os.environ.get('加', '[]')))
    拼([(f'{sys.argv[1]} {x},{y}', 屏(sys.argv[1], x, y, '--晚' in sys.argv)) for x, y in 点]).save(os.environ.get('出', C.parent / '云/art/sand_town/远景层次/看.png'))
