extends Node2D
## 正篇里主角说话的样子（立绘 + 对话框，story_dialogue.gd「主角说话」），单独拿出来看构图。
## scenes/hero_say_test.tscn：编辑器里 F6，空格 = 下一句，L = 换语言，Esc 退出。
## 截图（窗口在屏幕外，不抢焦点）：-- --shot=目录 [--size=1920x1009] [--lang=zh]  每句话说到一半、说完各截一张，然后退出。

const DLG := preload("res://scripts/story_dialogue.gd")
const BACK := preload("res://art/cat_planet/street/main.png")
## [英, 中, 法], 情绪, 动作（"" = 让对话框照标点猜）
const LINES := [
	[["Hm.", "嗯。", "Hm."], "", ""],
	[["The wanted poster? No. That one's much uglier.", "通缉令上那个？不是我。那个丑多了。", "L'avis de recherche ? Non. Lui est bien plus laid."], "calm", "shrug"],
	[["This is for you. The knife or the flower. Pick one.", "送给你。刀和花，你选一个吧。", "C'est pour toi. Le couteau ou la fleur. Choisis."], "sweet", "choose"],
	[["Wait. Did you just... say something nice to me?", "等等。你刚才……是在夸我吗？", "Attends. Tu viens... de me faire un compliment ?"], "love", "sniff"],
	[["Go on. Say that again.", "来，你再说一遍。", "Vas-y. Répète un peu."], "kill", "loom"],
	[["Here. Take it. I picked it this morning, before anyone was awake.", "给。拿着。今天早上摘的，那时候还没有人醒。", "Tiens. Prends-la. Je l'ai cueillie ce matin, avant que tout le monde se réveille."], "sweet", "offer"],
	[["...Everyone leaves in the end. It's fine. I counted once: forty-one ships, forty-one goodbyes, and not one of them looked back. So I stopped looking too. It is easier that way, and nobody has to pretend.", "……反正最后都会走的。没事。我数过一次：四十一艘船，四十一次再见，没有一个回头看的。所以我也不看了。这样比较省事，谁也不用装。", "...Tout le monde finit par partir. C'est rien. J'ai compté une fois : quarante et un vaisseaux, quarante et un adieux, et pas un seul ne s'est retourné. Alors j'ai arrêté de regarder aussi."], "sad", "nod"],
]

var dlg: Control
var _n := -1
var _shot := ""
var _size := Vector2i(1280, 720)


func _ready() -> void:
	GameSettings.load_and_apply()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="):
			_shot = a.trim_prefix("--shot=")
		elif a.begins_with("--size="):
			var p := a.trim_prefix("--size=").split("x")
			_size = Vector2i(int(p[0]), int(p[1]))
		elif a.begins_with("--lang="):
			I18n.lang = a.trim_prefix("--lang=")
	var ui := CanvasLayer.new()
	add_child(ui)
	dlg = DLG.new()
	dlg.set_anchors_preset(Control.PRESET_FULL_RECT)
	dlg.hero_portrait = true
	ui.add_child(dlg)
	if _shot != "":
		DirAccess.make_dir_recursive_absolute(_shot)
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
		DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)
		DisplayServer.window_set_size(_size)
		DisplayServer.window_set_position(Vector2i(-6000, -6000))
		_film.call_deferred()
	else:
		_next()


func _draw() -> void:
	draw_texture_rect_region(BACK, Rect2(0, 0, 480, 270), Rect2(300, 0, 480, 270))


func _line(i: int) -> void:
	var l: Array = LINES[i]
	if l[1] != "":
		dlg.hero_hint = [l[1], l[2]]
	dlg.say("阿八" if I18n.lang == "zh" else "Octo", UITheme.ACCENT, I18n.row_text(l[0]), Callable(), false, 0.0, "", "chen")


func _next() -> void:
	_n = (_n + 1) % LINES.size()
	_line(_n)


func _film() -> void:
	await get_tree().create_timer(0.5).timeout
	for i in LINES.size():
		_line(i)
		for k in 3:                                   # 说话中间截三张：手和花摆到不同地方
			await get_tree().create_timer(0.45).timeout
			await _grab("%s/%d_%d.png" % [_shot, i, k])
		dlg.confirm()                                 # 补完
		await get_tree().create_timer(0.7).timeout
		await _grab("%s/%d_end.png" % [_shot, i])
		dlg.confirm()
		await get_tree().process_frame
	get_tree().quit()


func _grab(path: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_SPACE, KEY_ENTER:
				if dlg.confirm() and not dlg._open:
					_next()
			KEY_L:
				I18n.lang = {"zh": "en", "en": "fr", "fr": "zh"}.get(I18n.lang, "zh")
			KEY_ESCAPE:
				get_tree().quit()
