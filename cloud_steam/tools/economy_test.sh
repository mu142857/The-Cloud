#!/bin/zsh
# tools/economy_test.sh：经济规则的自测（headless，不开窗口），两份同时跑，半分钟左右（别的会话在跑的话要排队）。加 -v 连例子和用时一起打出来。
#   now 砂岩星球现在的样子；later 换成样板星球，测留给后面星球的招
# 和 gt_headless.sh 用同一把锁。有一条没通过、脚本报错、120 秒没跑完，都返回非 0。
cd "$(dirname "$0")/.."
export LOGS=${TMPDIR:-/tmp}
rm -f "$LOGS"/cloud_economy_{now,later}.log
/usr/bin/lockf -k /tmp/the_cloud_godot.lock /bin/zsh -c '
run() { ( /Applications/Godot.app/Contents/MacOS/Godot --headless --audio-driver Dummy --path . --script res://scripts/economy_selftest.gd -- --$1 > "$LOGS/cloud_economy_$1.log" 2>&1 & g=$!
    ( sleep 120; kill -9 $g ) >/dev/null 2>&1 & w=$!
    wait $g; kill $w ) 2>/dev/null & }
run now
run later
wait'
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
