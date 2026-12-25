extends Node2D
## 早上才有的灶火、窗里的亮、刚起的直烟柱，还有大坑二坑烙饼那堆火。人那一段（main.part）是早上才有，出了镜头才来、才走，和换班一个规矩。
## 图和坐标是 云/tools/sand_town/街影/早上.py 出的（art/newlook/morning/，件.json 一行一件），没装的时候什么都不画。
## main.gd 的 load_area() 里建。拼图里的同一份在 tools/town_map.py 的 morning()。

const DIR := "res://art/newlook/morning/"

var area: Node2D
var main: Node
var _all := []                         # {node, rect, cells, sec, lit}

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if not main.day.on or area.id != "sand" or not FileAccess.file_exists(DIR + "件.json"):
		queue_free()
		return
	name = "早上的火和烟"
	position = area.book.home_at
	var back: int = int(area.stream.z_of.main)
	var tier := {"后": back, "人": int(area.chen_z) - 1, "人上": int(area.chen_z)}      # 后 = 崖和背后那排房子前面，街上的房子后面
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
		_all.append({"node": s, "rect": Rect2(position + s.position, Vector2(s.texture.get_width() / float(q["格"]), s.texture.get_height())), "cells": int(q["格"]), "sec": float(q["毫秒"]) / 1000.0, "lit": _now()})

func _now() -> bool:
	return main.part == "morning"

func _process(_dt: float) -> void:
	for q: Dictionary in _all:
		if q.lit != _now() and not main.day.sees(q.rect): q.lit = _now()
		q.node.visible = q.lit
		if q.lit: q.node.frame = int(main.clock / q.sec) % int(q.cells)
