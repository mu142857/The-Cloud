extends "res://scripts/hero_light_test.gd"
## 主角融进场景的试玩（2026-12-25）：scenes/hero_hide_test.tscn，编辑器里打开按 F6。
## 作者：「按下一个键就根据场景融入到场景里面」。
##   ←→ / A D 走，Shift 快走；↓ / S 摆个姿势装成背景；再按一次 ↓、或者一走，就变回来。
##   1～6、[ ]、L、- =、R、Esc 和 scenes/hero_light_test.tscn 一样（场景、光照、窗口都是它搭的）。
##   V 换成上一版（蜷成一团变成身边的东西）对比着看。
## 主角是 scripts/hero_pose.gd（上一版 scripts/hero_hide.gd）；这里只多做一件事：把当前场景里能学的几层和物件找出来给他（_sources）。
## 命令行：--pose=star 固定用一个姿势（名字见 hero_pose.gd 的 POSES），--old 用上一版；多一个动作：--do=…,down@2  在第 2 秒按 ↓；--hidetest  把所有场景的几个位置都躲一遍再出来，坏了就报错退出（--only=房间,房间 只走这几个；--hideshots=目录 每处躲好时存一张图，不再出来）。

const HERO := preload("res://scripts/hero_pose.gd")          # 现在用的：摆搞笑姿势，身上变成背后的景
const HERO_OLD := preload("res://scripts/hero_hide.gd")      # 上一版：蜷成一团，变成身边的东西（按 V 换着看）
const HINT2 := {"zh": "←→ 走   ↓ 融进场景，再按一次或一走就变回来   1-6 / [ ] 换场景   L 光照", "en": "←→ move   ↓ blend in, again or move to change back   1-6 / [ ] scene   L lighting",
	"fr": "←→ marcher   ↓ se fondre, encore ou bouger = retour   1-6 / [ ] lieu   L lumière"}

## 自动走一遍时每个房间站在哪几处（房间 x）
const SPOTS := {"river_bank": [420.0, 880.0, 1000.0, 1345.0, 1790.0], "market": [160.0, 350.0, 600.0, 1060.0, 1320.0], "stairwell": [215.0, 290.0, 390.0, 430.0],
	"oldstreet": [120.0, 300.0, 670.0, 870.0, 1235.0], "warehouse": [60.0, 400.0, 790.0, 890.0, 1040.0, 1200.0], "southbridge": [150.0, 500.0, 900.0, 1420.0, 1740.0]}

var _downs: Array = []
var _old := false
var _force := ""                    # --pose=star：固定用这个姿势
var _cache := {}                    # 贴图 -> Image


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--pose="):
			_force = a.trim_prefix("--pose=")
		elif a == "--old":
			_old = true
		elif a.begins_with("--do="):
			for s in a.trim_prefix("--do=").split(","):
				if s.begins_with("down@"):
					_downs.append(float(s.get_slice("@", 1)))
	super()
	_script = _script.filter(func(s: Array) -> bool: return not s[0] in _downs)
	_lab.text = HINT2.get(I18n.lang, HINT2["en"])
	_lab.visible = _lab.visible and not "--hidetest" in OS.get_cmdline_user_args()
	if "--hidetest" in OS.get_cmdline_user_args():
		_hide_test()


func _new_hero() -> Hero:
	if _old:
		return HERO_OLD.new()
	var h := HERO.new()
	h.force = _force
	return h


func _process(delta: float) -> void:
	super(delta)
	var h := hero as HeroHide
	if h.state != HeroHide.FREE:
		if h.dir != 0:
			h.come_out()
		h.dir = 0
	while not _downs.is_empty() and _t >= _downs[0]:
		_downs.pop_front()
		_toggle()


func _toggle() -> void:
	var h := hero as HeroHide
	if h.state == HeroHide.FREE:
		h.sources = _sources()
	h.toggle()


func _unhandled_key_input(e: InputEvent) -> void:
	if e.pressed and not e.echo and e.keycode in [KEY_DOWN, KEY_S]:
		_toggle()
		return
	if e.pressed and not e.echo and e.keycode == KEY_V:
		_old = not _old
		_enter(_room, hero.position.x - (stage.origin.x if stage != null else 0.0))
		return
	super(e)


# ===================================================================== 能学的东西
## 主层（跟镜头一起走、不在人前面的几层）和摆着的物件，各给一张图：物件单独给，贴着墙放的箱子也能整个认出来
func _sources() -> Array:
	var out: Array = []
	if stage != null:
		for L: Dictionary in stage._layers:
			var c: Dictionary = L["cfg"]
			if float(c.get("scroll", 1.0)) != 1.0 or c.get("front", false) or float(c.get("alpha", 1.0)) < 0.9:
				continue
			if str(c.get("id", "")) == "light":
				continue
			var s: Sprite2D = L["node"]
			out.append({"img": _image(s.texture), "off": s.global_position, "repeat": L["tile"]})
		for oid in stage.objects:
			var s: Sprite2D = stage.objects[oid]
			if s.visible and s.z_index < 50 and absf(s.global_position.x - hero.position.x) < 260.0:
				var foot := s.global_position + Vector2(0, s.texture.get_height())
				if s.texture.get_height() < 16 or absf(foot.y - stage.ground_y(foot.x)) > 14.0:         # 挂着的、铺在地上的不学
					continue
				var w := s.texture.get_width() / s.hframes
				out.append({"img": _image(s.texture).get_region(Rect2i(s.frame * w, 0, w, s.texture.get_height())), "off": s.global_position})
	else:
		var s: Sprite2D = scene.get_node("Main/Sprite")
		out.append({"img": _image(s.texture), "off": s.global_position - (s.region_rect.position if s.region_enabled else Vector2.ZERO), "repeat": true})
	return out


func _image(t: Texture2D) -> Image:
	if not _cache.has(t):
		var im := t.get_image()
		if im.is_compressed():
			im.decompress()
		im.convert(Image.FORMAT_RGBA8)
		_cache[t] = im
	return _cache[t]


# ===================================================================== 自动走一遍
func _hide_test() -> void:
	var bad := 0
	var rooms := _names()
	var shots := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="):
			rooms = Array(a.trim_prefix("--only=").split(","))
		elif a.begins_with("--hideshots="):
			shots = a.trim_prefix("--hideshots=")
			_scale = 1
			_window()
	for room: String in rooms:
		for x: float in SPOTS.get(room, [200.0, 420.0, 760.0]):
			_enter(room, x)
			await get_tree().process_frame
			var h := hero as HeroHide
			var at := h.position
			_toggle()
			for i in 3000:                      # 变形在后台线程里算，这里的帧可能跑得比真时间快
				await get_tree().process_frame
				if h.state == HeroHide.HIDDEN and h._act_t > 0.3:
					break
			var ok := h.state == HeroHide.HIDDEN and (h._fake.visible or h is HeroPose)
			if shots != "":
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png("%s/%s_%04d.png" % [shots, room, x])
				continue
			_toggle()
			for i in 100:
				await get_tree().process_frame
			ok = ok and h.state == HeroHide.FREE and h._view.visible and h._spr.visible and absf(h.position.x - at.x) < 2.0 and absf(h.position.y - at.y) < 10.0      # 站在楼梯上，身子的高低会跟着脚慢慢找
			print("HERO_HIDE %s %d %s %s 状态%d %s" % [room, x, h.last.get("kind"), h.last.get("size"), h.state, "ok" if ok else "BAD"])
			bad += 0 if ok else 1
	print("HERO_HIDE_QA ", "PASS" if bad == 0 else "FAIL %d" % bad)
	get_tree().quit(bad)
