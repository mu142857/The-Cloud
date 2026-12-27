"""整理自测的结果，selftest.sh 自己叫它：selftest_sum.py 跑完的退出码 日志文件夹 名字…
打出每份的问题、最后一行和用时。全过返回 0，有问题 1，作者回来了停在半路 3。"""
import re, sys
from pathlib import Path

back, out, names = int(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]


def read(n):
    f = out / f"cloud_selftest_{n}.log"
    return f.read_text(errors="replace").splitlines() if f.exists() else []


bad = [l for l in read("compile") if "ERROR" in l]
if bad:
    print(*bad, "脚本有错，没往下跑", sep="\n")
    sys.exit(1)
ok, left = back == 0, []
for n in names:
    log = read(n)
    sec = next((l[8:] for l in log if l.startswith("SECONDS ")), None)
    if sec is None:      # 没开，或者开到一半停掉了
        left.append(n)
        continue
    for l in log:
        if "ERROR" in l or re.match("FAIL|NOTE|AREA|TOUR|HIDE|TOWN|RING|STREAM|LAW", l): print(f"[{n}] {l}")
    end = [l for l in log if l.startswith("SELFTEST")]
    for l in end: print(f"[{n}] {l}  {sec}")
    if not end: print(f"[{n}] 没跑完（{sec}）")
    ok = ok and any(l.startswith("SELFTEST PASS") for l in end) and not any("ERROR" in l for l in log)
if left: print(f"没跑的 {len(left)} 份：" + " ".join(left))
sys.exit(3 if back == 3 else 0 if ok and not left else 1)
