extends Node2D
## 晒场西头的旧折跃机，折跃商人那台：站到跟前按 E，去奥斯卡星折跃站；从那头回来，也从这台里跌出来。不收钱，问票价还是找她（F）。
## 去：先停当（在追、在偷、端着面、变着身都不行，和客栈睡觉一样，不出提示），走到门洞正中，光从地上升起来把人盖住，散成光点，画面白掉 → 存档 → 写标记 → 换场景。
##   哪一步不成（那边的场景读不进来、档没写成），白的退掉，光幕落下来，人还在门洞里。
## 回：那头写 set_meta(&"sand_from_oscar", true) 再开 sand_town.tscn。这里读完就删，把同一段倒着放，人往前跌两步。时段、钱、包都是存档里的。
## 图是 tools/warp/make.py 画的，尺寸和字在 data/warp.json。main.gd 的 load_area() 里建，没有晒场的地图自己走掉。

const DATA := "res://planets/data/warp.json"
const THERE := "res://planets/scenes/oscar_terminal.tscn"
const ENTRY := &"oscar_terminal_entry"          # 写给折跃站：从哪个口进去
const BACK := &"sand_from_oscar"                # 折跃站写给这边：从机器里出来
const BLOCK := "sand_shaichang/晒场左"
const BEAT := 0.07                               # 光幕一格几秒
const UP := 8                                    # 光幕：0～7 升，8～11 盖满了晃，12～19 散成光点
const HOLD := 12
const END := 20
const REST := 5.0                                # 平时隔几秒亮一回
const STEP_OUT := 20.0                           # 回来往前跌多远

var area: Node2D
var main: Node
var book: Dictionary
var there := THERE                               # 自测换成打不开的，看退不退得回来
var state := ""                                  # "" 平时 / in 走进去 / go 起动 / fail 退回来 / back 回来 / out 往外跌
var trips := 0                                   # 走成了几趟（自测看）
var _at := Vector2.ZERO                          # 门洞正中，脚底
var _pic := {}
var _t := 0.0
var _clock := 0.0
var _was := Color.BLACK
var _next: PackedScene
var _bang := AudioStreamPlayer.new()

func _ready() -> void:
	name = "折跃机"
	area = get_parent() as Node2D
	main = area.main
	if not area.nodes.has(BLOCK) or not ResourceLoader.exists("res://planets/art/newlook/warp/机身.png"):
		_bang.free()
		queue_free()
		return
	book = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	var home: Vector2 = area.v(area.nodes[BLOCK]) - Vector2(964, 10)      # 镇坐标的原点
	_at = home + Vector2(book["门"][0], book["门"][1])
	var z: int = area.chen_z - int(area.town.Z.player)
	for n: String in ["影", "机身", "闲", "灯晕", "灯", "光幕", "前框", "起动"]:
		var p := Sprite2D.new()
		p.name = n
		p.centered = false
		p.texture = load(book["图"][n].pic)
		p.hframes = int(book["图"][n].cells)
		p.position = home + Vector2(book.at[0], book.at[1])
		p.z_index = z + int(area.town.Z.front if n in ["光幕", "前框", "起动"] else area.town.Z.out_prop)
		if n == "灯晕":
			var glow := CanvasItemMaterial.new()
			glow.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
			p.material = glow
		add_child(p)
		_pic[n] = p
	_bang.bus = "SFX"
	_bang.volume_db = -8.0
	add_child(_bang)
	_show()
	if get_tree().has_meta(BACK):
		get_tree().remove_meta(BACK)
		_arrive.call_deferred()                   # 等 main 把人放好、镜头对好

# ---------------------------------------------------------------- 站到跟前
func near() -> bool:
	if state != "" or main.busy: return false
	var p: CharacterBody2D = main.player
	if p.state != "ground" or p.locked or p.frozen or p.hands or p.brim or p.stun > 0.0 or p.look.disguised() or not main.day._quiet() or _hunted(): return false
	var off: Vector2 = p.feet() - _at
	return absf(off.x) < 18.0 and absf(off.y) < 8.0

## 有人正认出她、正追着（law.gd 也这么看）
func _hunted() -> bool:
	for o in main.patrols:
		if is_instance_valid(o) and (o.state == o.ALERT or o.state == o.CHASING): return true
	for o in main.people.law.police():
		if o.state == o.WHISTLE: return true
	return false

func hints() -> PackedStringArray:
	return PackedStringArray([str(book["词"][main.lang])]) if near() else PackedStringArray()

func focus_rect() -> Rect2:
	return Rect2(_at - Vector2(17, 68), Vector2(34, 68))

func _physics_process(_dt: float) -> void:
	if state == "" and near() and main.player.axis() == 0 and main.player.tapped("interact"): _start()
	elif state == "in": _walk_in()
	elif state == "out": _walk_out()

func _process(dt: float) -> void:
	_clock += dt
	if state in ["in", "go", "fail", "back", "out"]: _t += dt
	match state:
		"go": _go()
		"fail": _fail()
		"back": _back()
	_show()

# ---------------------------------------------------------------- 去
func _start() -> void:
	var p: CharacterBody2D = main.player
	main.busy = true
	p.frozen = true
	state = "in"
	_t = 0.0
	_next = null
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists(there): ResourceLoader.load_threaded_request(there)

## 走到门洞正中站住
func _walk_in() -> void:
	var p: CharacterBody2D = main.player
	var left: float = _at.x - p.position.x
	if absf(left) > 2.0 and _t < 0.9:
		p.lead = int(signf(left))
		p.velocity.x = clampf(p.velocity.x, -60.0, 60.0)
		return
	p.lead = 0
	p.velocity.x = 0.0
	p.position.x = _at.x
	state = "go"
	_t = 0.0
	_was = main.fade.color
	_sound("res://audio/sfx/engine_try.wav")

func _go() -> void:
	var k := int(_t / BEAT)
	main.player.visible = k < UP
	main.fade.color = Color.WHITE
	main.fade.modulate.a = smoothstep(16.0, 21.0, _t / BEAT)
	if _t / BEAT < 22.0: return
	state = "gone"
	if not _leave(): _undo()

## 存好、写好标记、换过去。成了返回 true，这张场景这一帧完就没了
func _leave() -> bool:
	if not ResourceLoader.exists(there): return false
	_next = (load(there) if DisplayServer.get_name() == "headless" else ResourceLoader.load_threaded_get(there)) as PackedScene
	if _next == null or not _next.can_instantiate(): return false
	main.save_game()
	if not _saved(): return false
	get_tree().set_meta(ENTRY, "warp")
	if get_tree().change_scene_to_packed(_next) != OK:
		get_tree().remove_meta(ENTRY)
		return false
	trips += 1
	return true

## 档真的写进去了：读回来，包和钱对得上才走
func _saved() -> bool:
	if main.save_to == "" or main.eco == null: return true
	return main.SAVE.read(main.save_to).get("economy") == JSON.parse_string(JSON.stringify(main.eco.to_save()))

func _undo() -> void:
	push_warning("折跃没成，人留在原地")
	state = "fail"
	_t = 0.0
	_sound("res://audio/sfx/engine_fail.wav")

## 白的退掉，光幕落下去，人还在门洞里
func _fail() -> void:
	main.fade.modulate.a = 1.0 - smoothstep(0.0, 4.0, _t / BEAT)
	main.player.visible = _t / BEAT >= 4.0
	if _t / BEAT < 4.0 + UP: return
	_free()

func _free() -> void:
	var p: CharacterBody2D = main.player
	state = ""
	_t = 0.0
	p.lead = 0
	p.visible = true
	p.frozen = false
	main.busy = false
	main.fade.modulate.a = 0.0
	main.fade.color = _was

# ---------------------------------------------------------------- 回
func _arrive() -> void:
	var p: CharacterBody2D = main.player
	p.place(_at + Vector2(0, -1))
	p.facing = 1
	p.visible = false
	p.frozen = true
	main.busy = true
	main.snap_cam()
	_was = main.fade.color
	main.fade.color = Color.WHITE
	main.fade.modulate.a = 1.0
	state = "back"
	_t = 0.0
	_show()

func _back() -> void:
	var k := _t / BEAT
	main.fade.modulate.a = 1.0 - smoothstep(1.0, 6.0, k)
	main.player.visible = _cell() < UP
	if k < 1.0 + END: return
	state = "out"
	_t = 0.0
	_sound("res://audio/sfx/drop_in.wav")

## 往前跌两步，站住了才还给玩家
func _walk_out() -> void:
	var p: CharacterBody2D = main.player
	var left: float = _at.x + STEP_OUT - p.position.x
	p.lead = 1 if left > 3.0 and _t < 0.8 else 0
	if p.lead == 0 and absf(p.velocity.x) < 1.0 and p.state == "ground" or _t > 1.6: _free()

# ---------------------------------------------------------------- 画
## 光幕放到第几格，-1 = 没有
func _cell() -> int:
	var k := int(_t / BEAT)
	match state:
		"go": return mini(k, END - 1)
		"gone": return END - 1
		"fail": return UP + k if k < 4 else maxi(UP - 1 - (k - 4), 0)
		"back": return clampi(END - k, 0, END - 1)      # 光点聚回来，盖满，再落下去
	return -1

func _show() -> void:
	var k := _cell()
	var lit := k >= 0
	if main.air and main.air.mats.has("world"):
		for n in ["影", "机身", "前框"]: _pic[n].material = main.air.mats.world
	_pic["光幕"].visible = lit
	_pic["前框"].visible = lit                          # 人在门洞里：帽檐、触手伸出去的那点藏到柱子后头
	_pic["起动"].visible = lit
	if lit:
		_pic["光幕"].frame = k
		_pic["起动"].frame = int(_t / 0.1) % 2
	var i := int(fmod(_clock, REST) / 0.16)
	_pic["闲"].visible = not lit and i < 8
	if i < 8: _pic["闲"].frame = i
	var dusk: bool = main.light_part() == "evening"
	_pic["灯"].visible = dusk
	_pic["灯晕"].visible = dusk

func _sound(path: String) -> void:
	if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(path): return
	_bang.stream = load(path)
	_bang.play()
