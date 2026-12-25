"""瓦匠家楼上那盏灯：原来是墙上的小搁板，火苗挨着檐哥新床的绳子和布。改成一只碟，坐在窗左边搁板上，白罐和红罐中间。
在 cloud_steam 下 python3 -B ../云/tools/sand_town/街影/挪灯_瓦匠家.py，和新床同一趟跑一次：灯件、灯身（云/ 和 art/newlook/lamps/ 两份）、data/sun/taowa.json 的光心一起换。楼板上那条太阳光原来有床盖着，现在露出来了，也在 taowa.json 里写上「斑」，跟着早晚挪。
跑完接着跑 屋里的光柱.py 装（出 shafts/sand_huaishu_yan.png），导入，再跑 sun_bake.py。跑过了再跑不会动
试的时候后面写一个夹，只出到那里，不动别的"""
import sys, json, shutil; from pathlib import Path; import numpy as np; from PIL import Image
这 = Path(__file__).parent; 云, 游 = 这 / '../../../art/sand_town/街影/屋里的灯', Path('art/newlook/lamps'); P = Path('data/sun/taowa.json'); X, Y, OX, OY = 56, 100, 886, 196
G = {}; exec((这 / '屋里的灯.py').read_text().split('\n列=[]')[0], G); 身, (l, t) = G['身']('碟', X, Y, 0, 43)
旧 = '"晚灯": [[128, 116, 46, 0.9], [93, 162, 50, 0.9]]'
新 = f'"晚灯": [[{X}, {Y}, 46, 0.9], [93, 162, 50, 0.9]], "斑": {{"noon": [0, 1, 98], "morning": [2, 1.1, 98], "evening": [5, 1.2, 98]}}'
def 换(夹):
    J = json.loads((夹 / '件.json').read_text()); i = next(i for i, q in enumerate(J) if q['图'] == '灯身' and q['在'] in ([1003, 304], [OX + l, OY + t])); a, b, c = J[i:i + 3]; assert (b['图'], c['图']) == ('火苗', '光')
    a['在'], b['在'], c['在'] = [OX + l, OY + t], [OX + X - 4, OY + Y - 6], [OX + X - 17, OY + Y - 17]; T = np.array(Image.open(夹 / '灯身.png').convert('RGBA')); x, y, w, h = a['框']; assert 身.shape[:2] == (h, w) and sum(q.get('框') == a['框'] for q in J) == 1
    T[y:y + h, x:x + w] = 身; Image.fromarray(T).save(夹 / '灯身.png'); (夹 / '件.json').write_text(json.dumps(J, ensure_ascii=False, indent=1))
s = P.read_text(); assert s.count(旧) + s.count(新) == 1; s = s.replace(旧, 新)
if len(sys.argv) > 1:
    夹 = Path(sys.argv[1]); shutil.copytree(游, 夹, dirs_exist_ok=True); 换(夹); (夹 / 'taowa.json').write_text(s)
else: 换(云); 换(游); P.write_text(s)
print('挪好了', OX + l, OY + t)
