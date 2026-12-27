extends "res://planets/scripts/look.gd"
## 晨的样子。精灵和动画时长照旧工程 ../云/scripts/chen.gd：动画永远 100ms 一帧。
## 缺的动作（以后要请奥斯卡画）：跳起 / 下落、爬梯。现在跳和落借走路的一帧，爬梯借待机帧。
##
## 身上的光（受光边、斗篷暗部染色、头发光晕、脚下接触阴影）是从旧工程的 chen.gd / chen_fx.gd 搬来的，着色器一样。

const SHEET := preload("res://planets/art/chen/chen_oscar.png")
const LIGHT_SHADER := preload("res://planets/scripts/chen_light.gdshader")
const HEADS_JSON := "res://planets/data/chen_heads.json"
const FRAME := Vector2i(68, 60)
const ANIMS := {
	"run": {"frames": [18, 19, 20, 21, 22, 23], "foot_y": 57},
	"run_start": {"frames": [15, 16, 17], "loop": false, "then": "run", "foot_y": 56},
	"run_stop": {"frames": [24, 25], "loop": false, "then": "idle", "foot_y": 57},
	"idle": {"frames": [7, 8, 9, 10], "foot_y": 56},
	"idle_eye": {"frames": [11, 12, 13, 14], "ms": [100, 100, 700, 100], "loop": false, "then": "idle", "foot_y": 56},
	"jump": {"frames": [19], "foot_y": 57},
	"fall": {"frames": [22], "foot_y": 57},
	"climb": {"frames": [7], "foot_y": 56},
}
const FOOT_X := 28
const HALO_A := 0.14               # 头发光晕的不透明度（加法混合）
const HALO_R := 12
const SHADOW := Color(0.0, 0.0, 0.0, 0.32)

var sprite := Sprite2D.new()
var halo := Sprite2D.new()
var shadow := Node2D.new()
var mat := ShaderMaterial.new()
var env := {}
var heads: Array = []
var anim := "idle"
var anim_i := 0
var anim_t := 0.0
var blink_t := 3.0

func _ready() -> void:
	shadow.draw.connect(_draw_shadow)
	add_child(shadow)
	halo.texture = _halo_texture()
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	halo.material = add
	add_child(halo)
	mat.shader = LIGHT_SHADER
	sprite.texture = SHEET
	sprite.centered = false
	sprite.region_enabled = true
	add_child(sprite)
	var j = JSON.parse_string(FileAccess.get_file_as_string(HEADS_JSON))
	if j is Dictionary: heads = j.get("heads", [])
	set_env({})
	_show_frame()

func set_env(cfg: Dictionary) -> void:
	env = cfg
	sprite.material = null if cfg.is_empty() else mat
	halo.visible = not cfg.is_empty()
	shadow.visible = not cfg.is_empty()
	if cfg.is_empty(): return
	mat.set_shader_parameter("tint", cfg.tint)
	mat.set_shader_parameter("tint_amt", cfg.tint_amt)
	mat.set_shader_parameter("rim_color", cfg.rim)
	mat.set_shader_parameter("rim_amt", cfg.rim_amt)
	mat.set_shader_parameter("rim_back", cfg.back)
	var h: Color = cfg.halo
	halo.modulate = Color(h.r, h.g, h.b, HALO_A)

func tick(dt: float) -> void:
	var m: String = player.motion()
	match m:
		"climb", "hang": _set_anim("climb")
		"jump", "fall": _set_anim(m)
		"run":
			if anim not in ["run", "run_start"]: _set_anim("run_start")
		"stop":
			if anim in ["run", "run_start"]: _set_anim("run_stop")
		_:
			if anim not in ["idle", "idle_eye", "run_stop"]: _set_anim("idle")
	if anim == "idle":
		blink_t -= dt
		if blink_t <= 0.0:
			blink_t = randf_range(2.5, 5.0)
			if randf() < 0.25: _set_anim("idle_eye")
	var spec: Dictionary = ANIMS[anim]
	var frames: Array = spec.frames
	var ms = spec.get("ms", 100)
	var dur := (float(ms[anim_i]) if ms is Array else float(ms)) / 1000.0
	anim_t += dt
	if anim_t >= dur:
		anim_t -= dur
		anim_i += 1
		if anim_i >= frames.size():
			if spec.get("loop", true):
				anim_i = 0
			else:
				anim_i = frames.size() - 1
				if spec.has("then"): _set_anim(str(spec.then))
	_show_frame()

func _set_anim(n: String) -> void:
	if anim == n: return
	anim = n
	anim_i = 0
	anim_t = 0.0

func _show_frame() -> void:
	var spec: Dictionary = ANIMS[anim]
	var f: int = spec.frames[mini(anim_i, spec.frames.size() - 1)]
	sprite.region_rect = Rect2(f * FRAME.x, 0, FRAME.x, FRAME.y)
	sprite.flip_h = player != null and player.facing < 0
	sprite.offset = Vector2(-(FRAME.x - FOOT_X) if sprite.flip_h else -FOOT_X, -int(spec.foot_y))
	if env.is_empty(): return
	# 受光边的方向是「纹理里」的方向：翻身时抵掉翻转，光还是从同一边来
	var d: Vector2 = (env.dir as Vector2).normalized()
	if sprite.flip_h: d.x = -d.x
	mat.set_shader_parameter("rim_dir", d)
	if f < heads.size():
		var hx := float(heads[f][0]) + 0.5
		halo.position = (Vector2(FRAME.x - hx if sprite.flip_h else hx, float(heads[f][1]) + 0.5) + sprite.offset).round()
	shadow.visible = player != null and player.state == "ground"
	shadow.queue_redraw()

## 三行硬边像素，只压在地面上（脚底那行 = 地面最上面一行），往下越来越窄、越来越淡。腾空帧窄一点
func _draw_shadow() -> void:
	var f := int(sprite.region_rect.position.x) / FRAME.x
	var w := 7 if f in [19, 22] else 9
	var x := (-3 * int(player.facing) if anim.begins_with("run") else 0) - w
	draw_shadow_row(x, 0, 2 * w + 1, 1.0)
	draw_shadow_row(x + 2, 1, 2 * w - 3, 0.75)
	draw_shadow_row(x + 5, 2, 2 * w - 9, 0.45)

func draw_shadow_row(x: int, y: int, w: int, k: float) -> void:
	shadow.draw_rect(Rect2(x, y, w, 1), Color(SHADOW.r, SHADOW.g, SHADOW.b, SHADOW.a * k))

## 分档的光晕：中心最亮，往外几档硬边地淡下去
func _halo_texture() -> ImageTexture:
	var n := HALO_R * 2 + 1
	var img := Image.create_empty(n, n, false, Image.FORMAT_RGBA8)
	for y in n:
		for x in n:
			var d := Vector2(x - HALO_R, y - HALO_R).length() / (HALO_R + 0.5)
			img.set_pixel(x, y, Color(1, 1, 1, floor(clampf(1.0 - d, 0.0, 1.0) * 5.0 + 0.5) / 5.0))
	return ImageTexture.create_from_image(img)
