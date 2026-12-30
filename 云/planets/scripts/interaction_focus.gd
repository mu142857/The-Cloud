extends Node2D
## 选中和点击共用各处自己的交互判定。世界里的框跟物件走，字牌在头顶以上，避免遮脸。
const TEXT := preload("res://planets/scripts/steal_text.gd")
const GOLD := Color("ffd486")
const LIGHT := Color("fff0be")
const INK := Color("352132")
var box := Rect2()
var main: Node
var command := ""
var buttons: Array[Dictionary] = []
var pending := {}
var pressing := false
var moving_hold := Callable()
var climbing := ""
var pressed_at := Vector2.ZERO
var badge := Rect2()
var glint := Vector2.INF
var pulse := 0
var caption: Label
var ladder := ""
const PAD := Vector4(9, 3, 8, 2)
var hang := false
var tip := -1
var inks := KeyTag.DUSK
var _dressed: Label
var _bell_exit := Rect2()
var _bell_cue := false
var _in_tub := false
var _tub_input := 0.0

## 框和键帽用 key_tag.gd 那一套。奥斯卡星把 hang 打开：牌子挂到东西脚下，上沿的小尖指着它。
func _dress() -> void:
	_dressed = caption
	inks = KeyTag.NIGHT if hang else KeyTag.DUSK
	caption.add_theme_stylebox_override("normal", KeyTag.plate(inks, PAD))
	caption.add_theme_color_override("font_color", inks.ink)

func _feet(at: Vector2, w: float, h: float) -> Rect2:
	return Rect2(at - Vector2(w * 0.5, h), Vector2(w, h))

func _action_box(a: Dictionary, pos: Vector2) -> Rect2:
	var at: Vector2 = a.pos
	if a.has("speaker"): return _feet(a.speaker, 41, 35)
	# 西头从脚边的桩子一直到粗绳上的活套都能按。打完结再点同一处叫葱爷。
	if a.has("spec") and (a.spec.has("tie") or a.spec.has("call")):
		return Rect2(at - Vector2(12, 73), Vector2(52, 76))
	if absf(a.other.y-pos.y) <= 24 and (absf(at.y-pos.y) > 24 or absf(a.other.x-pos.x) < absf(at.x-pos.x)):
		at = a.other
	if a.get("by") and a.by.has_method("action_rect_at"): return a.by.action_rect_at(a.run)
	if a.get("run") == "tap": return a.by.tap_rect()
	if a.get("run") == "brake": return a.by.brake_rect()
	return _feet(at, 24, 26)

func _select(text: String, rect := Rect2(), cmd := "interact") -> String:
	command = cmd
	box = rect
	return text

func _local(m: Node, a: Dictionary, d: Dictionary, action: String) -> String:
	var p: Node2D = m.player
	var area: Node = m.area
	var f: Vector2 = p.feet()
	var bridge: String = area.get_node("Tether").bridge_hint() if area.has_node("Tether") else ""
	if p.hands and area.has_node("看包"): return "   ".join(area.get_node("看包").hints())
	if p.locked:
		if bridge != "": return m.word(bridge)
		if area.has_node("排队的罐子"):
			var line := area.get_node("排队的罐子")
			var msg := "   ".join(line.hints())
			if msg != "": return _select(msg, line.focus_rect(), "" if msg == m.word("bag_full") else "interact")
		return ""
	if area.has_node("拉坯") and area.get_node("拉坯").quiet(): return ""
	if p.state == "ground" and not p.carried and p.regrab_t <= 0.0 and not (p.axis() != 0 and area.is_stairs(p.on_path)):
		if not area.ladder_at(p.position, -1).is_empty(): ladder = m.word("hint_ladder_up")
		elif not area.ladder_at(p.position, 1).is_empty(): ladder = m.word("hint_ladder")
	if not a.is_empty():
		if a.kind != "" and p.state != "ground": return ""
		if a.has("speaker") and a.reel.state == "refuse": return ""
		if a.get("hide_prompt", false):
			if bridge == "bridge_now": return _select(m.word(bridge), _action_box(a, p.position), "action")
			return m.word(bridge)
		if a.get("run") == "tap" and a.kind == "拧拧看": action = m.word("hint_tap")
		if bridge in ["bridge_hold", "bridge_light"]: action = m.word(bridge)
		return _select(action, _action_box(a, p.position), "action" if action.begins_with("E ") or bridge == "bridge_light" else "")
	if not d.is_empty() and p.state != "air": return _select(action, _feet(d.pos, 34, 52), "door" if m.allowed(d.requires) and m.area_exists(d.to) else "")
	var way: Dictionary = m.gate_now()
	if not way.is_empty():
		var g: Dictionary = way.gate
		var goal: String = "E  " + m.word(g.goal) if m.words.has(g.goal) else m.word("hint_in_e" if g.dir < 0 else "hint_out_e")
		if p.axis() != 0: goal = m.word("hint_stop") + "  " + goal
		return _select(goal, g.get("focus_rect", _feet(g.pos, 32, 42)), "interact" if p.axis() == 0 else "")
	if area.town and p.state == "ground" and not p.carried:
		var id: String = area.town.door_at(f)
		var entering := id != ""
		if not entering and area.ladder_at(p.position, 1).is_empty(): id = area.town.way_out(f)
		if id != "":
			for at: Vector2 in area.town.houses[id].doors:
				if absf(at.x-f.x) <= 12 and absf(at.y-f.y) < 6:
					if not entering and id == "sand_ji_x3/bie" and area.has_node("老瘪的铃"):
						var bell: Node2D = area.get_node("老瘪的铃")
						_bell_cue = true
						var exit := _feet(at, 34, 38)
						if bell.near():
							_bell_exit = exit
							return _select(bell.hints()[0], bell.focus_rect())
						return _select(m.word("hint_leave"), exit, "down")
					return _select("E  " + m.word("hint_enter").trim_prefix("↑ ") if entering else m.word("hint_leave"), _feet(at, 34, 50), "interact" if entering else "down")
	var extra := ""
	for source: Node in m.hint_sources():
		var lines: PackedStringArray = source.hints()
		if lines.is_empty(): continue
		if lines[0] == m.word("bag_full"): return lines[0]
		if source == m.people.law:
			var table: Dictionary = source.table_here()
			if not table.is_empty(): return _select(lines[0], table.rect)
			var stall: Dictionary = source.stall_here()
			if not stall.is_empty():
				return _select(m.word("hint_water") if stall.owner == "water_seller" else lines[0], _feet(Vector2(stall.at, stall.y), 36, 56))
			if is_instance_valid(source.scale) and source.scale.near_jar():
				return _select(m.word("hint_jar_pick") if lines[0] == m.word("hint_pick") else lines[0], source.scale.jar_rect())
		if source.name == &"看包":
			if not lines.has(m.word("hint_pick")):
				extra = lines[0]
				continue
			return _select(m.word("hint_pick"), source.pick_rect())
		command = "interact"
		if source == area.gou or source in area.unders:
			command = "down" if source != area.gou and source.riding() else "up"
			if command == "up" and (p.axis() != 0 or not area.ladder_at(p.position, -1).is_empty()): continue
		_bell_cue = source.name in [&"老瘪的铃", &"缸婆的铃"]
		if source.has_method("focus_rect"): box = source.focus_rect()
		return "   ".join(lines)
	if bridge != "": return m.word(bridge)
	if extra != "": command = "bag"
	return extra

## 提前一小段看见亮点，够不到时绝不显示 E。只指还在的罐子、未开的水嘴。
func _preview(m: Node) -> void:
	var scale_gate: Node = m.people.law.scale
	if not is_instance_valid(scale_gate): return
	var f: Vector2 = m.player.feet()
	var rect := Rect2()
	if scale_gate._jar_here() and f.distance_squared_to(scale_gate._jar_at()) < 90 * 90:
		rect = scale_gate.jar_rect()
	else:
		for a: Dictionary in scale_gate.acts:
			if a.run == "tap" and not m.flag(a.flag) and f.distance_squared_to(a.pos) < 90 * 90:
				rect = scale_gate.tap_rect()
	if rect.has_area() and rect != box:
		glint = (Vector2(rect.get_center().x, rect.position.y - 6) - m.area.origin).round()

func refresh(m: Node, a: Dictionary, d: Dictionary, action: String) -> void:
	caption = m.prompt
	if caption != _dressed: _dress()
	_bell_exit = Rect2()
	_bell_cue = false
	box = Rect2()
	glint = Vector2.INF
	ladder = ""
	buttons.clear()
	command = ""
	pulse = roundi(sin(m.clock * 4.0))
	queue_redraw()
	var p: Node2D = m.player
	if m.busy or p.frozen or p.stun > 0 or get_tree().paused:
		caption.hide()
		return
	# 漂完全程要二十秒。看过一次就让出画面，动鼠标再显示，仍可直接点她坐的盆。
	var tub: bool = p.carried and m.area.unders.any(func(u): return u.riding())
	var local := _select(m.word("hint_tub_off"), Rect2(), "down") if tub else _local(m, a, d, action)
	if tub and not _in_tub: _tub_input = m.clock
	_in_tub = tub
	caption.self_modulate.a = 1.0 - smoothstep(2.2, 2.65, m.clock - _tub_input) if tub else 1.0
	if local != "" and command != "bag":
		_part(local, command, Rect2(p.position - Vector2(26, 17), Vector2(52, 27)) if tub else box)
	if _bell_exit.has_area(): _part(m.word("hint_leave"), "down", _bell_exit)
	var shop := m.ui.get_node_or_null("镇上买卖") as Node
	if not tub and shop and shop.pid == "":
		var who: Node2D = shop.nearby()
		if who:
			var names: Dictionary = m.eco.who(shop.OWNERS[who.spec.name]).get("name", {})
			var person: String = names.get(["zh", "en", "fr"][m.lang], who.spec.name)
			var talk: String = m.word("hint_talk") % person
			var merchant := _feet(who.position, 40, 58)
			_part(talk, "talk", merchant, who.get_instance_id())
			if buttons.size() == 1: box = merchant
	if buttons.is_empty() and command == "bag": _part(local, command, box)
	if not p.locked and not p.hands and not p.carried: _preview(m)
	if ladder != "":
		_part(ladder, "climb_up" if ladder == m.word("hint_ladder_up") else "climb_down", Rect2())
	var say := "   ".join(buttons.map(func(part: Dictionary): return part.text))
	if say == "":
		caption.hide()
		return
	if caption.text != say or not caption.visible:
		caption.autowrap_mode = TextServer.AUTOWRAP_OFF
		caption.custom_minimum_size.x = 0
		caption.text = say
		if TEXT.font().get_string_size(say, HORIZONTAL_ALIGNMENT_LEFT, -1, TEXT.SIZE).x > m.VIEW.x - 24:
			caption.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			caption.custom_minimum_size.x = m.VIEW.x - 8
		caption.show()
		caption.reset_size()
	var screen: Vector2 = p.position - m.area.origin
	# 开机关时镜头会先去看远处的路。人和目标仍在原处，别把牌子挤到画面边缘。
	if not Rect2(Vector2.ZERO, m.VIEW).grow(8).has_point(screen):
		caption.hide()
		return
	var x := screen.x
	var y := screen.y - float(p.look.tall()) - 8
	if box.has_area():
		box.position = (box.position - m.area.origin).round()
		x = box.get_center().x
		y = minf(y, box.position.y - 12)
	caption.position = _badge_at(Vector2(x, y), caption.size, screen, p.look.tall(), m.VIEW)
	tip = -1
	if hang and box.has_area():
		var line: float = (p.feet().y if p.state == "ground" else box.end.y + m.area.origin.y) - m.area.origin.y
		caption.position = Vector2(clampf(roundf(x - caption.size.x * 0.5), 4, m.VIEW.x - 4 - caption.size.x), minf(roundf(line + 7), m.VIEW.y - 2 - caption.size.y))
		tip = clampi(roundi(x - caption.position.x), 6, int(caption.size.x) - 7)
	badge = caption.get_rect()
	var left := badge.position.x + PAD.x
	var gap := _width("   ")
	var margin := minf(5.0, floorf(gap * 0.5))
	for part in buttons:
		var width := _width(part.text)
		part.hit = Rect2(left - margin, badge.position.y, width + 2 * margin, badge.size.y)
		part.key_at = Vector2(left, badge.position.y + PAD.y)
		left += width + gap

# 暗室梯顶等固定镜头里，头顶可能根本放不下字牌。先让到身旁，长句放脚下。
# 在计算每个按键的点击区之前挪，鼠标和画面始终一致。
static func _badge_at(anchor: Vector2, size: Vector2, feet: Vector2, height: float, view: Vector2) -> Vector2:
	var limit := view - size - Vector2(4, 4)
	var at := (anchor - Vector2(size.x / 2, size.y)).round().clamp(Vector2(4, 4), limit)
	if at.y + size.y > feet.y - height - 6:
		if feet.x + 30 <= limit.x: at.x = ceilf(feet.x + 30)
		elif feet.x - 30 - size.x >= 4: at.x = floorf(feet.x - 30 - size.x)
		else: at.y = minf(ceilf(feet.y + 8), limit.y)
	return at

func _width(s: String) -> float:
	return roundf(TEXT.font().get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, TEXT.SIZE).x)

func _part(text: String, cmd: String, target: Rect2, who := 0) -> void:
	if target.has_area(): target.position = (target.position - main.area.origin).round()
	buttons.append({"text": text, "cmd": cmd, "target": target, "who": who, "hit": Rect2()})

func _hit(at: Vector2) -> Dictionary:
	if not is_instance_valid(caption) or not caption.is_visible_in_tree(): return {}
	for part in buttons:
		if caption.self_modulate.a > .2 and part.hit.has_point(at): return part if part.cmd != "" else {}
	for part in buttons:
		if part.cmd != "" and part.target.has_area() and part.target.grow(3).has_point(at): return part
	return {}

func _ready() -> void:
	process_physics_priority = -10 # 早于 law 的摊位和拾取判定
	get_window().focus_exited.connect(_cancel)

func _notification(what: int) -> void:
	if what == NOTIFICATION_PAUSED: _cancel()

func _cancel() -> void:
	pending = {}
	moving_hold = Callable()
	pressing = false
	climbing = ""
	if is_instance_valid(main) and is_instance_valid(main.player):
		main.player.pointer_tap = ""
		main.player.pointer_hold = ""

func _input(event: InputEvent) -> void:
	if _in_tub and event is InputEventMouseMotion and event.relative.length_squared() > 0: _tub_input = main.clock
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and not event.pressed:
		pressing = false

func _unhandled_input(event: InputEvent) -> void:
	if not event is InputEventMouseButton or event.button_index != MOUSE_BUTTON_LEFT or not event.pressed: return
	var part := _hit(event.position)
	if part.is_empty() or main.busy or main.player.sim_on: return
	pending = {"at": event.position, "cmd": part.cmd, "who": part.who, "text": part.text, "area": main.area.get_instance_id()}
	pressing = true
	pressed_at = main.player.position
	get_viewport().set_input_as_handled()

func _physics_process(_dt: float) -> void:
	var p: CharacterBody2D = main.player
	p.pointer_tap = ""
	# 点梯子只走一段。碰到平台或玩家接手移动就交还控制。
	if climbing != "":
		var manual: bool = p.axis() != 0 or Input.is_action_pressed("up") or Input.is_action_pressed("down") or Input.is_action_pressed("jump")
		var at_end: bool = p.state == "climb" and (p.position.y <= p.ladder.top.y if climbing == "up" else p.position.y >= p.ladder.bottom.y)
		if p.state != "climb" or p.frozen or p.stun > 0 or main.busy or manual or at_end:
			climbing = ""
		p.pointer_hold = climbing
	elif not moving_hold.is_null():
		# 被机关带着走的那段只认原机关，松手、被吹开、碰到头都算结束。
		if not pressing or main.busy or not moving_hold.is_valid() or not moving_hold.call():
			moving_hold = Callable()
			p.pointer_hold = ""
	elif not pressing or main.busy or p.position.distance_to(pressed_at) > 32:
		p.pointer_hold = ""
	if pending.is_empty(): return
	var click := pending
	pending = {}
	if main.busy or p.sim_on or p.frozen or Engine.get_physics_frames() <= p.consumed_until: return
	if not main.area or main.area.get_instance_id() != click.area or p.position.distance_to(pressed_at) > 4.0: return
	# 重新问一遍，防止按下时摊主刚收摊、物品换手，或镜头已经切走。
	main._update_prompt()
	var part := _hit(click.at)
	if part.is_empty() or part.cmd != click.cmd or part.who != click.who or part.text != click.text: return
	match part.cmd:
		"talk":
			var shop: Node = main.ui.get_node("镇上买卖")
			var who: Node2D = shop.nearby()
			if who and who.get_instance_id() == part.who: shop.open(who)
		"action":
			var a: Dictionary = main._act_here()
			if a.is_empty() or Input.is_action_pressed("interact"): return
			p.pointer_hold = "interact"
			main.use_action(a)
			if a.get("by") and a.by.has_method("moving_hold") and a.by.moving_hold():
				moving_hold = a.by.moving_hold
		"door":
			var d: Dictionary = main.area.door_near(p.position)
			if not d.is_empty(): main.use_door(d)
		"climb_up", "climb_down":
			climbing = part.cmd.trim_prefix("climb_")
			p.pointer_hold = climbing
		_:
			p.pointer_tap = part.cmd
			p.pointer_hold = "interact" if part.cmd == "interact" else ""

func _draw() -> void:
	if glint.is_finite():
		var pt := glint + Vector2(0, pulse)
		draw_rect(Rect2(pt - Vector2(2,2), Vector2(5,5)), INK)
		draw_rect(Rect2(pt - Vector2(3,0), Vector2(7,1)), GOLD)
		draw_rect(Rect2(pt - Vector2(0,3), Vector2(1,7)), GOLD)
		draw_rect(Rect2(pt - Vector2.ONE, Vector2(3,3)), LIGHT)
	if not caption or not caption.visible or caption.self_modulate.a < .2: return
	if box.has_area() and not _bell_cue:
		var r := box.grow(2 + pulse)
		for corner in [r.position, r.end - Vector2.ONE, Vector2(r.position.x,r.end.y-1), Vector2(r.end.x-1,r.position.y)]:
			var dir: Vector2 = (r.get_center() - corner).sign()
			for axis in [Vector2.RIGHT, Vector2.DOWN]:
				var line := Rect2(Vector2(corner).min(corner + dir * axis * 5), Vector2.ONE + axis * 5)
				draw_rect(line.grow(1), Color("552c2aaa"))
				draw_rect(line, LIGHT)
		var point := Vector2(roundf(box.get_center().x), r.position.y - 6)
		for i in 4: draw_rect(Rect2(point + Vector2(i-3,i), Vector2(7-2*i,1)), GOLD)
	if tip >= 0: KeyTag.notch(self, badge.position + Vector2(tip, 0), inks)
	var hot := _hit(get_viewport().get_mouse_position())
	for part in buttons:
		if is_same(hot, part):
			var hit: Rect2 = part.hit
			draw_rect(Rect2(hit.position.x, hit.end.y - 1, hit.size.x, 1), GOLD)
		var key: String = part.text.left(1)
		if key not in ["E","F","↑","↓","B"] or part.text.substr(1,1) != " ": continue
		var at: Vector2 = part.key_at
		var wide := KeyTag.cap_width(key)
		draw_rect(Rect2(at - Vector2(1,0), Vector2(_width(key)+2,14)), Color(inks.bg, 1))      # 盖住字牌里原来那个字母
		KeyTag.cap(self, Vector2(at.x if wide > 12 else at.x - 5, badge.position.y + 3), key, inks, false, is_same(hot, part))
