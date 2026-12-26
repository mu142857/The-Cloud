class_name EscapeCop
extends Node2D
## 躲巡警教程里的巡警（2026-12-25）。scripts/escape_tutorial.gd 在用。
## 图和帧表都是现成的 art/characters/empire_xun_nan（tools/empire_folk_art.py 生成）：这里只管照帧表放、往前走、帽檐上那盏灯照到哪。
## 巡警的新画法另有人在试（3D 转像素）。换图只要换 setup() 的两个参数：帧表格式不变（anims、eyes、look、anchor、frame、cols）就不用改代码。
##
## 看得见哪里 = 帽灯照得到哪里：脚前 NEAR 到 RANGE 这一段地面。帧表的 look 说这一帧头朝哪（180 = 扭头看身后，灯跟着头转；
## 35 = 弯腰凑近看，照得近），eyes 是 null 的帧看不见人。贴身（TOUCH 以内）不管朝哪都算碰到了。

const RANGE := 104.0                # 帽灯最远照到脚前多远
const NEAR := 16.0
const TOUCH := 12.0
const LAMP_X := 130.5               # 路灯每 240 一盏（scenes/city_test.tscn 的 Shafts）
const DARK := Color(0.40, 0.46, 0.50)            # 在两盏路灯之间的颜色；走到灯下亮回来
const LIT := Color(0.80, 0.88, 0.92)
const BEAM := Color(0.80, 0.90, 0.94)

var face := -1                      # 身子朝哪边
var anim := ""
var queue: Array = []               # 接下来要放的动作
var speed := {}                     # 动作名 -> 每秒往前多少像素
var frozen := false

var _spr := Sprite2D.new()
var _beam := Polygon2D.new()
var _pool := Polygon2D.new()
var _bulb := Polygon2D.new()
var _anims := {}
var _eyes: Array = []
var _look: Array = []
var _anchor := Vector2(36, 63)
var _af := 0.0
var _frame := 0
var _far := RANGE                   # 这一帧实际照多远（往哪边由 gaze() 说）


func setup(sheet: Texture2D, json_path: String) -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(json_path))
	_anims = data["anims"]
	_eyes = data["eyes"]
	_look = data["look"]
	_anchor = Vector2(data["anchor"][0], data["anchor"][1])
	var ms: float = float(data.get("ms", 100)) / 100.0
	speed = {"walk": float(data.get("walk", 26)) / ms, "walk_back": float(data.get("walk", 26)) / ms, "carry": float(data.get("walk", 26)) / ms,
		"trot": 64.0 / ms, "run": float(data.get("run", 112)) / ms}
	_spr.texture = sheet
	_spr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_spr.hframes = int(data["cols"])
	_spr.vframes = int(ceil(float(data["count"]) / float(data["cols"])))
	_spr.centered = false
	_spr.offset = -_anchor
	add_child(_spr)
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	for p: Polygon2D in [_beam, _pool, _bulb]:
		p.material = add
		add_child(p)
	_bulb.material = null
	play("idle")


func play(a: String) -> void:
	anim = a
	_af = 0.0
	_show()


func then(list: Array) -> void:
	queue = list.duplicate()


## 手头的动作都放完了，站着（或者走着）
func free_now() -> bool:
	return queue.is_empty() and bool(_anims[anim]["loop"])


## 这一帧头朝哪边：-1 / 1；0 = 看不见人（转身转到一半、披肩扣在头上）
func gaze() -> int:
	if frozen or _eyes[_frame] == null:
		return 0
	return -face if float(_look[_frame]) > 90.0 else face


## 站在 x 的人，这一帧照不照得到
func sees(x: float) -> bool:
	var g := gaze()
	if g == 0 or not visible:
		return false
	var d := (x - position.x) * g
	return absf(x - position.x) < TOUCH or (d > NEAR - 6.0 and d < _far)


func step(delta: float) -> void:
	if frozen:
		return
	var fr: Array = _anims[anim]["frames"]
	_af += delta * 10.0
	if _af >= fr.size():
		if _anims[anim]["loop"] and queue.is_empty():
			_af = fmod(_af, fr.size())
		else:
			if anim == "turn":                  # 后三帧已经朝另一边了：放完翻面
				face = -face
			play(queue.pop_front() if not queue.is_empty() else "idle")
	elif not queue.is_empty() and anim == "walk" and int(_af) == 0 and _af - delta * 10.0 < 0.0001:
		play(queue.pop_front())                 # 走到一步的头上再停
	elif not queue.is_empty() and anim == "idle" and queue[0] != "idle":
		play(queue.pop_front())
	position.x += face * float(speed.get(anim, 0.0)) * delta
	_show()


func _show() -> void:
	var fr: Array = _anims[anim]["frames"]
	_frame = int(fr[mini(int(_af), fr.size() - 1)])
	_spr.frame = _frame
	_spr.scale.x = face
	var d := absf(fposmod(position.x - LAMP_X + 120.0, 240.0) - 120.0)      # 离最近那盏路灯多远
	_spr.modulate = DARK.lerp(LIT, clampf(1.0 - (d - 14.0) / 30.0, 0.0, 1.0))
	_draw_beam()


## 帽灯：和路灯的光锥一个画法（加色、近亮远淡）。灯在帽檐底下、眼睛前上方，跟着头转
func _draw_beam() -> void:
	var g := gaze()
	_beam.visible = g != 0
	_pool.visible = g != 0
	_bulb.visible = g != 0
	if g == 0:
		return
	var e: Array = _eyes[_frame]
	var back := g != face
	var o := Vector2((float(e[0]) - _anchor.x) * face + g * (2.0 if back else 3.0), float(e[1]) - _anchor.y - 2.0).round()
	var look := float(_look[_frame])
	_far = 58.0 if look > 20.0 and look < 90.0 else RANGE
	var near := 12.0 if _far < RANGE else NEAR
	_beam.polygon = PackedVector2Array([o, o + Vector2(0, 1), Vector2(g * near, 0), Vector2(g * _far, 0)])
	_beam.vertex_colors = PackedColorArray([Color(BEAM, 0.30), Color(BEAM, 0.30), Color(BEAM, 0.10), Color(BEAM, 0.03)])
	# 落在路沿上的那一片亮
	_pool.polygon = PackedVector2Array([Vector2(g * near, -1), Vector2(g * _far, -1), Vector2(g * (_far - 6.0), 2), Vector2(g * (near + 4.0), 2)])
	_pool.vertex_colors = PackedColorArray([Color(BEAM, 0.16), Color(BEAM, 0.05), Color(BEAM, 0.04), Color(BEAM, 0.13)])
	_bulb.polygon = PackedVector2Array([o + Vector2(-1, -1), o + Vector2(1, -1), o + Vector2(1, 1), o + Vector2(-1, 1)])
	_bulb.color = Color8(226, 240, 244)
