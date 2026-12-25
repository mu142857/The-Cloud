extends SceneTree
class Town extends RefCounted:
	var props := []
	var _index := {}
	var _same := {}
	func real(s: String) -> String: return s
	func shown(_p: Dictionary) -> bool: return true
class Area extends RefCounted:
	var town := Town.new()
	func v(a: Array) -> Vector2: return Vector2(a[0], a[1])
class Host extends RefCounted:
	var area := Area.new()
	var spec := {}
	var _at := Vector2.ZERO
	var me := {"here": true, "x": 0.0, "y": 0.0, "vx": 150.0, "vy": 0.0, "ground": true, "hidden": false}
	var hit := 0.0
	var awake := {}
	var sheet: Image
	var tex: Texture2D
	var rang := 0
	var told := 0
	func on_me(x: float, half: float, top: float, bottom: float) -> bool: return absf(me.x - x) < half + 9.0 and me.y > top and me.y - 40.0 < bottom
	func sfx(_a, _b, _c = 0.0, _d = 1.0) -> void: rang += 1
	func noise(_a, _b, _c, _d := true) -> void: told += 1
	func memory() -> Dictionary: return {}
func _initialize() -> void:
	var rules: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/touch.json"))
	var n := 0; var bad := 0; var longest := 0
	var all := {}
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://data/maps/sand_new.json")).touch:
		var spec: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(f))
		for d: Dictionary in spec.things:
			var h := Host.new(); h.spec = spec
			var im := Image.load_from_file(str(spec.pic).replace("res://", ProjectSettings.globalize_path("res://"))); h.sheet = im; h.tex = ImageTexture.create_from_image(im)
			var pic: Dictionary = spec.pics[d.pic]
			var node := Sprite2D.new(); node.texture = h.tex; node.centered = false
			var id := str(spec.block) + "/" + str(d.prop)
			h.area.town.props = [{"spec": {"id": id, "at": [100.0, 50.0]}, "node": node, "gone": false, "off": false, "shadow": null, "lit": null, "img": null, "k": 0}]
			h.area.town._index[id] = 0; h.area.town._same[id] = [id]
			var t: RefCounted = load("res://scripts/touch_things.gd").make("jar")
			t.host = h; t.rule = rules[d.kind]; t.kind = d.kind; t.d = d; t.key = d.key; t.pic = pic
			t.setup()
			h.me.x = t.x - 100.0; h.me.y = t.y
			var most := 0; var last := 0
			for i in 480:
				h.me.x += 2.5
				t.step(1.0 / 60.0)
				if t.lv != 0: last = i
				most = maxi(most, absi(t.lv))
			n += 1; longest = maxi(longest, last)
			if most == 0 or t.lv != 0 or h.told > 0 or h.rang != 1 or node.texture != h.tex: bad += 1; print("不对 ", id, " 最歪", most, " 停", t.lv, " 惊动", h.told, " 响", h.rang)
			var q: Array = all.get_or_add(d.kind, [99, 0, 0]); q[0] = mini(q[0], most); q[1] = maxi(q[1], most); q[2] = maxi(q[2], last)
	print(n, " 件，不对 ", bad, "；各种手感 [最少歪几格, 最多, 最晚第几帧停] ", all)
	quit()
