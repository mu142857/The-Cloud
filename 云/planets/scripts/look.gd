extends Node2D
## 「角色长什么样」的底子。player.gd 只管怎么移动，外形全在这里：换角色 = 写一个 extends "res://planets/scripts/look.gd" 的脚本，
## 然后 player.set_look(新外形)，移动、镜头、门、自测都不用改。
##
## 原点 = 脚底。每个物理帧 player 移动完会调一次 tick(dt)，外形从 player 身上读这些（只读）：
##   player.motion()   现在在干什么："idle" 站着 / "run" 走 / "stop" 松手滑停 / "jump" 上升 / "fall" 下落 / "climb" 爬梯 / "hang" 挂在梯子上不动
##   player.facing     1 朝右，-1 朝左（素材一律朝右画，朝左用 flip）
##   player.slope      脚下的坡，度；顺着面朝的方向往上是正、往下是负（画爬坡用）
##   player.velocity、player.held("run")   速度、是不是按着快走
## 动画规矩：永远 100ms 一帧，快慢只改移动速度。
##
## 会躲的角色（现在只有章鱼怪 look_octo.gd）再写最下面那几个函数；什么键算「躲」由 player.gd 定，外形只管演。
## 变身要的贴图和地面从 area.mimic_source(脚底) 拿。

enum { FREE, CURLING, HIDDEN, OPENING }

var player: CharacterBody2D

## 身子的碰撞盒（宽、高），脚底居中。比 44 高的话要连 area.gd 的 WALL_H 一起看
func body_size() -> Vector2:
	return Vector2(10, 40)

## 头顶离脚底多高，提示框往上让开用
func tall() -> float:
	return 60.0

## 换区域时调。cfg = main.gd 的 ENVS 里那颗星球的光，空 = 不染色
func set_env(_cfg: Dictionary) -> void:
	pass

func tick(_dt: float) -> void:
	pass

## 按跳以后蓄力几秒才离地
func jump_delay() -> float:
	return 0.0

# ---------------------------------------------------------------- 躲藏（不会躲的角色不用管）
func can_hide() -> bool:
	return false

func hide_state() -> int:
	return FREE

## 她这会儿占多大一块，从脚底算。前景照它透开
func outline() -> Rect2:
	return Rect2(-17, -66, 34, 66)

## 认不出来了（开始变色以后）
func disguised() -> bool:
	return false

func hide_now() -> void:
	pass

func come_out() -> void:
	pass

## 马上恢复原样，不放动画：组合键、被追上、换区域时用
func cancel_hide() -> void:
	pass
