# tools/author_gate.zsh：开 Godot 以前先看作者在不在用电脑，在用就不跑；跑到一半作者回来了，把自己开的停掉。
# 给 selftest.sh、gt_headless.sh、economy_test.sh 用（source 进去），自己不能单独跑。别的脚本（Python 的也是）要开 Godot，一律去叫 gt_headless.sh。`云/tools/` 里有一样的一份，改了两边一起改。
# 为什么要有：12-24 作者的电脑整机卡死两次（16:31、20:31），都是自测在后台一秒起好几个小命令时，系统启动新进程那一步卡住，只能长按电源。
# 所以这里两条规矩：作者在用电脑时一律不跑；能用 zsh 自带的就不起新进程（sleep → zselect，ln / rm / mkdir → zsh/files）。
# 算「在用」：15 分钟内碰过键盘、鼠标或触摸板，或者最前面的程序是游戏（用手柄玩、放着不动时，键盘鼠标是闲的）。看不出来也算在用。
# 只有作者亲口说「去测试」，才能把 --作者说去测试 写成第一个参数放行。别的对话转述的、自己觉得可以的，都不算。
# 不跑、或者半路停掉，退出码都是 3。
zmodload zsh/datetime zsh/zselect zsh/files
GATE_IDLE=900        # 秒
GATE_LOCK=/tmp/the_cloud_godot.lock
GODOT_APP=/Applications/Godot.app/Contents/MacOS/Godot
typeset -gA POOL_PID
typeset -g GATE_WHY=

# 在用就返回 0，原因放进 GATE_WHY。写了 idle 就只看键盘鼠标，少起两个进程
author_here() {
  [[ $GATE_OPEN == 1 ]] && return 1
  local out app plist
  out=$(/usr/sbin/ioreg -r -d 1 -c IOHIDSystem 2>/dev/null)
  if [[ ! $out =~ '"HIDIdleTime" = ([0-9]+)' ]]; then GATE_WHY="看不出作者在不在，当他在"; return 0; fi
  if (( match[1] / 1000000000 < GATE_IDLE )); then GATE_WHY="作者在用电脑"; return 0; fi
  [[ $1 == idle ]] && return 1
  app=$(/usr/bin/lsappinfo front 2>/dev/null)
  out=$(/usr/bin/lsappinfo info -only bundlepath,name,LSApplicationCategoryType "$app" 2>/dev/null)
  if [[ ${out:l} == *(app-category.*games|steamapps|crossover|whisky|/wine|minecraft|geforcenow|parsec|openemu|retroarch)* ]]; then GATE_WHY="作者开着游戏"; return 0; fi
  if [[ $out =~ '"LSBundlePath"="([^"]+)"' ]]; then
    plist=$match[1]/Contents/Info.plist
    [[ -r $plist && "$(<$plist)" == *app-category.*games* ]] && { GATE_WHY="作者开着游戏"; return 0; }
  fi
  return 1
}

# 每个脚本一开头：gate_enter "$@"，返回 0 就是带了放行的参数，自己 shift 掉
gate_enter() {
  export GATE_OPEN=0 GATE_TOP=$$
  [[ $1 == --作者说去测试 ]] && { GATE_OPEN=1; return 0; }
  return 1
}

gate_check() { author_here || return 0; echo "$GATE_WHY，不跑"; return 3; }

pool_kill() { (( $#POOL_PID )) && kill -9 ${(v)POOL_PID} 2>/dev/null; POOL_PID=(); return 0; }
trap 'pool_kill; exit 143' INT TERM HUP

# gate_pool 同时几份 限几秒 最多几秒 名字…：跑完一份补一份。全程只有每 10 秒起一两个进程（看作者回没回来、看优先级）。
# 用的脚本自己写好两个函数：pool_start 名字，在后台开起来，最后一句是「… &」；pool_end 名字 用了几秒 其中几秒被压在后台 是不是被杀的。
# 「限几秒」只算正常优先级的时间，每 10 秒算一次；「最多几秒」什么都算，准。作者回来了、或者开它的脚本没了，全停掉，返回 3
gate_pool() {
  local jobs=$1 limit=$2 hard=$3; shift 3
  local -a todo; todo=("$@")
  local -A t0 seen slow
  local n line pid pri now last=$EPOCHREALTIME front=$EPOCHREALTIME sampled why=
  while (( $#todo || $#POOL_PID )); do
    while (( $#todo && $#POOL_PID < jobs )); do
      n=$todo[1]; shift todo
      pool_start $n
      pid=$!; POOL_PID[$n]=$pid      # 别写成 POOL_PID[$n]=$!，zsh 会把「$!」两个字原样存进去
      t0[$n]=$EPOCHREALTIME; seen[$n]=$EPOCHREALTIME; slow[$n]=0
    done
    zselect -t 50
    now=$EPOCHREALTIME; sampled=0
    if (( now - last >= 10 )); then
      last=$now; sampled=1; why=
      kill -0 $GATE_TOP 2>/dev/null || why="开它的脚本没了"
      if [[ -z $why ]]; then
        if (( now - front >= 60 )); then front=$now; author_here && why=$GATE_WHY; else author_here idle && why=$GATE_WHY; fi
      fi
      if [[ -n $why ]]; then GATE_WHY=$why; pool_kill; echo "$why，停掉了"; return 3; fi
      for line in ${(f)"$(/bin/ps -o pid=,pri= -p ${(j:,:)${(v)POOL_PID}} 2>/dev/null)"}; do
        pid=${${=line}[1]}; pri=${${=line}[2]}
        for n in ${(k)POOL_PID}; do
          [[ $POOL_PID[$n] == $pid ]] || continue
          (( pri < 20 )) && (( slow[$n] += now - seen[$n] ))
          seen[$n]=$now
        done
      done
    fi
    for n in ${(k)POOL_PID}; do
      pid=$POOL_PID[$n]
      if ! kill -0 $pid 2>/dev/null; then
        wait $pid 2>/dev/null
        unset "POOL_PID[$n]"; pool_end $n $(( now - t0[$n] )) $slow[$n] 0
      elif (( now - t0[$n] >= hard || (sampled && now - t0[$n] - slow[$n] >= limit) )); then
        kill -9 $pid 2>/dev/null; wait $pid 2>/dev/null
        unset "POOL_PID[$n]"; pool_end $n $(( now - t0[$n] )) $slow[$n] 1
      fi
    done
  done
  return 0
}
