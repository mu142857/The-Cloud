"""按顺序把所有层重出一遍。"""
import subprocess, sys; from pathlib import Path; H = Path(__file__).resolve().parent
for n in ('影子', '地_坡顶', '地_车马店', '地_通铺', '地_粮仓', '地_鸽子房', '地_竹架', '地_缸婆', '地_拉坯铺', '地_龙窑', '地_晒场', '沉影', '叠顶', '屋里'): print(n, flush=True); subprocess.run([sys.executable, '-B', str(H / f'{n}.py')], check=True)
