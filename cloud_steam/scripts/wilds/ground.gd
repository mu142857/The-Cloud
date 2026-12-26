extends Node2D
## 给现有 look_hero 提供触手采样的路面和可变身物件。
var main: Node2D
var town: Node2D
var gou: Node2D
var hangs := []
var touches := []
var book := {"blocks": []}
var floor_paths := [{}]
var _columns := PackedByteArray()
var props: Array[Texture2D] = []
const ROUTE := preload("res://scripts/wilds/route.gd")
var route: ROUTE

func setup(host: Node2D) -> void:
	main = host
	route = main.route
	_columns.resize(route.end_x + 600)
	for name_ in ["路边的石头", "掉在路上的罐", "掉在路上的麻袋", "掉在路上的木箱", "沟里的破缸", "沟里的筐"]:
		props.append(load("res://art/newlook/areas/sand_ganji/props/" + name_ + ".png"))

func column(x: int) -> Array:
	return [Vector2(route.ground(x), 0)]

func is_open(_path: Dictionary) -> bool:
	return true

func mimic_source(feet: Vector2) -> Dictionary:
	var i := posmod(roundi(feet.x / 178.0), props.size())
	var im := props[i].get_image()
	if im.is_compressed(): im.decompress()
	im.convert(Image.FORMAT_RGBA8)
	return {"prop": im, "prop_id": "wild_%d" % i, "prop_x": feet.x}
