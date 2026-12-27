#!/bin/zsh
# 共用云/tools 的进程锁、游戏检测和超时保护。未指定场景时默认从星球入口开始。
args=("$@")
offset=3
[[ $1 == --作者说去测试 ]] && offset=4
if (( $# < offset )); then
  args+=(res://planets/scenes/main.tscn)
elif [[ ${args[$offset]} == -- ]]; then
  args=("${args[1,$((offset-1))]}" res://planets/scenes/main.tscn "${args[$offset,-1]}")
fi
exec "${0:A:h}/../../tools/gt_headless.sh" "$args[@]"
