"""拿 cloud_steam/scripts/octo_mimic.gd 把小东西真的变一遍（headless，排队）。变身看.py 出图.png [件名...]，不写件名 = 清单.json 里全部。
作者在用电脑时不跑（云/tools/author_gate.zsh），退出码 3；作者亲口说了「去测试」才在最前面加 --作者说去测试。"""
import os, sys, shutil, subprocess, tempfile; from 屏 import *
OPEN = [sys.argv.pop(1)] if sys.argv[1:2] == ['--作者说去测试'] else []
def run(names, out, k=3):
    d = Path(tempfile.mkdtemp()); shutil.copy(ST / 'scripts/octo_mimic.gd', d); shutil.copy(HERE / '变身看.gd', d / 'run.gd'); (d / 'project.godot').write_text('config_version=5\n')
    r = subprocess.run([str(HERE.parents[1] / 'gt_headless.sh'), *OPEN, '170', str(d / '日志'), '-s', 'res://run.gd', '--', str(ST / 'art/octo/octo.png'), str(ST / 'art/octo/octo.json'), str(d / 'o.png'), *[str(OUT / f'{n}.png') for n in names]], env=os.environ | {'GT_PROJ': str(d)})
    if r.returncode == 3: shutil.rmtree(d); sys.exit(3)
    print('\n'.join(l for l in (d / '日志').read_text(errors='replace').splitlines() if l.startswith('件') or 'ERROR' in l)); im = Image.open(d / 'o.png').convert('RGBA'); shutil.rmtree(d); per = 8; cols = -(-len(names) // per); s = Image.new('RGB', (490 * k * cols, 72 * k * min(per, len(names))), (205, 160, 140))
    for i in range(len(names)): t = im.crop((0, 72 * i, 480, 72 * i + 72)).resize((480 * k, 72 * k), 0); s.paste(t, (490 * k * (i // per), 72 * k * (i % per)), t)
    s.save(out)
if __name__ == '__main__': run(sys.argv[2:] or [p['名'] for p in newlist()], sys.argv[1])
