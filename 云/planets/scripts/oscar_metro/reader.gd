extends Node2D
## 车门边的读卡器。position = 它的下沿中点。有票亮绿灯；punch() 播一遍插票、打孔、弹出来，约 0.6 秒。
##   var to := await reader.punch()     # 用掉票，返回要去哪；没票返回 ""，灯闪红、响一声
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")

@export_enum("central", "visit", "law", "terminal") var from := "central"

var _tex: Texture2D
var _frame := -1
var _voice := AudioStreamPlayer.new()


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_tex = FARE.art("reader_law" if from == "law" else "reader")
	_voice.bus = "SFX"
	_voice.volume_db = -9.0
	add_child(_voice)


func _say(name: String) -> void:
	var clip: AudioStream = FARE.sound(name)
	if clip != null:
		_voice.stream = clip
		_voice.play()


func punch() -> String:
	var to: String = FARE.ticket_to(from)
	if to == "":
		_say("no")
		return ""
	for f in range(2, 10):
		_frame = f
		if f == 4:
			_say("punch")
		queue_redraw()
		await get_tree().create_timer(0.075).timeout
	FARE.punch(from)
	_frame = -1
	queue_redraw()
	return to


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	var f := _frame if _frame >= 0 else (1 if FARE.ticket_to(from) != "" else 0)
	draw_texture_rect_region(_tex, Rect2(-8, -30, 16, 30), Rect2(f * 16, 0, 16, 30))
