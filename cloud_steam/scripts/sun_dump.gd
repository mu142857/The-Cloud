extends Node
## 出合成图用（tools/sun_shot.py 会自己调）：不开窗口，把试光场地这一帧要画的每样东西写成 json，那边照着在离屏画布上画。
##   Godot --headless --path . res://scenes/sun_test.tscn -- --sundump=清单.json     清单 = [{name, place, x, part, cam, left, up, frame}]，写回同名 .out.json

var main: Node

func run(path: String) -> void:
	main = get_parent()
	var sun: Node = main.sun
	var jobs: Array = JSON.parse_string(FileAccess.get_file_as_string(path))
	var out := []
	main.set_physics_process(false)
	for j in jobs:
		main.go(j.place)
		sun.set_part(j.get("part", "noon"), true)
		if j.has("turn"):
			sun.set_part(j.to)
			sun._turn = float(j.turn)
			sun._push()
		var w: Node = main.walker
		w.at = Vector2(float(j.x), main.floor_at(float(j.x)) - float(j.get("up", 0)))
		w.position = main.home + w.at.round()
		w.facing = -1 if j.get("left", false) else 1
		w.look._show()
		var spr: Sprite2D = w.look._spr
		if j.has("frame"): spr.region_rect.position = Vector2(int(j.frame) % 12 * 96, int(j.frame) / 12 * 80)
		if j.has("push"): for i in 3: main._put(main.things[i], float(j.push[i]))
		if j.get("alone", false): for f in main.folk: if f != main.cook: f.node.hide()
		main.crowd.visible = not j.get("alone", false)
		main._in = bool(j.get("in", false))
		main._open = 1.0 if main._in else 0.0
		main._wall.modulate.a = 1.0 - main._open
		main._wall.visible = not main._in
		sun.enter(w.look._spr, main.HOUSE, main._open)
		for i in 90: main._move_camera(0.1)
		sun.switch("水闸", float(j.get("gate", 0)))
		main._blocks()
		sun._near()
		sun._clock = float(j.get("clock", 8.0))
		sun._much = 1.0
		sun.rec = []
		sun._process(1.5)
		out.append({"name": j.name, "cam": _a(main.home + main.cam), "items": _items(sun)})
		sun.rec = null
		for f in main.folk: if f != main.cook: f.node.show()
	FileAccess.open(path + ".out.json", FileAccess.WRITE).store_string(JSON.stringify(out))
	get_tree().quit()

func _a(v: Variant) -> Variant:
	if v is Vector2 or v is Vector2i: return [v.x, v.y]
	if v is Vector3: return [v.x, v.y, v.z]
	if v is Vector4: return [v.x, v.y, v.z, v.w]
	if v is Color: return [v.r, v.g, v.b, v.a]
	if v is Texture2D: return {"tex": v.resource_path}
	if v is PackedVector4Array or v is PackedVector3Array or v is PackedVector2Array or v is Array: return Array(v).map(_a)
	return v

func _mat(n: CanvasItem) -> Dictionary:
	while n.use_parent_material: n = n.get_parent()
	if n.material is ShaderMaterial:
		var m: ShaderMaterial = n.material
		var un := {}
		for u in m.shader.get_shader_uniform_list():
			var v: Variant = m.get_shader_parameter(u.name)
			if v == null: v = RenderingServer.shader_get_parameter_default(m.shader.get_rid(), u.name)          # 没推过的用着色器里写的默认值
			if v != null and not (v is Array and v.is_empty()): un[u.name] = _a(v)
		return {"shader": m.shader.resource_path if m.shader.resource_path != "" else "res://scripts/sun_sky.gdshader", "add": m.shader.code.contains("blend_add"), "pre": m.shader.code.contains("blend_premul_alpha"), "un": un}
	return {"shader": "", "add": n.material is CanvasItemMaterial, "un": {}}

func _items(sun: Node) -> Array:
	var out := []
	_walk(main, 0, out, sun)
	return out

func _walk(n: Node, z: int, out: Array, sun: Node) -> void:
	if n is CanvasItem:
		if not n.visible or n.is_queued_for_deletion(): return          # 所有镜头挤在同一帧里跑，撤掉的光柱还没真删，别叠进来
		z = n.z_index + (z if n.z_as_relative else 0)
		if n is Sprite2D and n.texture:
			var r: Rect2 = n.region_rect if n.region_enabled else Rect2(Vector2.ZERO, n.texture.get_size())
			out.append({"z": z, "at": _a(n.global_position), "tex": n.texture.resource_path, "r": [r.position.x, r.position.y, r.size.x, r.size.y], "flip": n.flip_h, "mod": _a(n.modulate), "m": _mat(n)})
		elif n is ColorRect: out.append({"z": z, "at": _a(n.global_position), "size": _a(n.size), "m": _mat(n)})
		for q in sun.rec:
			if q[0] == n.get_canvas_item(): out.append({"z": z, "pts": _a(q[2]), "col": _a(q[3]), "uv": _a(q[4]), "tex": q[1].resource_path if q[1] else "", "m": _mat(n)})
	for c in n.get_children(): _walk(c, z, out, sun)
