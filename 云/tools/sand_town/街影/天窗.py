"""画在里墙上的窗和门：白天人站在旁边，身上也要亮（只照人，墙不动）。写进 taowa.json「屋」各间的「天窗」，坐标是屋子自己图里的 [x, y, 宽, 高]。
在 cloud_steam 下 python3 -B ../云/tools/sand_town/街影/天窗.py [taowa.json]，写完跑 tools/sun_bake.py。跑几遍都一样。外墙上的窗和门不用写，说明.json 里有"""
import json, re, sys; from pathlib import Path
窗 = {'sand_ji_x2/xin': [[22, 56, 59, 33]], 'sand_ji_s4/cai': [[113, 52, 28, 49]], 'sand_ji_x3/bie': [[43, 49, 28, 28], [75, 45, 3, 55]],
     'sand_ji_x4/cha': [[41, 17, 53, 47], [109, 21, 51, 47], [185, 27, 44, 38]], 'sand_ji_s4/liang2': [[135, 42, 28, 24]], 'sand_yaopo/pu': [[24, 93, 20, 53]]}
if __name__ == '__main__':
    表 = Path(sys.argv[1] if len(sys.argv) > 1 else 'data/sun/taowa.json'); t = 表.read_text(); 前 = json.loads(t)
    for n, q in 窗.items():
        行 = [l for l in t.split('\n') if re.match(rf'\s*"{n}": {{', l)]; assert len(行) == 1, (n, len(行)); l = 行[0]; 新 = re.sub(r'"天窗": \[\[.*?\]\], ', '', l); 新 = re.sub(rf'("{n}": {{)', lambda m: m[1] + f'"天窗": {json.dumps(q)}, ', 新, count=1); t = t.replace(l, 新)
    表.write_text(t); 后 = json.loads(t); [后['屋'][n].pop('天窗') for n in 窗]; [前['屋'][n].pop('天窗', 0) for n in 窗]; assert 前 == 后; print('天窗', len(窗), '间')
