extends Node
## 弹射滑翔原型单独试玩（12-08）：scenes/glide_test.tscn。编辑器里打开这个场景按 F6，或
##   godot --path . scenes/glide_test.tscn
## 玩法、操作见 scripts/launch_glide.gd 文件头；设计见 docs/弹射滑翔_原型.md。
## 命令行（-- 后面）：--auto  自动玩（自己弹、自己踩、自己买改装），看能不能一路飞过去；飞过去打一行 GLIDE_QA 然后退出。

const GLIDE := preload("res://scripts/launch_glide.gd")

var _g   # launch_glide.gd（不写类型：要读它的 mode / runs 这些脚本里的变量）
var _auto := false
var _t := 0.0


func _ready() -> void:
	GameSettings.load_and_apply()
	_auto = "--auto" in OS.get_cmdline_user_args()
	var layer := CanvasLayer.new()
	add_child(layer)
	_g = GLIDE.new()
	_g.name = "launch_glide"
	_g._auto = _auto
	layer.add_child(_g)
	_g.start_standalone()


func _process(delta: float) -> void:
	if not _auto:
		return
	_t += delta
	if _g.mode == "win" or _t > 600.0:
		print("GLIDE_QA mode=%s runs=%d best_m=%d parts=%d levels=%s t=%.1f" % [_g.mode, _g.runs, int(_g.best / 5.0), _g.parts, str(_g.levels), _t])
		get_tree().quit()
