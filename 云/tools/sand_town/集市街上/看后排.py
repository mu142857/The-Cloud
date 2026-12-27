"""待审的叠进去看。 python3 -B 看后排.py 输出.png [灰] 脚x … ：每个站位一行，中午原来、中午改后；加 晚 = 傍晚"""
import sys; B = sys.argv[1:]; from 街看 import *; 待审夹 = H.parents[2] / 'art/sand_town/集市街上/待审'
def 换新(J):
    t = json.loads((待审夹 / '位置.json').read_text()); 名 = lambda w: w['pic'].split('/')[-1][:-4]
    J[:] = [w for w in J if not ('/新/集/' in w['pic'] and 名(w) in t['拿掉'])]
    for w in J:
        if '/新/集/' in w['pic'] and 名(w) in t['换']: n = 名(w); w.update(t['换'][n]); w['pic'] = f'res://planets/../art/sand_town/集市街上/待审/{n}.png'
if __name__ == '__main__':
    段 = 'evening' if '晚' in B else 'noon'; X = [int(a) for a in B if a.isdigit()]; o = Image.new('RGB', (1928, 544 * len(X)))
    for i, x in enumerate(X):
        for j, f in enumerate((None, 换新)): a = 拍街(x, 段, f); a = a.convert('L').convert('RGB') if '灰' in B else a; o.paste(a.resize((960, 540), 0), (j * 964, i * 544))
    o.save(B[0])
