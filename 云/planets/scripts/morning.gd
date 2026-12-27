extends Node2D
## 跟着时辰亮的火：早上的灶火和直烟，傍晚屋里的灯。
## 早上才有的灶火、窗里的亮、刚起的直烟柱，还有大坑二坑烙饼那堆火。人那一段（main.part）是早上才有，出了镜头才来、才走，和换班一个规矩。
## 图和坐标是 云/tools/sand_town/街影/早上.py 出的（art/newlook/morning/，件.json 一行一件），没装的时候什么都不画。
## 往右歪的那几股烟（stream.gd 摆的），一阵风过来再歪一点（wind.gd），早上往回扳直一点、放慢一点，根脚不动。数在 data/day.json「早上的烟」。
## main.gd 的 load_area() 里建。拼图里的同一份在 tools/town_map.py 的 morning()。

const DIR := "res://planets/art/newlook/morning/"
const LAMPS := "res://planets/art/newlook/lamps/"      # 屋里的灯：灯身一直在（时 = 常），火苗和光傍晚一盏一盏亮（时 = 晚，晚 = 天黑到几成点上）。云/tools/sand_town/街影/屋里的灯.py 出的

var area: Node2D
var main: Node
var _all := []                         # {node, rect, cells, sec, lit}
const GLOWS := ["火苗", "灶火", "圆灯", "灶_", "窗_", "早饭火"]
var _bodies: Array[Sprite2D] = []     # 屋里不会亮的（灯身）：用屋里那份材质。这个节点自己不在屋里那几层，air.gd 会当成屋外的
var _round: Array[Sprite2D] = []      # 画里本来就吊着、会晃的圆灯：点亮的那片一行一行跟着 hang.gd 挪，光跟着灯心挪
var _glows: Array[Sprite2D] = []
var _panes := []                      # 墙上亮着的窗：{node, h 哪栋, at 窗心（世界）, open 上回看的时候墙开到几成}
var _swing := []                      # {lamp, face 一行一行画的那层, thing, i 第几件, from 灯顶是那件的第几行, glow, x 光原来在哪}
const DOOR := preload("res://planets/scripts/door.gd")
const WIND := preload("res://planets/scripts/wind.gd")
const EMBER := 0.4                     # 早上过了、火还没收的那一阵，照出来的光留几成
const SWELL := 1.2                     # 灯点着以后，光几秒涨满
const DAWN := "res://planets/art/newlook/lianggou_dawn/"      # 凉沟三家屋里早上那张（光斜的角度不一样），盖在 室内.png 上。云/tools/sand_town/街影/凉沟早上.py 出的
var _rooms := {"sand_lg_kou/cong": "屋_cong", "sand_lg_yao/jie": "屋_jie", "sand_lg_yao/lao": "屋_lao"}
var _dusk := []                        # 傍晚才点的：{node, cells, sec, at 天黑到几成点上, from 从第几格起}
var _old := []                         # 平时就有的烟：{w = stream.gd 的那一条, x = 照哪儿的风, k = 往回扳多少, rect, lit}

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if area.id != "sand":
		queue_free()
		return
	for w: Dictionary in area.stream.wides:
		if str(w.spec.get("layer", "")) != "烟": continue
		var file := str(w.spec.pic).get_file()
		for pair: Array in main.day.book()["早上的烟"]["扳直"]:
			if file.begins_with(str(pair[0])):
				var x: float = w.at.x              # 劈成左右几张的烟，都照最左那张在哪算风，不然歪得不一样，缝会裂开
				if not _old.is_empty() and w.at == _old[-1].w.at + Vector2(_old[-1].w.size.x, 0.0): x = _old[-1].x
				_old.append({"w": w, "x": x, "k": float(pair[1]), "rect": Rect2(w.at, w.size), "lit": main.day.on and _now()})
				break
	name = "早上的火和烟"
	position = area.book.home_at
	var back: int = int(area.stream.z_of.main)
	var wall: int = int(area.chen_z) - int(area.town.Z.player) + int(area.town.Z.wall)
	var tier := {"后": back, "屋里": wall - int(area.town.Z.wall) + int(area.town.Z.in_prop), "墙": wall, "人": int(area.chen_z) - 1, "人上": int(area.chen_z)}      # 后 = 崖和背后那排房子前面，街上的房子后面；墙 = 贴在街上房子的前墙上，摆件和人在它前面；屋里 = 前墙后面，墙化开才看得见
	for dir: String in ([DIR, LAMPS] if main.day.on else [LAMPS]):
		if FileAccess.file_exists(dir + "件.json"): _hang(dir, tier)

func _hang(dir: String, tier: Dictionary) -> void:
	for q: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(dir + "件.json")):
		if not ResourceLoader.exists(dir + str(q["图"]) + ".png"): continue
		var s := Sprite2D.new()
		s.texture = load(dir + str(q["图"]) + ".png")
		if q.has("框"):
			s.region_enabled = true
			s.region_rect = Rect2(q["框"][0], q["框"][1], q["框"][2], q["框"][3])
		s.hframes = int(q["格"])
		s.centered = false
		s.position = area.v(q["在"])
		s.z_index = int(tier[q["层"]])
		if q["加"]:
			var m := CanvasItemMaterial.new()
			m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
			s.material = m
		elif GLOWS.any(func(g: String) -> bool: return str(q["图"]).begins_with(g)): s.material = CanvasItemMaterial.new()      # 自己亮的不跟天色走，air.gd 见了材质就不染
		elif q["层"] == "屋里": _bodies.append(s)
		add_child(s)
		if q["图"] == "圆灯": _round.append(s)
		if q["图"] == "光": _glows.append(s)
		if q.has("房"):                                               # 她进了这屋，跟着前墙一起淡
			var h: Dictionary = area.town.houses.get(str(q["房"]), {})
			if h.has("way") and str(q["图"]).begins_with("窗"):       # 贴在墙上的窗：那一块墙什么时候淡它就什么时候淡，不会墙还在、灯先灭
				var at := Rect2(position + s.position, Vector2(s.region_rect.size if s.region_enabled else s.texture.get_size() / Vector2(s.hframes, 1)))
				_panes.append({"node": s, "h": h, "at": at.get_center(), "open": -1.0})
			else: area.town.fade_with(str(q["房"]), s)
		if q.get("时", "早") == "常": continue
		if q.get("时", "早") == "晚":
			s.hide()
			_dusk.append({"add": bool(q["加"]), "glow": -1.0, "node": s, "cells": int(q["格"]), "sec": float(q["毫秒"]) / 1000.0, "at": float(q["晚"]), "from": int(q["起"])})
			continue
		_all.append({"node": s, "rect": Rect2(position + s.position, Vector2(s.texture.get_width() / float(q["格"]), s.texture.get_height())), "cells": int(q["格"]), "sec": float(q["毫秒"]) / 1000.0, "shine": bool(q["加"]) or str(q["图"]).begins_with("窗_"), "low": EMBER if q["加"] else 0.0, "lit": _now()})

## 早上那张挂在那间的 室内 底下：露不露、乘什么颜色都跟着它，它卸了也跟着卸。变天的时候慢慢淡
func _dawn(k: float) -> void:
	for id: String in _rooms:
		var h: Dictionary = area.town.houses.get(id, {})
		if h.is_empty() or not is_instance_valid(h.room): continue
		var s: Sprite2D = h.room.get_node_or_null("Dawn")
		if s == null:
			if k <= 0.0 or h.open <= 0.0 or not ResourceLoader.exists(DAWN + str(_rooms[id]) + ".png"): continue
			s = Sprite2D.new()
			s.name = "Dawn"
			s.texture = load(DAWN + str(_rooms[id]) + ".png")
			s.centered = false
			s.use_parent_material = true
			h.room.add_child(s)
		s.visible = k > 0.0
		s.self_modulate.a = k

## 每只圆灯是 hang.gd 里哪一件
func _tie() -> void:
	for s in _round:
		var mid := s.position + s.texture.get_size() / 2.0
		for h in area.hangs: for t in h.things:
			if str(t.d.get("type", "")) != "dangle": continue
			for i: int in t.d.bits.size():
				var g: Dictionary = t.d.bits[i]
				if not Rect2(g.at[0], g.at[1], g.cell[2], g.cell[3]).has_point(mid): continue
				var q := {"lamp": s, "face": Node2D.new(), "thing": t, "i": i, "from": int(s.position.y - g.at[1]), "glow": null, "x": 0.0, "was": PackedInt32Array()}
				for l in _glows:
					var c := l.position + l.texture.get_size() / Vector2(l.hframes, 1) / 2.0
					if c.distance_to(mid) < 3.0:
						q.glow = l
						q.x = l.position.x
				q.face.use_parent_material = true
				q.face.draw.connect(_draw_round.bind(q))
				s.self_modulate.a = 0.0
				s.add_child(q.face)
				_swing.append(q)
	_round.clear()

func _draw_round(q: Dictionary) -> void:
	var t: Texture2D = q.lamp.texture
	var rows: PackedInt32Array = q.thing.off[q.i]
	for k in t.get_height():
		q.face.draw_texture_rect_region(t, Rect2(rows[clampi(q.from + k, 0, rows.size() - 1)], k, t.get_width(), 1), Rect2(0, k, t.get_width(), 1))

func _now() -> bool:
	return main.part == "morning"

func _process(_dt: float) -> void:
	if not _bodies.is_empty() and main.air and main.air.on and main.air.mats.has("indoor"):
		for s in _bodies: s.material = main.air.mats.indoor
		_bodies.clear()
	if not _round.is_empty(): _tie()
	for q: Dictionary in _swing:
		if not q.lamp.visible: continue
		var rows: PackedInt32Array = q.thing.off[q.i]
		if rows == q.was: continue
		q.was = rows.duplicate()
		q.face.queue_redraw()
		if q.glow: q.glow.position.x = q.x + rows[mini(q.from + 6, rows.size() - 1)]
	for q: Dictionary in _panes:
		if q.h.open == q.open: continue
		q.open = q.h.open
		q.node.modulate.a = 0.0 if q.open >= 1.0 else 1.0 - DOOR.gone(DOOR._off(q.at, q.h.way.from) / DOOR.reach(q.h), DOOR.front(q.h))
	var dawn: float = main.air.dawn() if main.air and main.day.on else 0.0
	_dawn(dawn)
	var night: float = main.air.dusk() if main.air else 0.0
	for q: Dictionary in _dusk:
		q.node.visible = night >= q.at
		if q.node.visible: q.node.frame = (int(main.clock / q.sec) + q.from) % int(q.cells)
		if q.add:                                # 火苗一下就着，照出来的那圈光慢慢涨开。头一帧就点着的不用
			q.glow = float(q.node.visible) if q.glow < 0.0 or not q.node.visible else move_toward(q.glow, 1.0, _dt / SWELL)
			q.node.self_modulate.a = q.glow
	for q: Dictionary in _all:
		if q.lit != _now() and not main.day.sees(q.rect): q.lit = _now()
		q.node.visible = q.lit and q.node.modulate.a > 0.0
		if q.lit: q.node.frame = int(main.clock / q.sec) % int(q.cells)
		if q.shine and main.day.on: q.node.self_modulate.a = maxf(dawn, q.low)      # 灶火照出来的光、窗里的亮跟着早上退；火和烟等出了镜头再收。火还烧着，光就留一点，不会剩一朵不照人的火
	for q: Dictionary in _old:
		if main.day.on and q.lit != _now() and not main.day.sees(q.rect): q.lit = _now()
		if q.w.node == null: continue
		var k: float = q.k * dawn - WIND.lean(floorf(main.clock * 10.0 + 0.0001) * 0.1, q.x)      # 一阵风过来，整股往右歪
		q.w.node.transform = Transform2D(Vector2.RIGHT, Vector2(k, 1.0), q.w.at - Vector2(k * q.w.size.y, 0.0))
		if q.lit: q.w.node.frame = int(main.clock * 1000.0 / float(main.day.book()["早上的烟"]["毫秒"])) % int(q.w.spec.cells)
