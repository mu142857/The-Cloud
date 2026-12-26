extends Node2D
## 试验：3D 转像素的巡警（art/characters/police_3d/，tools/pixel3d/ 出的颜色图 + 法线图）放在灰城街上，
## 和现成的巡警（empire_xun_nan）一前一后走过路灯，再站住。只是比较用，不动游戏里现成的人物。
## 新巡警：CanvasTexture（颜色 + 法线）+ scripts/police3d.gdshader，路灯是 PointLight2D（只照 light_mask 第 2 层）。
## 命令行（-- 后面）：--film=目录  每 3 帧存一张图；--secs=16  录多久；--from=40  从哪走起；--to=330  走到哪站住

const GROUND := 228.0
const FW := 80
const FH := 68
const ANCHOR := Vector2(36, 63)
const SPEED := 26.0

var city: Node2D
var cop_new: Sprite2D
var cop_old: Sprite2D
var tex := {}
var old_anims := {}
var t := 0.0
var frame := 0
var film := ""
var secs := 16.0
var x := 40.0
var x_to := 330.0
var gap := 46.0
var solo := false


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--film="):
			film = a.trim_prefix("--film=")
		elif a.begins_with("--secs="):
			secs = float(a.trim_prefix("--secs="))
		elif a.begins_with("--from="):
			x = float(a.trim_prefix("--from="))
		elif a.begins_with("--to="):
			x_to = float(a.trim_prefix("--to="))
		elif a == "--solo":
			solo = true
	city = load("res://scenes/city_test.tscn").instantiate()
	add_child(city)
	city.get_node("Chen").visible = false
	for p in ["Main/CrowdBack", "Main/CrowdMid", "MainNear/Crowd", "Passers/Passers"]:      # 街上的人群和前景的车先收起来，只看两个巡警
		if city.has_node(p):
			city.get_node(p).visible = false
			city.get_node(p).process_mode = Node.PROCESS_MODE_DISABLED
	var at := city.get_node("Chen").get_index() + 1
	for nm in ["idle", "walk"]:
		var ct := CanvasTexture.new()
		ct.diffuse_texture = load("res://art/characters/police_3d/%s.png" % nm)
		ct.normal_texture = load("res://art/characters/police_3d/%s_n.png" % nm)
		ct.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		tex[nm] = ct
	cop_new = Sprite2D.new()
	cop_new.centered = false
	cop_new.offset = -Vector2(36, 67)
	cop_new.region_enabled = true
	cop_new.light_mask = 2
	cop_new.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var m := ShaderMaterial.new()
	m.shader = load("res://scripts/police3d.gdshader")
	cop_new.material = m
	city.add_child(cop_new)
	city.move_child(cop_new, at)
	cop_old = Sprite2D.new()
	cop_old.centered = false
	cop_old.offset = -ANCHOR
	cop_old.region_enabled = true
	cop_old.texture = load("res://art/characters/empire_xun_nan/empire_xun_nan.png")
	cop_old.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	cop_old.modulate = Color(0.60, 0.64, 0.74)
	cop_old.visible = not solo
	city.add_child(cop_old)
	city.move_child(cop_old, at)
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://art/characters/empire_xun_nan/empire_xun_nan.json"))
	old_anims = j["anims"]
	# 路灯：每个光锥顶上一盏，贴图就是光锥的形状（两档硬边）
	var lt := _cone_tex()
	for c in city.get_node("Shafts").get_children():
		if c is Polygon2D:
			var p: PackedVector2Array = c.polygon
			for k in [-960.0, 0.0, 960.0]:
				var l := PointLight2D.new()
				l.texture = lt
				l.position = Vector2((p[0].x + p[1].x) / 2.0 + k, p[0].y)
				l.offset = Vector2(0, 56)
				l.height = 26.0
				l.color = Color(0.86, 0.93, 1.0)
				l.energy = 0.95
				l.range_item_cull_mask = 2
				city.add_child(l)
	if film != "":
		DirAccess.make_dir_recursive_absolute(film)


func _cone_tex() -> ImageTexture:
	# 和 city_test 的光锥同形：顶宽 7，地面（往下 110）宽 78；锥心一档亮，边上一档暗
	var img := Image.create(96, 116, false, Image.FORMAT_RGBA8)
	for y in 116:
		var k := clampf((y - 2.0) / 110.0, 0.0, 1.0)
		var half := lerpf(3.5, 39.0, k)
		for xx in 96:
			var d := absf(xx + 0.5 - 48.0) / half
			var v := 0.0
			if y >= 2 and d < 1.0:
				v = 1.0 if d < 0.55 else 0.55
				v *= 1.0 if k < 0.75 else 0.85
			img.set_pixel(xx, y, Color(v, v, v, 1))
	return ImageTexture.create_from_image(img)


func _cell(spr: Sprite2D, col: int, row: int, fh := FH) -> void:
	spr.region_rect = Rect2(col * FW, row * fh, FW, fh)


func _process(delta: float) -> void:
	t += delta
	frame += 1
	var walking := x < x_to
	if walking:
		x = minf(x + SPEED * delta, x_to)
	var f := int(t * 10.0)
	cop_new.texture = tex["walk" if walking else "idle"]
	_cell(cop_new, f % (8 if walking else 16), 0, 72)
	cop_new.position = Vector2(round(x), GROUND)
	var fr: Array = old_anims["walk" if walking else "idle"]["frames"]
	var k := int(fr[f % fr.size()])
	_cell(cop_old, k % 10, k / 10)
	cop_old.position = Vector2(round(x + gap), GROUND)
	if film != "" and frame % 3 == 0:
		get_viewport().get_texture().get_image().save_png("%s/f_%04d.png" % [film, frame / 3])
	if film != "" and t >= secs:
		get_tree().quit()
