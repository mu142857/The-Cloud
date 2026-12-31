extends Node
## 折跃站通到别的星球的门：换过去、落地、那边的折跃点、再回来。站里只用两个函数：
##   open(id)      这颗星球现在能不能去。id 是 data/star_map.json 里的
##   go(tree, id)  画面白掉以后调。成了 true，这张场景这一帧完就没了；没成 false，什么标记都不留
## 砂岩星走它自己那台折跃机（scripts/warp.gd），这里只写标记、换场景，回来也是它管（标记是 "warp"）。
## 别的星球：go() 往根节点上挂一个这个脚本。它等那边的场景开好，把主角放到落点、把折跃机摆在旁边，从白里亮出来；
## 主角走近按 E，散成光点，画面白掉，写 oscar_terminal_entry = "back:<id>"，换回折跃站，自己走掉。
## 那几个场景和它们的脚本一个字没改；从开发地图直接进去的没有这个节点，和以前一样。路上换到别处去了，它也自己走掉。
## 机器的图是晒场那台（tools/warp/make.py 画的），插在地面那层的后面，草和石头自然压住底座；光用 data/hero_light.json 里那个场景的。

const DEPART := preload("res://planets/scripts/oscar_terminal/depart.gd")
const AUDIO_FADE := preload("res://scripts/audio_fade.gd")
const LIGHT := preload("res://scripts/hero_light.gdshader")
const STATION := "res://planets/scenes/oscar_terminal.tscn"
const ENTRY := &"oscar_terminal_entry"
const SAND_BACK := &"sand_from_oscar"
const PICS := "res://planets/art/newlook/warp/"
const HINT := ["E  Warp back to Planet Oscar", "E  折跃回奥斯卡星", "E  Retourner sur la planète Oscar"]
const NODE := "折跃去的那边"

## door 机器门洞正中，land 主角站哪（都是场景里的 x）。light 用 hero_light.json 的哪一套，lamp 壁灯亮不亮。
## loop 场景横着每隔多远重来一遍，机器跟着挪到最近的那一遍。
const PLACES := {
	"forest": {"scene": "res://scenes/forest_test.tscn", "door": 206, "land": 262, "light": "forest", "lamp": true, "loop": 960},
	"river": {"scene": "res://scenes/river_test.tscn", "door": 440, "land": 496, "light": "river", "lamp": true, "loop": 960},
	"cloud": {"scene": "res://scenes/cloud_test.tscn", "door": 560, "land": 616, "light": "cloud", "lamp": true, "loop": 960},
	"snow": {"scene": "res://scenes/snowfield_test.tscn", "door": 500, "land": 556, "light": "snowfield", "loop": 960},
	"fungal": {"scene": "res://scenes/fungal_claude_test.tscn", "door": 192, "land": 248, "light": "fungal_claude", "loop": 960},
	"reed": {"scene": "res://planets/scenes/oscar_far_reed.tscn", "door": 1170, "land": 1226, "light": "reeds", "wet": true},
	"canyon": {"scene": "res://planets/scenes/sand_town.tscn"},
}
const SIZE := Vector2i(92, 112)
const DOOR := Vector2i(38, 104)       # 门洞正中的脚底在图里哪一格
const BASE := Vector2i(-28, 24)       # 底座从门洞往左、往右各到哪
const WIRE := Rect2i(59, 0, 33, 14)   # 右上角接到晒场墙上的那根电线，别处没有墙，不画
const NEAR := 26.0
const REST := 5.0                     # 平时隔几秒亮一回，和晒场那台一样
const COME := 0.9
const MELT := 1.5
const HOLD := 0.12

var id := ""
var there := STATION                  # 自测换成打不开的，看退不退得回来
var state := "wait"                   # wait 等场景 / come 亮出来 / "" 平时 / walk 走进门洞 / melt 散 / gone 换场景 / fail 退回来
var scene: Node
var chen: Node2D
var cam: Camera2D
var machine := Node2D.new()           # 主角后面的：机身、灯
var front := Node2D.new()             # 主角前面的：门框、起动的光、光点
var tag := KeyTag.new()
var veil := ColorRect.new()
var _dots := DEPART.new()
var _bang := AudioStreamPlayer.new()
var _pic := {}
var _spot := {}
var _old := 0                         # 正在离开的那张场景
var _t := 0.0
var _clock := 0.0
var _lost := 0.0
var _ask := false                     # 按了 E，下一帧动
var _door := Vector2.ZERO
var _skin: Shader


# ---------------------------------------------------------------- 站里用的
static func open(planet: String) -> bool:
	return PLACES.has(planet) and ResourceLoader.exists(PLACES[planet].scene)


static func go(tree: SceneTree, planet: String) -> bool:
	if not open(planet):
		return false
	var next := load(PLACES[planet].scene) as PackedScene
	if next == null or not next.can_instantiate():
		return false
	if planet == "canyon":
		tree.set_meta(SAND_BACK, true)
		if tree.change_scene_to_packed(next) == OK:
			return true
		tree.remove_meta(SAND_BACK)
		return false
	var far := new()
	far.id = planet
	far.name = NODE
	if tree.current_scene != null:
		far._old = tree.current_scene.get_instance_id()
	tree.root.add_child(far)
	if tree.change_scene_to_packed(next) == OK:
		return true
	far.free()
	return false


func _ready() -> void:
	process_priority = 5              # 等主角、镜头都走完这一步，提示牌才不慢一格
	_spot = PLACES[id]
	var hud := CanvasLayer.new()
	hud.layer = 20
	add_child(hud)
	tag.hide()
	hud.add_child(tag)
	veil.size = Vector2(480, 270)
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(veil)
	_bang.bus = "SFX"
	_bang.volume_db = -8.0
	add_child(_bang)


## 场景开好了才有东西可挂；还没进场景的零件跟着自己一起走。
func _exit_tree() -> void:
	for part in [machine, front, _dots]:      # 不写类型：场景先没了的话，里面是已经释放的
		if is_instance_valid(part) and not part.is_inside_tree():
			part.free()


func _process(delta: float) -> void:
	var now := get_tree().current_scene
	if state == "wait":
		_wait_for(now, delta)
		return
	if state == "gone":
		if now != null and now.get_instance_id() != _old:
			_quit()
		return
	if state == "quit":
		if not _bang.playing:
			queue_free()
		return
	if not is_instance_valid(scene) or now != scene:
		_quit()
		return
	_t += delta
	_clock += delta
	match state:
		"come": _come()
		"walk": _walk()
		"melt": _melt(delta)
		"fail": _fail()
	if state in ["gone", "quit"]:
		return
	if _ask:
		_ask = false
		if near():
			_start()
	_show()


# ---------------------------------------------------------------- 落地
func _wait_for(now: Node, delta: float) -> void:
	if now == null or now.get_instance_id() == _old:
		_lost += delta
		if _lost > 20.0:
			_quit()
		return
	if now.scene_file_path != _spot.scene or not now.has_node("Chen") or not now.has_node("Camera"):
		_quit()
		return
	scene = now
	chen = scene.get_node("Chen")
	cam = scene.get_node("Camera")
	_build()
	chen.position.x = _spot.land
	chen._snap()
	chen._set_facing(1)
	chen.auto_dir = 0.0
	chen.input_enabled = false
	cam.position.x = scene._cam_target()
	cam.reset_smoothing()
	_wear()
	_gone(106.0)
	state = "come"
	_sound("res://audio/sfx/drop_in.wav")
	_show()


## 白退下去，光点聚回来，人从脚到头长出来。
func _come() -> void:
	var u := minf(_t / COME, 1.0)
	veil.modulate.a = 1.0 - smoothstep(0.0, 0.6, u)
	_gone(roundf(lerpf(106.0, 14.0, smoothstep(0.2, 1.0, u))))
	if u >= 1.0:
		_free()


## 手还给玩家。
func _free() -> void:
	_bare()
	veil.modulate.a = 0.0
	chen.visible = true
	chen.auto_dir = 0.0
	chen.set_process(true)
	chen.input_enabled = true
	state = ""
	_t = 0.0


# ---------------------------------------------------------------- 回去
func near() -> bool:
	return state == "" and chen.visible and chen.input_enabled and absf(chen.position.x - _door.x) <= NEAR


func _unhandled_input(event: InputEvent) -> void:
	if state != "" or DevWarp.visible or not near():
		return
	var key := event as InputEventKey
	var click := event as InputEventMouseButton
	if key != null and key.pressed and not key.echo and key.keycode in [KEY_E, KEY_F] \
			or click != null and click.pressed and click.button_index == MOUSE_BUTTON_LEFT and tag.get_rect().has_point(click.position):
		_ask = true
		get_viewport().set_input_as_handled()


func _start() -> void:
	state = "walk"
	_t = 0.0
	chen.input_enabled = false
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists(there):
		ResourceLoader.load_threaded_request(there)


## 走到门洞正中站住。
func _walk() -> void:
	var left := _door.x - chen.position.x
	if absf(left) > maxf(chen.stop_distance(), 2.0) and _t < 1.2:
		chen.auto_dir = signf(left)
		return
	chen.auto_dir = 0.0
	if chen._vel > 0.0:
		return
	if absf(left) > 0.5:
		chen.position.x += clampf(left, -1.0, 1.0)
		chen._snap()
		return
	chen.set_process(false)           # 这几个场景里空格是「自己一直走」，散的时候别被它带走
	_wear()
	state = "melt"
	_t = 0.0
	_sound("res://audio/sfx/engine_try.wav")


func _melt(delta: float) -> void:
	var u := minf(_t / MELT, 1.0)
	var row := roundf(lerpf(14.0, 106.0, u))
	_gone(row)
	if u < 0.92:
		_dots.puff(chen.position + Vector2(0, row - 94.0), 13.0, 46.0, delta)
	veil.modulate.a = smoothstep(0.74, 1.0, u)
	if u >= 1.0:
		chen.visible = false
	if _t >= MELT + HOLD:
		_leave()


func _leave() -> void:
	var next: PackedScene = null
	if ResourceLoader.exists(there):
		next = (load(there) if DisplayServer.get_name() == "headless" else ResourceLoader.load_threaded_get(there)) as PackedScene
	if next != null and next.can_instantiate():
		get_tree().set_meta(ENTRY, "back:" + id)
		_old = scene.get_instance_id()
		AUDIO_FADE.release(scene, 0.6)
		if get_tree().change_scene_to_packed(next) == OK:
			state = "gone"
			return
		get_tree().remove_meta(ENTRY)
	push_warning("折跃没成，人留在原地")
	state = "fail"
	_t = 0.0
	chen.visible = true
	_sound("res://audio/sfx/engine_fail.wav")


func _fail() -> void:
	veil.modulate.a = 1.0 - smoothstep(0.0, 0.5, _t)
	_gone(roundf(lerpf(106.0, 14.0, smoothstep(0.1, 0.8, _t))))
	if _t >= 0.8:
		_free()


## 白布和提示马上收，响着的那一声放完再走。
func _quit() -> void:
	state = "quit"
	tag.hide()
	veil.hide()
	if not _bang.playing:
		queue_free()


# ---------------------------------------------------------------- 主角散开、聚拢
func _wear() -> void:
	if chen.hero != null and _skin == null:
		_skin = chen.hero._light.shader
		chen.hero._light.shader = DEPART.melt(_skin)


func _bare() -> void:
	if _skin != null:
		chen.hero._light.shader = _skin
		_skin = null


## 从头往下散到第几行了。水里的倒影跟着淡。
func _gone(row: float) -> void:
	if _skin != null:
		chen.hero._light.set_shader_parameter("gone", row)
	else:
		chen.modulate.a = 1.0 - inverse_lerp(14.0, 106.0, row)
	if _spot.has("wet"):
		var mirror: CanvasItem = scene.find_child("ChenReflection", true, false)
		mirror.modulate.a = 1.0 - inverse_lerp(14.0, 106.0, row)


# ---------------------------------------------------------------- 机器
func _build() -> void:
	machine.name = "折跃机"
	front.name = "折跃机前"
	for part: Node2D in [machine, front]:
		part.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		scene.add_child(part)
	var ground: Sprite2D = null
	if _spot.has("wet"):              # 芦苇地的地面是一片浅水：站在水里，前面还有一层脚踝高的水面盖着
		machine.z_index = -5
		front.z_index = 1
	else:
		ground = scene.get_node("Main/Sprite")
		scene.move_child(machine, scene.get_node("Main").get_index())
		scene.move_child(front, chen.get_index() + 1)
	_door = Vector2(_spot.door, _foot())
	for n: String in ["机身", "闲", "灯晕", "灯", "前框", "起动"]:
		var p := Sprite2D.new()
		p.name = n
		p.centered = false
		p.position = -Vector2(DOOR)
		var ahead := n in ["前框", "起动"]
		p.texture = _cut(n, ground if ahead else null)
		p.hframes = p.texture.get_width() / SIZE.x
		(front if ahead else machine).add_child(p)
		_pic[n] = p
	var light := _light(Hero.light_for(_spot.light))
	_pic["机身"].material = light
	_pic["前框"].material = light
	var glow := CanvasItemMaterial.new()
	glow.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_pic["灯晕"].material = glow
	for n: String in ["灯", "灯晕"]:
		_pic[n].visible = _spot.has("lamp")
	if _spot.has("wet"):
		_mirror()
	scene.add_child(_dots)            # 光点按场景的坐标飘，不跟着机器挪
	if _spot.has("wet"):
		_dots.z_index = 2
	else:
		scene.move_child(_dots, front.get_index() + 1)
	_put()


## 底座踩在它底下最低的那一行上，高出来的地面盖住它。
func _foot() -> float:
	if _spot.has("wet"):
		return chen.ground_fn.call(float(_spot.door)) + 6.0
	var low := -INF
	for dx in range(BASE.x, BASE.y + 1):
		low = maxf(low, roundf(chen.ground_fn.call(float(_spot.door + dx))))
	return low + 1.0


## 去掉那根电线。画在主角前面的，还要让开地面那层的草和石头。
func _cut(n: String, ground: Sprite2D) -> Texture2D:
	var pic: Texture2D = load(PICS + n + ".png")
	var im := pic.get_image()
	if im.is_compressed():
		im.decompress()
	im.convert(Image.FORMAT_RGBA8)
	var soil: Image = null
	var from := Vector2.ZERO
	if ground != null:
		soil = ground.texture.get_image()
		if soil.is_compressed():
			soil.decompress()
		from = _door - Vector2(DOOR) - ground.position + (ground.region_rect.position if ground.region_enabled else Vector2.ZERO)
	for cell in im.get_width() / SIZE.x:
		im.fill_rect(Rect2i(WIRE.position + Vector2i(cell * SIZE.x, 0), WIRE.size), Color(0, 0, 0, 0))
		if soil == null:
			continue
		for y in range(SIZE.y - 24, SIZE.y):
			for x in SIZE.x:
				var at := Vector2i(posmod(int(from.x) + x, soil.get_width()), int(from.y) + y)
				if at.y >= soil.get_height() or at.y >= 0 and soil.get_pixelv(at).a > 0.5:
					im.set_pixel(cell * SIZE.x + x, y, Color(0, 0, 0, 0))
	return ImageTexture.create_from_image(im)


func _light(card: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = LIGHT
	m.set_shader_parameter("on", not card.is_empty())
	m.set_shader_parameter("amb", Color(str(card.get("amb", "#ffffff"))))
	m.set_shader_parameter("amb_amt", float(card.get("amb_amt", 0.0)))
	m.set_shader_parameter("key_col", Color(str(card.get("key", "#ffffff"))))
	m.set_shader_parameter("key_amt", float(card.get("key_amt", 0.0)))
	var d: Array = card.get("dir", [0.7, -0.7])
	m.set_shader_parameter("key_dir", Vector2(d[0], d[1]))
	m.set_shader_parameter("band", int(card.get("band", 2)))
	m.set_shader_parameter("shade", float(card.get("shade", 0.0)))
	return m


## 水里的倒影，和主角的倒影同一个画法。
func _mirror() -> void:
	const REED := preload("res://scripts/reed_field.gd")
	var p := Sprite2D.new()
	p.name = "倒影"
	p.centered = false
	p.flip_v = true
	p.texture = _pic["机身"].texture
	p.position = Vector2(-DOOR.x, DOOR.y - SIZE.y)
	p.z_index = -1
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = REED.REFL_SHADER
	m.set_shader_parameter("tint", REED.REFL_TINT)
	m.set_shader_parameter("tint_amt", REED.REFL_TINT_AMT)
	m.set_shader_parameter("wobble", REED.REFL_WOBBLE)
	m.set_shader_parameter("y0", 0.0)
	m.set_shader_parameter("hh", 1.0)
	m.set_shader_parameter("alpha", REED.REFL_ALPHA)
	p.material = m
	machine.add_child(p)


## 场景左右一圈一圈重来，机器总在离主角最近的那一圈。换圈的时候离主角半圈远，在屏幕外面。
func _put() -> void:
	if _spot.has("loop"):
		_door.x = _spot.door + _spot.loop * roundf((chen.position.x - _spot.door) / _spot.loop)
	machine.position = _door
	front.position = _door


func _show() -> void:
	if state == "":
		_put()
	var lit := state in ["come", "walk", "melt", "fail"]
	front.visible = lit and state != "come" and absf(chen.position.x - _door.x) <= NEAR
	_pic["起动"].frame = int(_clock / 0.1) % 2
	var i := int(fmod(_clock, REST) / 0.16)
	_pic["闲"].visible = not lit and i < _pic["闲"].hframes
	if _pic["闲"].visible:
		_pic["闲"].frame = i
	tag.visible = near()
	if tag.visible:
		tag.text = I18n.row_text(HINT)
		var mid := cam.position
		tag.under(_door.x - mid.x + 240.0, _door.y - mid.y + 135.0)


func _sound(path: String) -> void:
	if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(path):
		return
	_bang.stream = load(path)
	_bang.play()
