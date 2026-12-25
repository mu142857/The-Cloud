extends Node2D
## 早上才有的灶火、窗里的亮、刚起的直烟柱，还有大坑二坑烙饼那堆火。人那一段（main.part）是早上才有，出了镜头才来、才走，和换班一个规矩。
## 图和坐标是 云/tools/sand_town/街影/早上.py 出的（art/newlook/morning/，件.json 一行一件），没装的时候什么都不画。
## 平时往右歪的那几股烟（stream.gd 摆的），早上往回扳直一点、放慢一点，根脚不动。数在 data/day.json「早上的烟」。
## main.gd 的 load_area() 里建。拼图里的同一份在 tools/town_map.py 的 morning()。

const DIR := "res://art/newlook/morning/"

var area: Node2D
var main: Node
var _all := []                         # {node, rect, cells, sec, lit}
var _old := []                         # 平时就有的烟：{w = stream.gd 的那一条, k = 往回扳多少, rect, lit}

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if not main.day.on or area.id != "sand":
		queue_free()
		return
	for w: Dictionary in area.stream.wides:
		if str(w.spec.get("layer", "")) != "烟": continue
		var file := str(w.spec.pic).get_file()
		for pair: Array in main.day.book()["早上的烟"]["扳直"]:
			if file.begins_with(str(pair[0])):
				_old.append({"w": w, "k": float(pair[1]), "rect": Rect2(w.at, w.size), "lit": _now()})
				break
	if not FileAccess.file_exists(DIR + "件.json"): return
	name = "早上的火和烟"
	position = area.book.home_at
	var back: int = int(area.stream.z_of.main)
	var wall: int = int(area.chen_z) - int(area.town.Z.player) + int(area.town.Z.wall)
	var tier := {"后": back, "屋里": wall - int(area.town.Z.wall) + int(area.town.Z.in_prop), "墙": wall, "人": int(area.chen_z) - 1, "人上": int(area.chen_z)}      # 后 = 崖和背后那排房子前面，街上的房子后面；墙 = 贴在街上房子的前墙上，摆件和人在它前面；屋里 = 前墙后面，墙化开才看得见
	for q: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(DIR + "件.json")):
		if not ResourceLoader.exists(DIR + str(q["图"]) + ".png"): continue
		var s := Sprite2D.new()
		s.texture = load(DIR + str(q["图"]) + ".png")
		s.hframes = int(q["格"])
		s.centered = false
		s.position = area.v(q["在"])
		s.z_index = int(tier[q["层"]])
		if q["加"]:
			var m := CanvasItemMaterial.new()
			m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
			s.material = m
		add_child(s)
		if q.has("房"): area.town.fade_with(str(q["房"]), s)          # 她进了这屋，跟着前墙一起淡
		_all.append({"node": s, "rect": Rect2(position + s.position, Vector2(s.texture.get_width() / float(q["格"]), s.texture.get_height())), "cells": int(q["格"]), "sec": float(q["毫秒"]) / 1000.0, "lit": _now()})

func _now() -> bool:
	return main.part == "morning"

func _process(_dt: float) -> void:
	for q: Dictionary in _all:
		if q.lit != _now() and not main.day.sees(q.rect): q.lit = _now()
		q.node.visible = q.lit and q.node.modulate.a > 0.0
		if q.lit: q.node.frame = int(main.clock / q.sec) % int(q.cells)
	for q: Dictionary in _old:
		if q.lit != _now() and not main.day.sees(q.rect): q.lit = _now()
		if q.w.node == null: continue
		var k: float = q.k if q.lit else 0.0
		q.w.node.transform = Transform2D(Vector2.RIGHT, Vector2(k, 1.0), q.w.at - Vector2(k * q.w.size.y, 0.0))
		if q.lit: q.w.node.frame = int(main.clock * 1000.0 / float(main.day.book()["早上的烟"]["毫秒"])) % int(q.w.spec.cells)
