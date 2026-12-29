extends SceneTree
## 只在内存中试翻案卷。模拟夹纸、越过孔位、收起、松手和已留底后再查看。
var file := preload("res://planets/scripts/oscar_receipts.gd").new()
var stamps := 0
var failures := 0

func _initialize() -> void:
	call_deferred("_run")

func check(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
		printerr("RECEIPT FAIL ", label)

func button(at: int, down: bool) -> void:
	var event := InputEventMouseButton.new()
	event.position = Vector2(308, at)
	event.button_index = MOUSE_BUTTON_LEFT
	event.pressed = down
	file.handle(event)

func drag(at: int) -> void:
	var event := InputEventMouseMotion.new()
	event.position = Vector2(308, at)
	file.handle(event)
	file._process(0.25)

func key(code: Key) -> void:
	var event := InputEventKey.new()
	event.pressed = true
	event.keycode = code
	file.handle(event)

func _run() -> void:
	file.matched.connect(func(): stamps += 1)
	file.unfold(true)
	key(KEY_W)
	check(file.offset_y == 32, "single receipt stays put")
	key(KEY_ESCAPE)
	check(not file.visible, "escape closes")
	file.unfold()
	button(160, true)
	drag(128)
	check(file.paper_y == 0 and stamps == 0, "hold")
	drag(105)
	button(105, false)
	file._process(0.25)
	check(file.offset_y == -24 and stamps == 0, "past the holes")
	key(KEY_S)
	key(KEY_DOWN)
	key(KEY_X)
	file.unfold()
	check(file.offset_y == -8, "resume")
	key(KEY_DOWN)
	key(KEY_DOWN)
	file._process(24.0 / 210.0)
	check(stamps == 0, "passing zero while moving")
	file._process(0.25)
	button(136, true)
	drag(129)
	button(129, false)
	file._process(0.25)
	check(file.locked and stamps == 1, "press once")
	key(KEY_E)
	file.unfold()
	key(KEY_UP)
	file._process(0.5)
	check(file.paper_y == 0 and file.press == 1 and stamps == 1, "reread")
	file.free()
	print("RECEIPT failures ", failures)
	quit(failures)
