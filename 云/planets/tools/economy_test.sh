#!/bin/zsh
# tools/economy_test.sh：经济规则的自测（headless，不开窗口），两份同时跑，半分钟左右（别的会话在跑的话要排队）。加 -v 连例子和用时一起打出来。
#   now 砂岩星球现在的样子；later 换成样板星球，测留给后面星球的招
# 作者在用电脑时不跑（tools/author_gate.zsh），退出码 3；作者亲口说了「去测试」才在最前面加 --作者说去测试。
# 和 gt_headless.sh 用同一把锁。有一条没通过、脚本报错、120 秒没跑完，都返回非 0。
me=${0:A}
source ${me:h}/../../tools/author_gate.zsh
cd ${me:h}/..
export LOGS=${TMPDIR:-/tmp}
if [[ $1 == --in-lock ]]; then
  gate_check || exit 3
  pool_start() { $GODOT_APP --headless --audio-driver Dummy --path .. --script res://planets/scripts/economy_selftest.gd -- --$1 > "$LOGS/cloud_economy_$1.log" 2>&1 & }
  pool_end() { return 0; }
  gate_pool 2 120 120 now later
  exit $?
fi
gate_enter "$@" && shift
gate_check || exit 3
rm -f "$LOGS"/cloud_economy_{now,later}.log
/usr/bin/lockf -k $GATE_LOCK $me --in-lock || exit 3
ok=0
for p in now later; do
  log="$LOGS/cloud_economy_$p.log"
  [[ $1 == -v ]] && grep "^ECO" "$log" | grep -vE "^ECO (PASS|FAIL)" | sed "s/^/[$p] /"
  grep -E "^FAIL|ERROR" "$log" | sed "s/^/[$p] /"
  grep -E "^ECO (PASS|FAIL)" "$log" | sed "s/^/[$p] /" || echo "[$p] 没跑完"
  grep -q "^ECO PASS" "$log" && ! grep -q "ERROR" "$log" || ok=1
done
[[ $ok == 0 ]] && echo "全部通过" || echo "有问题，看上面"
exit $ok
