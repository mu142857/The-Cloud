extends CanvasLayer
## 地图传送面板（F6，只在 debug 构建 / 编辑器里运行时有；自动加载 DevWarp，所以哪个场景里都能开，小样场景里也行）。
## 用户 12-26：「我需要在每一个地图之间快速的转换，最好就是直接先选星球，在直观的从大地图里面选小区块，然后移动可以勾选快速移动」。
## 正篇里原来就有 F12 开发者面板（scripts/dev_panel.gd：跳节拍、状态、开关），它只在 level_forest 里；
## 这个面板管的是「所有星球的所有地图」，F12 传送页最上面有按钮开它，F12 的「快走」和这里的「快速移动」是同一个开关。
##
## 用法：
##   左上角「地图」小按钮 / 数字 1 左边那个键（` ~）/ F6    开 / 关（开着时 Esc 也关）。全程用鼠标点，不抢方向键
##               12-26 用户「控制面板在哪里我没有看见」：F6 在编辑器内嵌的游戏窗口里是编辑器的「运行当前场景」，到不了游戏，
##               所以加了一个看得见的按钮和一个编辑器不占的键；F6 留着，单独窗口跑的时候还能用。
##               按钮只在 debug 构建里有；带着调试参数跑的（自动玩、QA、截图、录样片）不出，免得进画面，要它出来加 -- --warp_btn
##   上面一排    星球（data/star_map.json 那九颗的图标 + 「别的」：驾驶舱、飞行、星图、各种试验场景）
##   中间        这颗星球的大地图，一个区块一个方块，方块里是那张图的小样：
##               绿边 = 能进去走（小样场景 / 正篇那一章的自由探索，站在那个房间）
##               蓝边 = 只有图，点了看图（原大，鼠标挪到哪边就看哪边，再点一下关）
##               灰的 = 还没做
##               黄边 = 你现在在的地方
##   右上        □ 快速移动 ×3：主角走得快（晨 chen.gd、章鱼 hero.gd、冰脉城 / 真菌星 / 峡谷那套门路场景都认），
##               动画帧速不变。记在 user://dev_warp.cfg，下次开游戏还在
##               「回标题」= 回正篇的标题界面
## 数据：data/dev_warp.json（每颗星球有哪些区块、摆在哪、怎么进），加了新场景往里添一行。
##       猫娘星球的区块直接读 docs/猫娘星球/房间表.json（总图线程的那份），框就是总房间图上的框。
## 小图：art/dev_warp/<星球>__<区块>.png（160×90，那个目录有 .gdignore，不进导入）。
##       重出：-- --warp_shots（挨个进每个区块、等两三秒、存一张；顺便就是「每个入口都进得去」的自测，
##       最后打印 WARP_SHOTS_DONE ok=… fail=…）。只出一颗：--warp_shots=cat
##       -- --warp_open=snow 一启动就开着面板停在雪原；再加 --warp_png=路径 存一张面板的图就退出。
## 别的脚本怎么问：DevWarp.speed_mul()（没勾 / 正式版 = 1.0）、DevWarp.open()。

const DATA_PATH := "res://data/dev_warp.json"
const CFG_PATH := "user://dev_warp.cfg"
const THUMB_DIR := "res://art/dev_warp/"
const STORY_SCENE := "res://scenes/level_forest.tscn"
const CF := preload("res://scripts/chapter_flow.gd")
## level_forest.gd 的 meta 名（不 preload 那个五千行的脚本）：DEV_FREE_META、DEV_FREE_CH_META、DEV_BEAT_META、DEV_STAGE_META、BACK_META
const LF_FREE := "level_forest_dev_free"
const LF_FREE_CH := "level_forest_dev_free_ch"
const LF_BACK := "level_forest_back_to_title"
const FAST_MUL := 3.0
const VIEW := Vector2(480, 270)
const MAP_RECT := Rect2(8, 72, 464, 174)
const FS := 12
const C_BG := Color(0.02, 0.04, 0.04, 0.97)
const C_PLAY := Color(0.42, 0.72, 0.56)
const C_VIEW := Color(0.45, 0.6, 0.8)
const C_NONE := Color(0.32, 0.36, 0.34)
const C_HERE := Color(1.0, 0.85, 0.4)

var fast := false                 # 快速移动勾着
var _on := false                  # debug 构建才有面板
var _planets: Array = []          # [{id, name, icon, rooms: [{id, name, at: Rect2, scene / story+room / view, ...}], links}]
var _pi := 0                      # 现在看的是第几颗
var _root: Control
var _map: Control
var _info: Label
var _fast_btn: Button
var _planet_btns: Array[Button] = []
var _blocks: Array = []           # [{room: Dictionary, rect: Rect2}]（这颗星球排好的方块）
var _hover := -1
var _thumbs := {}                 # 路径 → Texture2D / null
var _viewer: Control
var _view_tex: Texture2D
var _shooting := false
var _corner: CanvasLayer          # 左上角那个看得见的入口（自己一层：这个节点 visible = false 时它照样在）


func _ready() -> void:
	layer = 100
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false
	_on = OS.is_debug_build()
	if not _on:
		set_process_input(false)
		return
	var cfg := ConfigFile.new()
	if cfg.load(CFG_PATH) == OK:
		# 带着调试参数跑的（自动玩、QA、截图、录样片）不读上次勾没勾：那些要的是原速
		fast = bool(cfg.get_value("dev", "fast", false)) and OS.get_cmdline_user_args().is_empty()
		_pi = int(cfg.get_value("dev", "planet", 0))
	_load_data()
	_build_corner()
	get_tree().scene_changed.connect(_sync_corner)
	_pi = clampi(_pi, 0, maxi(_planets.size() - 1, 0))
	for a in OS.get_cmdline_user_args():
		if a == "--warp_shots" or a.begins_with("--warp_shots="):
			_shots.call_deferred(a.trim_prefix("--warp_shots").trim_prefix("="))
		elif a == "--warp_open" or a.begins_with("--warp_open="):
			_open_at.call_deferred(a.trim_prefix("--warp_open").trim_prefix("="))
		elif a.begins_with("--warp_png="):
			_png.call_deferred(a.trim_prefix("--warp_png="))


## 星球试场通常有自己的交互层。奥斯卡的公众站台为地图按钮留出了左上角。
func _sync_corner() -> void:
	var scene := get_tree().current_scene
	if is_instance_valid(_corner) and scene != null:
		_corner.visible = scene.is_in_group("show_dev_map_button") or not scene.scene_file_path.begins_with("res://planets/")


## 主角的移动速度乘多少（chen.gd / hero.gd / 门路场景每帧问）
func speed_mul() -> float:
	return FAST_MUL if fast and _on else 1.0


func set_fast(v: bool) -> void:
	fast = v
	_save_cfg()
	if _fast_btn != null:
		_fast_btn.text = ("■" if fast else "□") + " 快速移动 ×%d" % int(FAST_MUL)


## 左上角的小按钮：平时半透明，鼠标挪上去变亮。挂在 root 上的另一层（这个 CanvasLayer 关着的时候整层不画）
func _build_corner() -> void:
	for a in OS.get_cmdline_user_args():
		if not (a.begins_with("--warp_open") or a.begins_with("--warp_png") or a == "--warp_btn"):
			return
	_corner = CanvasLayer.new()
	_corner.layer = 99
	_corner.process_mode = Node.PROCESS_MODE_ALWAYS
	var b := _small_btn("地图 `", open, "开发用：所有星球的地图传送（也可以按数字 1 左边那个键）。正式版里没有这个按钮")
	b.theme = UITheme.get_theme()
	b.position = Vector2(2, 2)
	b.modulate.a = 0.55
	b.mouse_entered.connect(func(): b.modulate.a = 1.0)
	b.mouse_exited.connect(func(): b.modulate.a = 0.55)
	_corner.add_child(b)
	get_tree().root.add_child.call_deferred(_corner)


func open() -> void:
	if not _on:
		return
	if _root == null:
		_build()
	var here := _find_here()
	if here.x >= 0:
		_pi = here.x
	_show_planet(_pi)
	visible = true


## -- --warp_open[=星球 id]：一启动就开着面板（停在那颗星球）
func _open_at(id: String) -> void:
	await _frames(20)
	open()
	for i in _planets.size():
		if str(_planets[i]["id"]) == id:
			_show_planet(i)


## -- --warp_png=路径：两秒以后存一张屏幕再退出（给面板拍照用，配 --warp_open）
func _png(path: String) -> void:
	await _frames(120)
	RenderingServer.force_draw(false)
	get_viewport().get_texture().get_image().save_png(path)
	get_tree().quit()


func close() -> void:
	visible = false
	if _viewer != null:
		_viewer.visible = false


func _input(e: InputEvent) -> void:
	var k := e as InputEventKey
	if k == null or not k.pressed or k.echo:
		return
	var bare := not (k.ctrl_pressed or k.shift_pressed or k.alt_pressed or k.meta_pressed)
	if k.keycode == KEY_F6 or (k.physical_keycode == KEY_QUOTELEFT and bare):
		get_viewport().set_input_as_handled()
		if visible:
			close()
		else:
			open()
	elif k.keycode == KEY_ESCAPE and visible:
		get_viewport().set_input_as_handled()
		if _viewer != null and _viewer.visible:
			_viewer.visible = false
		else:
			close()


func _save_cfg() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("dev", "fast", fast)
	cfg.set_value("dev", "planet", _pi)
	cfg.save(CFG_PATH)


# ======================================================================= 数据
func _json(path: String):
	if not FileAccess.file_exists(path):
		return null
	return JSON.parse_string(FileAccess.get_file_as_string(path))


func _load_data() -> void:
	var d = _json(DATA_PATH)
	if not d is Dictionary:
		push_warning("DevWarp：读不了 " + DATA_PATH)
		return
	for p in d.get("planets", []):
		if not p is Dictionary:
			continue
		var rooms: Array = []
		var links: Array = []
		var over := {}
		for r in p.get("rooms", []):
			if r is Dictionary:
				over[str(r.get("id", ""))] = r
		if p.has("from"):
			# 猫娘星球的总房间表：rect = 世界里的框（一屏 480×270），links 的两头写成「房间.口子」
			var src = _json(str(p["from"]))
			if src is Dictionary:
				for r in src.get("rooms", []):
					var room := {"id": str(r["id"]), "name": "%d %s" % [int(r.get("n", 0)), str(r["name"])],
						"at": Rect2(float(r["rect"][0]), float(r["rect"][1]), float(r["rect"][2]), float(r["rect"][3]))}
					for k in over.get(room["id"], {}):
						if k != "id":
							room[k] = over[room["id"]][k]
					rooms.append(room)
				for l in src.get("links", []):
					links.append([str(l["a"]).get_slice(".", 0), str(l["b"]).get_slice(".", 0)])
		else:
			for r in p.get("rooms", []):
				if not (r is Dictionary and r.get("at") is Array and (r["at"] as Array).size() == 4):
					continue
				var room: Dictionary = (r as Dictionary).duplicate()
				room["at"] = Rect2(float(r["at"][0]), float(r["at"][1]), float(r["at"][2]), float(r["at"][3]))
				rooms.append(room)
			links = p.get("links", [])
		_planets.append({"id": str(p.get("id", "")), "name": str(p.get("name", "")), "icon": str(p.get("icon", "")), "icon_region": p.get("icon_region"),
			"unit": float(p.get("unit", 0.0)), "rooms": rooms, "links": links})


## 这个区块怎么进："scene" / "story" / "view" / ""
func _kind(room: Dictionary) -> String:
	if str(room.get("scene", "")) != "":
		return "scene"
	if str(room.get("story", "")) != "":
		return "story"
	if str(room.get("view", "")) != "":
		return "view"
	return ""


## 现在是不是就在这个区块里
func _is_here(room: Dictionary) -> bool:
	var cs := get_tree().current_scene
	if cs == null:
		return false
	match _kind(room):
		"scene":
			# 砂岩星的镇、集市和地下共用同一个场景，按脚下的地图块定位。
			if room.has("entry") and cs.has_method("dev_map_room") and str(room["scene"]) == "res://planets/scenes/sand_town.tscn":
				return cs.dev_map_room() == room["id"]
			if room["scene"] == "res://planets/scenes/sand_wilds.tscn" and cs.scene_file_path == "res://planets/scenes/sand_new.tscn":
				return true
			return cs.scene_file_path == str(room["scene"])
		"story":
			if cs.scene_file_path != STORY_SCENE or not "chapter" in cs or not "story" in cs or cs.get("story") == null:
				return false
			var w = cs.get("story").get("world")
			return str(cs.get("chapter")) == str(room["story"]) and w != null and str(w.get("room")) == str(room["room"])
	return false


## 现在在哪颗星球的哪个区块：Vector2i(星球, 区块)；找不到 = (-1, -1)
func _find_here() -> Vector2i:
	for i in _planets.size():
		var rooms: Array = _planets[i]["rooms"]
		for j in rooms.size():
			if _is_here(rooms[j]):
				return Vector2i(i, j)
	return Vector2i(-1, -1)


func _thumb_path(planet: Dictionary, room: Dictionary) -> String:
	return THUMB_DIR + "%s__%s.png" % [planet["id"], room["id"]]


## 不走导入的图（小图、_preview 里的概念图都在 .gdignore 的目录里）：直接从文件读；读不到再试试当资源载入
func _tex(path: String) -> Texture2D:
	if _thumbs.has(path):
		return _thumbs[path]
	var t: Texture2D = null
	var abs := ProjectSettings.globalize_path(path)
	if FileAccess.file_exists(abs):
		var img := Image.load_from_file(abs)
		if img != null and not img.is_empty():
			t = ImageTexture.create_from_image(img)
	if t == null and ResourceLoader.exists(path):
		t = load(path) as Texture2D
	_thumbs[path] = t
	return t


# ======================================================================= 界面
func _small_btn(text: String, cb: Callable, tip := "") -> Button:
	var b := Button.new()
	b.text = text
	b.tooltip_text = tip
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", FS)
	b.pressed.connect(cb)
	return b


func _build() -> void:
	_root = Control.new()
	_root.theme = UITheme.get_theme()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_root)
	var bg := ColorRect.new()
	bg.color = C_BG
	bg.size = VIEW
	bg.mouse_filter = Control.MOUSE_FILTER_STOP
	_root.add_child(bg)
	var title := Label.new()
	title.text = "地图传送"
	title.position = Vector2(8, 4)
	title.add_theme_font_size_override("font_size", 14)
	title.add_theme_color_override("font_color", UITheme.WARM)
	_root.add_child(title)
	var hint := Label.new()
	hint.text = "先选星球，再点区块   ` / Esc 关"
	hint.position = Vector2(72, 6)
	hint.add_theme_font_size_override("font_size", FS)
	hint.add_theme_color_override("font_color", UITheme.TEXT_DIM)
	_root.add_child(hint)
	var bar := HBoxContainer.new()
	bar.add_theme_constant_override("separation", 3)
	bar.alignment = BoxContainer.ALIGNMENT_END
	bar.position = Vector2(250, 3)
	bar.size = Vector2(222, 16)
	_root.add_child(bar)
	_fast_btn = _small_btn("", func(): set_fast(not fast), "主角走得快（×%d），动画帧速不变；哪个场景都管用，下次开游戏还记着" % int(FAST_MUL))
	bar.add_child(_fast_btn)
	bar.add_child(_small_btn("回标题", _to_title, "回正篇的标题界面"))
	bar.add_child(_small_btn("关闭", close))
	set_fast(fast)
	# 星球一排
	var n := _planets.size()
	# 四字星名留足一行，余下宽度平分。
	var extra := 0
	for planet in _planets:
		extra += maxi(0, str(planet.name).length() - 3) * FS
	var base := floorf((464.0 - extra) / maxf(n, 1.0))
	var tab_x := 8.0
	for i in n:
		var bw := base + maxi(0, str(_planets[i].name).length() - 3) * FS
		var p: Dictionary = _planets[i]
		var b := Button.new()
		b.focus_mode = Control.FOCUS_NONE
		b.position = Vector2(tab_x, 22)
		tab_x += bw
		b.size = Vector2(bw - 2, 46)
		b.tooltip_text = "%s（%d 个区块）" % [p["name"], (p["rooms"] as Array).size()]
		b.pressed.connect(_show_planet.bind(i))
		b.add_theme_stylebox_override("normal", UITheme.box(Color(0.06, 0.09, 0.09, 0.7), Color(0.2, 0.26, 0.24), 1))
		_root.add_child(b)
		var ic := TextureRect.new()
		ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		ic.position = Vector2(floorf((bw - 2 - 32) / 2.0), 1)
		ic.size = Vector2(32, 32)
		ic.texture = _planet_icon(p)
		b.add_child(ic)
		var l := Label.new()
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		l.text = str(p["name"])
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.add_theme_font_size_override("font_size", FS)
		l.position = Vector2(0, 32)
		l.size = Vector2(bw - 2, 13)
		b.add_child(l)
		_planet_btns.append(b)
	# 大地图
	_map = Control.new()
	_map.position = MAP_RECT.position
	_map.size = MAP_RECT.size
	_map.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_map.mouse_filter = Control.MOUSE_FILTER_STOP
	_map.draw.connect(_draw_map)
	_map.gui_input.connect(_map_input)
	_map.mouse_exited.connect(func():
		_hover = -1
		_refresh_info()
		_map.queue_redraw())
	_root.add_child(_map)
	_info = Label.new()
	_info.position = Vector2(8, 251)
	_info.size = Vector2(464, 14)
	_info.clip_text = true
	_info.add_theme_font_size_override("font_size", FS)
	_root.add_child(_info)
	# 看图
	_viewer = Control.new()
	_viewer.size = VIEW
	_viewer.visible = false
	_viewer.mouse_filter = Control.MOUSE_FILTER_STOP
	_viewer.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_viewer.draw.connect(_draw_viewer)
	_viewer.gui_input.connect(func(e: InputEvent):
		if e is InputEventMouseMotion:
			_viewer.queue_redraw()
		elif e is InputEventMouseButton and e.pressed:
			_viewer.visible = false)
	_root.add_child(_viewer)


## 星球图标：art/star_map/planet_<id>.png 的第一格（64×64，星图上「原样」那一行）；data 里写了 icon 就用那张
func _planet_icon(p: Dictionary) -> Texture2D:
	if str(p["icon"]) != "" and ResourceLoader.exists(str(p["icon"])):
		var reg = p["icon_region"]
		if not (reg is Array and reg.size() == 4):
			return load(str(p["icon"]))
		var ia := AtlasTexture.new()
		ia.atlas = load(str(p["icon"]))
		ia.region = Rect2(float(reg[0]), float(reg[1]), float(reg[2]), float(reg[3]))
		return ia
	var path := "res://art/star_map/planet_%s.png" % p["id"]
	# 新拉下来的工程可能还没导入星图的动画图集。面板只取首帧，不常驻九张大图。
	if FileAccess.file_exists(path):
		var sheet := Image.load_from_file(ProjectSettings.globalize_path(path))
		if sheet != null:
			return ImageTexture.create_from_image(sheet.get_region(Rect2i(0, 0, 64, 64)))
	if not ResourceLoader.exists(path): return null
	var a := AtlasTexture.new()
	a.atlas = load(path)
	a.region = Rect2(0, 0, 64, 64)
	return a


func _show_planet(i: int) -> void:
	if _planets.is_empty():
		return
	_pi = clampi(i, 0, _planets.size() - 1)
	for k in _planet_btns.size():
		var on := k == _pi
		_planet_btns[k].modulate = Color(1.2, 1.2, 1.2) if on else Color(0.62, 0.62, 0.62)
		_planet_btns[k].add_theme_stylebox_override("normal", UITheme.box(Color(0.12, 0.18, 0.16, 0.9) if on else Color(0.06, 0.09, 0.09, 0.7),
			UITheme.WARM if on else Color(0.2, 0.26, 0.24), 1))
	_layout()
	_hover = -1
	_refresh_info()
	_map.queue_redraw()
	_save_cfg()


## 把这颗星球的区块缩放到地图区里：横竖各自缩（不等比），一格最多 unit 像素（区块少的星球不会撑成一大块）；整张图居中
func _layout() -> void:
	_blocks.clear()
	var p: Dictionary = _planets[_pi]
	var rooms: Array = p["rooms"]
	if rooms.is_empty():
		return
	var all: Rect2 = rooms[0]["at"]
	for r in rooms:
		all = all.merge(r["at"])
	var sx := MAP_RECT.size.x / maxf(all.size.x, 0.001)
	var sy := MAP_RECT.size.y / maxf(all.size.y, 0.001)
	var unit := float(p["unit"])
	if unit > 0.0:
		sx = minf(sx, unit)
		sy = minf(sy, unit)
	var off := ((MAP_RECT.size - all.size * Vector2(sx, sy)) / 2.0).floor()
	for r in rooms:
		var a: Rect2 = r["at"]
		var p0 := (off + (a.position - all.position) * Vector2(sx, sy)).round()
		var p1 := (off + (a.end - all.position) * Vector2(sx, sy)).round()
		_blocks.append({"room": r, "rect": Rect2(p0 + Vector2(1, 1), p1 - p0 - Vector2(2, 2))})


func _block_at(pos: Vector2) -> int:
	for i in range(_blocks.size() - 1, -1, -1):
		if (_blocks[i]["rect"] as Rect2).has_point(pos):
			return i
	return -1


func _map_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		var h := _block_at(e.position)
		if h != _hover:
			_hover = h
			_refresh_info()
			_map.queue_redraw()
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		var h := _block_at(e.position)
		if h >= 0:
			_go(_planets[_pi], _blocks[h]["room"])


func _refresh_info() -> void:
	if _hover < 0 or _hover >= _blocks.size():
		_info.text = "绿边 = 能进去走    蓝边 = 只有图，点了看图    灰 = 还没做    黄边 = 你在这儿"
		_info.add_theme_color_override("font_color", UITheme.TEXT_DIM)
		return
	var r: Dictionary = _blocks[_hover]["room"]
	var how := "还没做，进不去"
	match _kind(r):
		"scene":
			how = "点击进入   " + str(r["scene"]).get_file()
		"story":
			how = "点击进入   正篇「%s」这一章的自由探索" % r["story"]
		"view":
			how = "只有图，点击看图"
	_info.text = "%s    %s" % [r["name"], how]
	_info.add_theme_color_override("font_color", UITheme.TEXT)


func _draw_map() -> void:
	var p: Dictionary = _planets[_pi]
	var by := {}
	for b in _blocks:
		by[b["room"]["id"]] = b["rect"]
	# 区块之间的路：先画，方块盖在上面，只露出两块之间那一截
	for l in p["links"]:
		if l is Array and l.size() == 2 and by.has(str(l[0])) and by.has(str(l[1])):
			var a: Rect2 = by[str(l[0])]
			var b: Rect2 = by[str(l[1])]
			_map.draw_line(a.get_center().round(), b.get_center().round(), Color(0.75, 0.8, 0.7, 0.55), 2.0)
	var f := UITheme.font()
	for i in _blocks.size():
		var room: Dictionary = _blocks[i]["room"]
		var rc: Rect2 = _blocks[i]["rect"]
		var kind := _kind(room)
		var here := _is_here(room)
		var edge := C_PLAY if kind in ["scene", "story"] else (C_VIEW if kind == "view" else C_NONE)
		_map.draw_rect(rc, Color(0.07, 0.1, 0.1) if kind != "" else Color(0.05, 0.06, 0.06))
		var t := _tex(_thumb_path(p, room))
		if t == null and room.has("preview"):
			t = _tex(str(room.preview))
		if t != null:
			# 小图铺满方块：等比放大到盖住，多出来的裁掉
			var ts := t.get_size()
			var k := maxf(rc.size.x / ts.x, rc.size.y / ts.y)
			var src := Rect2((ts - rc.size / k) / 2.0, rc.size / k)
			_map.draw_texture_rect_region(t, rc, src, Color(1, 1, 1) if i == _hover or here else Color(0.78, 0.78, 0.78))
		# 名字：方块底下一条深底。一行放不下就折行（窄高的方块一行一两个字往上摞），连折行都放不下才截掉后面的
		var lines := _wrap(f, str(room["name"]), rc.size.x - 4.0, maxi(1, int((rc.size.y - 2.0) / 13.0)))
		var sh := lines.size() * 13.0 + 1.0
		_map.draw_rect(Rect2(rc.position.x, rc.end.y - sh, rc.size.x, sh), Color(0.02, 0.04, 0.04, 0.78))
		for li in lines.size():
			_map.draw_string(f, Vector2(rc.position.x + 3, rc.end.y - 3 - (lines.size() - 1 - li) * 13.0), lines[li],
				HORIZONTAL_ALIGNMENT_LEFT, -1, FS, UITheme.TEXT if kind != "" else UITheme.TEXT_DIM)
		var c := C_HERE if here else (edge.lightened(0.35) if i == _hover else edge)
		_map.draw_rect(Rect2(rc.position + Vector2(0.5, 0.5), rc.size - Vector2(1, 1)), c, false, 1.0)
		if here or i == _hover:
			_map.draw_rect(Rect2(rc.position + Vector2(1.5, 1.5), rc.size - Vector2(3, 3)), Color(c, 0.6), false, 1.0)


## 名字折成最多 max_lines 行，每行不超过 w 像素。先去掉「（……）」的说明再折；编号（「13 澡堂」的 13）单独占一行
func _wrap(f: Font, name: String, w: float, max_lines: int) -> PackedStringArray:
	var out := PackedStringArray()
	if f.get_string_size(name, HORIZONTAL_ALIGNMENT_LEFT, -1, FS).x <= w:
		out.append(name)
		return out
	var k := name.find("（")
	if k > 0:
		name = name.substr(0, k)
	var line := ""
	for part in name.split(" ", false):
		if line != "":
			out.append(line)
			line = ""
		for ch in part:
			if line != "" and f.get_string_size(line + ch, HORIZONTAL_ALIGNMENT_LEFT, -1, FS).x > w:
				out.append(line)
				line = ""
			line += ch
	if line != "":
		out.append(line)
	if out.size() > max_lines:
		out.resize(max_lines)
	return out


## 看图：原大（和游戏里一样一格一像素），比屏幕大的图跟着鼠标挪
func _draw_viewer() -> void:
	_viewer.draw_rect(Rect2(Vector2.ZERO, VIEW), Color(0.02, 0.03, 0.03))
	if _view_tex == null:
		return
	var ts := _view_tex.get_size()
	var m := _viewer.get_local_mouse_position() / VIEW
	var pos := Vector2.ZERO
	for ax in 2:
		pos[ax] = floorf((VIEW[ax] - ts[ax]) / 2.0) if ts[ax] <= VIEW[ax] else -roundf(clampf(m[ax], 0.0, 1.0) * (ts[ax] - VIEW[ax]))
	_viewer.draw_texture(_view_tex, pos)
	_viewer.draw_string(UITheme.font(), Vector2(6, 264), "点一下关", HORIZONTAL_ALIGNMENT_LEFT, -1, FS, Color(1, 1, 1, 0.5))


# ======================================================================= 传送
func _go(planet: Dictionary, room: Dictionary) -> void:
	match _kind(room):
		"view":
			_view_tex = _tex(str(room["view"]))
			_viewer.visible = _view_tex != null
			_viewer.queue_redraw()
		"scene":
			if not ResourceLoader.exists(str(room["scene"])):
				push_warning("DevWarp：没有这个场景 " + str(room["scene"]))
				return
			_clear_story_metas()
			if str(room.get("entry", "")) != "":
				get_tree().set_meta("cloud_entry", str(room["entry"]))
			_swap(str(room["scene"]))
		"story":
			# 和 F12 地图点别的章的方块一样：重新载入正篇，进那一章的自由探索，站在那个房间（level_forest._free_pick / _free_spawn）
			_clear_story_metas()
			Engine.set_meta(CF.CHAPTER_META, str(room["story"]))
			Engine.set_meta(CF.PICK_META, true)
			Engine.set_meta(LF_FREE, str(room["room"]))
			Engine.set_meta(LF_FREE_CH, str(room["story"]))
			_swap(STORY_SCENE)


func _to_title() -> void:
	_clear_story_metas()
	Engine.set_meta(LF_BACK, true)
	_swap(STORY_SCENE)


## 上一次传送留下的「进哪一章、自由探索哪个房间」都清掉，免得带到下一个地方
func _clear_story_metas() -> void:
	CF.reset()
	if get_tree().has_meta("cloud_entry"): get_tree().remove_meta("cloud_entry")
	for m in [LF_FREE, LF_FREE_CH, "level_forest_dev_beat", "level_forest_dev_stage"]:
		if Engine.has_meta(m):
			Engine.remove_meta(m)


## 换场景：先把旧场景整个 free 掉再载入（和 chapter_flow.hard_reload 一个道理：正篇剧情播到一半也能走，挂着的 await 跟着作废）
func _swap(path: String) -> void:
	close()
	get_tree().paused = false
	Engine.time_scale = 1.0
	var sb := get_tree().root.get_node_or_null("SceneBrowser")      # F1~F5 开小样时挂的「Esc 回标题」：换了地方它的名字就不对了
	if sb != null:
		sb.queue_free()
	_swap_now.call_deferred(path)


func _swap_now(path: String) -> void:
	var tree := get_tree()
	var s := tree.current_scene
	if s != null:
		s.get_parent().remove_child(s)
		s.free()
	tree.change_scene_to_file(path)


# ======================================================================= 出小图 / 自测（-- --warp_shots[=星球]）
func _frames(n: int) -> void:
	for _i in n:
		await get_tree().process_frame


func _shots(only: String) -> void:
	_shooting = true
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(THUMB_DIR))
	var ok := 0
	var fail: Array[String] = []
	await _frames(30)
	for p in _planets:
		if only != "" and only != str(p["id"]):
			continue
		for room in p["rooms"]:
			var kind := _kind(room)
			var out := ProjectSettings.globalize_path(_thumb_path(p, room))
			var img: Image = null
			if kind == "view":
				var t := _tex(str(room["view"]))
				if t != null:
					img = t.get_image()
			elif kind != "":
				_go(p, room)
				await _frames(170 if kind == "story" else 100)
				if _is_here(room):
					RenderingServer.force_draw(false)
					img = get_viewport().get_texture().get_image()
			if img == null:
				if kind != "":
					fail.append("%s/%s" % [p["id"], room["id"]])
					print("WARP_SHOT FAILED %s/%s" % [p["id"], room["id"]])
				continue
			img.convert(Image.FORMAT_RGB8)
			var h := 90
			var w := clampi(roundi(float(img.get_width()) * h / float(img.get_height())), 16, 480)
			img.resize(w, h, Image.INTERPOLATE_LANCZOS)
			img.save_png(out)
			ok += 1
			print("WARP_SHOT ok %s/%s (%s)" % [p["id"], room["id"], kind])
	print("WARP_SHOTS_DONE ok=%d fail=%d %s" % [ok, fail.size(), " ".join(fail)])
	get_tree().quit(0 if fail.is_empty() else 1)
