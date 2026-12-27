extends SceneTree
## 两个灯光试验共用一个启动脚本，不占正式场景列表。默认太阳光，--look / --look=里 / --looktest 进定调试走。
func _initialize() -> void:
	var look := Array(OS.get_cmdline_user_args()).any(func(a): return a in ["--look", "--looktest"] or a.begins_with("--look="))
	var demo: Node = load("res://planets/scripts/sand_look.gd" if look else "res://planets/scripts/sun_test.gd").new()
	demo.name = "SandLook" if look else "SunTest"
	root.add_child(demo)
	current_scene = demo
