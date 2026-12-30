extends Node2D
## 站台上的自动售票机。放进任何站台：position = 机器脚下的中点，from = 本站。
##   var kiosk := preload("res://planets/scripts/oscar_metro/kiosk.gd").new()
##   kiosk.from = "central"; kiosk.position = Vector2(200, 218); add_child(kiosk)
## 每帧 kiosk.look(主角的 x)：走近屏就亮。kiosk.near(x) = 能不能按 E。
## 按 E：busy = true; await kiosk.open(); busy = false。界面自己接输入，Esc 也归它。
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")
const PANEL := preload("res://planets/scripts/oscar_metro/panel.gd")
const CELL := Vector2(52, 80)
const REACH := 30.0

@export_enum("central", "visit", "law") var from := "central"

var panel: Control
var _tex: Texture2D
var _hot := false
var _clock := 0.0
var _out := -1.0                     # 小机器吐票的动画


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_tex = FARE.art("kiosk")


func near(x: float) -> bool:
	return absf(x - position.x) <= REACH


func look(x: float) -> void:
	_hot = absf(x - position.x) <= REACH + 24.0


func busy() -> bool:
	return is_instance_valid(panel)


## 提示里写的字。
func label() -> String:
	return I18n.row_text(["Ticket machine", "自动售票机", "Distributeur"])


## 机器在屏幕上的框，给点鼠标用。
func box() -> Rect2:
	return Rect2(position - Vector2(26, 80), CELL)


## 打开界面，等玩家买完或者走开。返回这次有没有买到票。
func open() -> bool:
	if busy():
		return false
	var layer := CanvasLayer.new()
	layer.layer = 20
	add_child(layer)
	panel = PANEL.new()
	panel.from = from
	layer.add_child(panel)
	var bought: bool = await panel.done
	layer.queue_free()
	panel = null
	if bought:
		_out = 0.0
	return bought


func _process(delta: float) -> void:
	_clock += delta
	if _out >= 0.0:
		_out += delta
		if _out > 1.0:
			_out = -1.0
	queue_redraw()


func _draw() -> void:
	var frame := int(_clock * 1.6) % 4
	if _out >= 0.0:
		frame = 8 + clampi(5 - int(_out * 8.0), 0, 5)           # 票刚被抽走：从吐满往回收
	elif _hot:
		frame = 4
	draw_rect(Rect2(-22, 0, 44, 1), Color(0.0, 0.0, 0.0, 0.6))
	draw_texture_rect_region(_tex, Rect2(-26, -78, 52, 80), Rect2(frame * 52, 0, 52, 80))
