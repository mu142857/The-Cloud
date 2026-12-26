"""凉沟三家（葱家、姐妹家、姥姥家）屋里的灯和窗照在人身上。只照人：屋里的画早晚各有一张，不归太阳光乘。
在 cloud_steam 下 python3 -B ../云/tools/sand_town/街影/凉沟照人.py [taowa.json]     往「只照人」里写三家（不写 = data/sun/taowa.json），再出 云/art/sand_town/凉沟/屋里照人/<家>/ 前墙、屋身（空的，烘的时候要）
写完跑 tools/sun_bake.py。灯挪了、三家的室内换了就改「家」再跑"""
import json, sys; from pathlib import Path; from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); from 凉沟灯 import 家 as 点
表 = Path(sys.argv[1] if len(sys.argv) > 1 else 'data/sun/taowa.json'); 云 = Path(__file__).resolve().parents[3]; 图 = 云 / 'art/sand_town/凉沟/屋里照人'
# 口 = 窗光落在屋里哪儿（人走进去就亮），晚灯 = 火苗在哪、照多远。都是屋子自己图里的坐标
# 束 = 画里那道光柱，人走进去身上亮：起 x、起 y、落 x、落 y、起宽（负 = 从侧墙的窗横着进来）、落宽、多亮、0
束 = {'cong': dict(noon=[[20, 40, 76, 84, -12, 20, .85, 0]], morning=[[20, 38, 106, 82, -12, 22, .75, 0]], evening=[[20, 34, 98, 64, -16, 26, .5, 0]]),
     'jie': dict(noon=[[20, 36, 78, 64, -12, 34, .75, 0]], morning=[[20, 34, 78, 50, -12, 28, .6, 0]], evening=[[20, 32, 70, 48, -12, 26, .5, 0]]),
     'lao': dict(noon=[[102, 24, 102, 90, 24, 32, .7, 0]], morning=[[102, 24, 102, 90, 24, 32, .6, 0]], evening=[[102, 24, 102, 90, 24, 32, .4, 0]])}
人色 = {'暗': [.71, .67, .63], '亮': [.96, .95, .90], '灯': [1.0, .86, .70], '柱': [1.06, 1.03, .95], '夜': .86, '边': [214, 214, 188]}      # 定稿。她和居民在这三家里用自己的颜色，只乘亮暗，不套太阳那套晒和影，那套在这儿发橙；别往绿褐走，她的紫灰帽子会变绿。边 = 白天的亮边（灰白），傍晚灯旁边才是暖边
家 = {'cong': dict(块='sand_lg_kou', 沟=[2296, 928], 口=[[18, 36, 12, 12], [42, 58, 42, 30]], 晚灯=[[78, 38, 62, 1]], 补=[.2]),
     'jie': dict(块='sand_lg_yao', 沟=[2190, 1088], 口=[[16, 30, 12, 14], [54, 46, 42, 44]], 晚灯=[[90, 74, 62, 1]], 补=[.25]),
     'lao': dict(块='sand_lg_yao', 沟=[1386, 1668], 口=[[84, 28, 34, 62]], 晚灯=[[66, 42, 66, 1]], 补=[.2])}
if __name__ == '__main__':
    o = {}
    for h, q in 家.items():
        f = Image.open(f"art/newlook/areas/{q['块']}/houses/{h}/前墙.png").convert('RGBA'); d = 图 / h; d.mkdir(parents=True, exist_ok=True); f.save(d / '前墙.png', optimize=True); Image.new('RGBA', f.size).save(d / '屋身.png')
        o[f"{q['块']}/{h}"] = {'图': f'云/art/sand_town/凉沟/屋里照人/{h}/', '在': [q['沟'][0] + 5440, q['沟'][1] - 3445], '口': q['口'], '晚灯': q['晚灯'], '点': [点[h]], '补': q['补'], '人色': 人色, '束': 束[h]}
    t = [l for l in 表.read_text().split('\n') if not l.startswith(' "只照人"')]; assert t[0] == '{'      # 一间一行的写法别动，只插自己这一行
    表.write_text('\n'.join([t[0], ' "只照人": ' + json.dumps(o, ensure_ascii=False) + ','] + t[1:])); assert json.loads(表.read_text())['只照人'] == o; print(list(o))
