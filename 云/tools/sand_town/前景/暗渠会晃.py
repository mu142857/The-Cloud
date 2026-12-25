"""暗渠新.py 那几件里会动的拆成零件图（sand-touch，12-25）。拆法全在 镇上会晃.py，这里只写哪几笔会动、怎么动（照 sand-key 的单子）。图不重画。
  python3 -W ignore -B 暗渠会晃.py [件名…]     → art/sand_town/前景/暗渠新/会动/{名}_动.png（路上那两件另有 _傍晚）、位置.json
第几笔是数出来的：暗渠新.py 改了笔数就要重数；和原图对不上会停。"""
import sys, json; from pathlib import Path; 令 = sys.argv[1:]; sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.argv = ['x']
import 镇上会晃 as 拆法, 暗渠新 as 暗
拆法.新 = 暗; 拆法.出处 = 暗.夹 / '会动'
def 穗(i): return list(range(34 + 121 * i, 155 + 121 * i))
def 草(i): return list(range(63 + 3 * i, 66 + 3 * i))
# 件 = 叫什么, 画法, [第几笔…], 除开, 拴（根）在第几行, 最多几格, 晚几成, 大风多几倍, 她走过带几格。地下没有穿堂风，大风只多一点
拆法.单 = {
    '蒲苇': (30, [(f'穗{i}', '草', 穗(i), [], 232, m, l, .6, k) for i, m, l, k in ((3, 1.7, .04, 2.4), (2, 1.6, .0, 2.3), (4, 1.4, .10, 2.0), (1, 1.4, .08, 2.0), (5, 1.1, .24, 1.6), (0, 1.1, .20, 1.6))], None),
    '灰浆桶': (22, [('绳头', '布', [8], [], 25, 1.2, .0, .6, 1.8)], None),
    '水位桩': (34, [('浮子', '摆', [7, 8, 9], [], 64, 1.2, .0, .5, 1.6)] + [(f'水草{i}', '布', 草(i), [], 230, .8, .1 + .13 * i, .2, .6) for i in range(5)], None),
    '竹筏': (30, [('斗笠', '摆', [1, 2], [], 40, 1.2, .0, .5, 1.8)], None),
    '菌木': (26, [('网兜', '摆', list(range(49, 61)), [], 88, 1.2, .0, .5, 1.8)], None),
}
if __name__ == '__main__':
    位 = json.loads((暗.夹 / '位置.json').read_text()); f = 拆法.出处 / '位置.json'; 有 = {q['图']: q for q in json.loads(f.read_text())['件']} if f.exists() else {}
    for n in 令 or 拆法.单: q = 拆法.拆(n, 位); 有[q['图']] = q
    f.write_text(json.dumps({'_说明': 'tools/sand_town/前景/暗渠会晃.py 出的，别手改。一件换掉 ../位置.json 里同名的那条', '件': list(有.values())}, ensure_ascii=False, indent=1))
