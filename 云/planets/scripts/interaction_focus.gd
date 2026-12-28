extends Node2D
## 只读各处自己的交互判定。世界里的框跟物件走，字牌在头顶以上，避免遮脸。
const TEXT := preload("res://planets/scripts/steal_text.gd")
const GOLD := Color("ffd486")
const LIGHT := Color("fff0be")
const INK := Color("352132")
var box := Rect2()
var key := ""
var badge := Rect2()
var glint := Vector2.INF
var pulse := 0
var caption: Label
var ladder := ""

func _feet(at: Vector2, w: float, h: float) -> Rect2:
	return Rect2(at - Vector2(w * 0.5, h), Vector2(w, h))

func _action_box(a: Dictionary, pos: Vector2) -> Rect2:
	var at: Vector2 = a.pos
	if absf(a.other.y-pos.y) <= 24 and (absf(at.y-pos.y) > 24 or absf(a.other.x-pos.x) < absf(at.x-pos.x)):
		at = a.other
	if a.get("run") == "tap": return a.by.tap_rect()
	return _feet(at, 24, 26)

func _select(text: String, rect := Rect2()) -> String:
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
			if msg != "": return _select(msg, line.focus_rect())
		return ""
	if area.has_node("拉坯") and area.get_node("拉坯").quiet(): return ""
	if p.state == "ground" and not p.carried and p.regrab_t <= 0.0 and not (p.axis() != 0 and area.is_stairs(p.on_path)):
		if not area.ladder_at(p.position, -1).is_empty(): ladder = m.word("hint_ladder_up")
		elif not area.ladder_at(p.position, 1).is_empty(): ladder = m.word("hint_ladder")
	if not a.is_empty():
		if a.kind != "" and p.state != "ground": return ""
		if a.get("hide_prompt", false): return m.word(bridge)
		if a.get("run") == "tap" and a.kind == "拧拧看": action = m.word("hint_tap")
		if bridge in ["bridge_hold", "bridge_light"]: action = m.word(bridge)
		return _select(action, _action_box(a, p.position))
	if not d.is_empty() and p.state != "air": return _select(action, _feet(d.pos, 34, 52))
	var way: Dictionary = m.gate_now()
	if not way.is_empty():
		var g: Dictionary = way.gate
		var goal: String = "E  " + m.word(g.goal) if m.words.has(g.goal) else m.word("hint_in_e" if g.dir < 0 else "hint_out_e")
		if p.axis() != 0: goal = m.word("hint_stop") + "  " + goal
		return _select(goal, _feet(g.pos, 32, 42))
	if area.town and p.state == "ground" and not p.carried:
		var id: String = area.town.door_at(f)
		var entering := id != ""
		if not entering and area.ladder_at(p.position, 1).is_empty(): id = area.town.way_out(f)
		if id != "":
			for at: Vector2 in area.town.houses[id].doors:
				if absf(at.x-f.x) <= 12 and absf(at.y-f.y) < 6:
					return _select("E  " + m.word("hint_enter").trim_prefix("↑ ") if entering else m.word("hint_leave"), _feet(at, 34, 50))
	var extra := ""
	for source: Node in m.hint_sources():
		var lines: PackedStringArray = source.hints()
		if lines.is_empty(): continue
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
		if source.has_method("focus_rect") and lines[0] != m.word("bag_full"): box = source.focus_rect()
		return "   ".join(lines)
	if bridge != "": return m.word(bridge)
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
	box = Rect2()
	glint = Vector2.INF
	ladder = ""
	pulse = roundi(sin(m.clock * 4.0))
	queue_redraw()
	var p: Node2D = m.player
	if m.busy or p.frozen or p.stun > 0 or get_tree().paused:
		caption.hide()
		return
	var say := _local(m, a, d, action)
	var shop := m.ui.get_node_or_null("镇上买卖") as Node
	if shop and shop.pid == "":
		var who: Node2D = shop.nearby()
		if who:
			var names: Dictionary = m.eco.who(shop.OWNERS[who.spec.name]).get("name", {})
			var person: String = names.get(["zh", "en", "fr"][m.lang], who.spec.name)
			var talk: String = m.word("hint_talk") % person
			if say == "" or say == m.word("hint_coat_open"):
				say = _select(talk, _feet(who.position, 40, 58))
			else: say += "   " + talk
	if not p.locked and not p.hands and not p.carried: _preview(m)
	if ladder != "": say += ("   " if say != "" else "") + ladder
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
	caption.position = Vector2(clampf(roundf(x - caption.size.x / 2), 4, m.VIEW.x - caption.size.x - 4),
		clampf(roundf(y - caption.size.y), 4, m.VIEW.y - caption.size.y - 4))
	badge = caption.get_rect()
	key = say.left(1) if say.left(1) in ["E","F","↑","↓","B"] and say.substr(1,1) == " " else ""

func _draw() -> void:
	if glint.is_finite():
		var pt := glint + Vector2(0, pulse)
		draw_rect(Rect2(pt - Vector2(2,2), Vector2(5,5)), INK)
		draw_rect(Rect2(pt - Vector2(3,0), Vector2(7,1)), GOLD)
		draw_rect(Rect2(pt - Vector2(0,3), Vector2(1,7)), GOLD)
		draw_rect(Rect2(pt - Vector2.ONE, Vector2(3,3)), LIGHT)
	if not caption or not caption.visible: return
	if box.has_area():
		var r := box.grow(2 + pulse)
		for corner in [r.position, r.end - Vector2.ONE, Vector2(r.position.x,r.end.y-1), Vector2(r.end.x-1,r.position.y)]:
			var dir: Vector2 = (r.get_center() - corner).sign()
			for axis in [Vector2.RIGHT, Vector2.DOWN]:
				var line := Rect2(Vector2(corner).min(corner + dir * axis * 5), Vector2.ONE + axis * 5)
				draw_rect(line.grow(1), Color("552c2aaa"))
				draw_rect(line, LIGHT)
		var point := Vector2(roundf(box.get_center().x), r.position.y - 6)
		for i in 4: draw_rect(Rect2(point + Vector2(i-3,i), Vector2(7-2*i,1)), GOLD)
	if key != "":
		var w := roundf(TEXT.font().get_string_size(key, HORIZONTAL_ALIGNMENT_LEFT, -1, TEXT.SIZE).x)
		var at := badge.position + Vector2(6, 2)
		draw_rect(Rect2(at - Vector2(3,0), Vector2(w+6,16)), GOLD)
		draw_string(TEXT.font(), at + Vector2(0, roundf(TEXT.font().get_ascent(TEXT.SIZE))), key, HORIZONTAL_ALIGNMENT_LEFT, -1, TEXT.SIZE, INK)
