"""织毯架要的底图：桥洞中段两屏，拿掉木廊的麻袋和路人。python3 -B 织毯架_拍底.py 放哪个夹"""
import sys, runpy; from pathlib import Path; 夹 = Path(sys.argv[1]).resolve(); T = Path(__file__).resolve().parents[4] / 'cloud_steam/tools'; sys.path.insert(0, str(T)); sys.dont_write_bytecode = True
import fresh, crowd_spots; 老 = fresh.walk
def walk(*a, **k): w = dict(老(*a, **k)); w['props'] = [p for p in w['props'] if p['id'] != '木廊的麻袋']; return w
fresh.walk = walk; 人 = crowd_spots.people; crowd_spots.people = lambda *a: [p for p in 人(*a) if '木廊' not in str(p)]
if len(sys.argv) < 3:
    import subprocess; [subprocess.run([sys.executable, '-B', __file__, str(夹), t], check=True) for t in ('noon', 'evening')]
else: t = sys.argv[2]; sys.argv = ['town_map.py', '屏', '7200', '433', str(夹 / f'桥_{t}.png'), '--newlook', '--时段', t]; runpy.run_path(str(T / 'town_map.py'), run_name='__main__')
