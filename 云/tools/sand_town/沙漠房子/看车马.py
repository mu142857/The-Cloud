"""照 把关/拼屏.py 拼车马店那屏，只在内存里补两行（旧墙上挂的不画、后层用换过光的）。参数和 拼屏.py 一样。"""
import sys; from pathlib import Path
f=Path(__file__).resolve().parents[1]/'把关/拼屏.py'; s=f.read_text()
if "车马店=('che',)" not in s: s=s.replace("WHO = dict(","WHO = dict(车马店=('che',), ",1)
if "'车马店_墙'" not in s: s=s.replace("OFF = {k for k, w in {","OFF = {k for k, w in {'车马店_墙': ('che',), '车马店_影': ('che',), ",1)
sys.path.insert(0,str(f.parent)); g=dict(__name__='__main__',__file__=str(f)); exec(compile(s,str(f),'exec'),g)
