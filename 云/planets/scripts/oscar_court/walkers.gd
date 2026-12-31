extends Node2D
## 法务街上的一排行人，2026-12-30。人、步子、快慢全是作者那一排（scripts/city_crowd.gd，藏起来照样在走）的，这里只管画在哪。
## 往西走的大多数进西口地铁：上三级台阶，走到平台，顺着楼梯往光里下去；往东走的从那里头上来。只有每 every 个里的一个接着往法院走。
## 一排两个节点：街上的画在墙前面，进了门洞的（inside）画在墙后面，墙把他们盖住。
const UMBRELLA := 8                    # 帧图里第 8、9 排撑着伞
const STEP := 7.0                      # 上一级往前几格
const SWAP := 14.0                     # 走进去多少格以后换到墙后面
const GONE := 46.0

var src: Node2D
var every := 0                         # 0：一个也不往法院走
var inside := false
var gate := 92.0
var foot := 10.0
var stair := 24.0                      # 从台阶脚到往下的楼梯
var treads: Array = []
var cam: Camera2D
var clock := 0.0


func setup(row: Node2D, keep: int, within: bool, look: Camera2D, rises: Array) -> void:
	src = row
	every = keep
	inside = within
	cam = look
	treads = rises
	row.hide()
	if within:
		var m := ShaderMaterial.new()
		m.shader = preload("res://planets/scripts/oscar_court/crowd_in.gdshader")
		for one: String in ["lo", "hi", "rim", "glow"]:
			m.set_shader_parameter(one, row.get(one))
		material = m
	else:
		material = row.material


func _process(dt: float) -> void:
	clock += dt
	queue_redraw()


## 第 i 个人走到 x 时：[脚底那一行, 多实, 在不在墙后面]。
func way(i: int, x: float) -> Array:
	var y := float(src.feet_y)
	var u := gate + foot - x
	if u <= 0.0 or (every > 0 and i % every == 1):
		return [y, 1.0, false]
	for k in treads.size():
		y = lerpf(y, treads[k] - 1.0, smoothstep(k * STEP, (k + 1) * STEP, u))
	return [y + 0.75 * maxf(0.0, u - stair), 1.0 - smoothstep(stair, GONE, u), u > SWAP]


func _draw() -> void:
	var fw := float(src.frame_size.x)
	var fh := float(src.frame_size.y)
	var left := cam.position.x - 240.0 - fw
	var right := cam.position.x + 240.0 + fw
	var seen: Array = []
	for i in src._p.size():
		var p: Dictionary = src._p[i]
		var x := float(p.x) + 960.0 * ceilf((left - float(p.x)) / 960.0)
		while x < right:
			var at := way(i, x)
			if at[2] == inside and at[1] > 0.0:
				seen.append([p, roundf(x), roundf(at[0]), at[1], i])
			x += 960.0
	if not inside:
		var sw := maxf(2.0, roundf(fh * 0.24))
		for one: Array in seen:
			draw_rect(Rect2(roundf(one[1] - fw * 0.03 - sw * 0.5), one[2] + 1.0, sw, 2.0), Color(0, 0, 0, src.shadow))
	for one: Array in seen:
		_person(one[0], one[1], one[2], one[3], one[4], fw, fh)


func _person(p: Dictionary, x: float, feet: float, solid: float, i: int, fw: float, fh: float) -> void:
	var f := int(p.t / p.cycle * src.frames) % int(src.frames)
	var from := Rect2(f * fw, p.type * fh, fw, fh)
	var at := Vector2(roundf(x - fw * 0.5), feet - fh + 1.0)
	var ink := Color(p.col, solid)
	var way_ := 1.0 if p.dir > 0 else -1.0
	var wet: bool = p.type >= UMBRELLA
	# 撑伞的每隔几秒抖一下伞：伞面左右错一格，水从两边甩出去
	var beat := fposmod(clock + i * 1.7, 5.3)
	var top := roundf(fh * 0.11) if wet and beat < 0.36 else 0.0
	draw_set_transform(at + Vector2(0.0 if way_ > 0 else fw, 0), 0.0, Vector2(way_, 1))
	if top > 0.0:
		draw_texture_rect_region(src.texture, Rect2(1.0 if int(beat / 0.09) % 2 == 0 else -1.0, 0, fw, top), Rect2(from.position, Vector2(fw, top)), ink)
	draw_texture_rect_region(src.texture, Rect2(0, top, fw, fh - top), Rect2(from.position + Vector2(0, top), Vector2(fw, fh - top)), ink)
	draw_set_transform(Vector2.ZERO)
	if not wet or inside:
		return
	for k in 4:
		var side := -1.0 if k % 2 == 0 else 1.0
		var rim := at + Vector2(roundf(fw * (0.5 + side * 0.36)), roundf(fh * 0.105))
		var t := fposmod(clock * 1.1 + i * 0.37 + k * 0.29, 1.0)
		var drop := Vector2(0, 150.0 * t * t)
		if beat < 0.7:                                   # 抖出去的那几滴斜着飞
			t = beat
			drop = Vector2(side * (26.0 + k * 9.0) * t, -20.0 * t + 190.0 * t * t)
		var spot := (rim + drop).round()
		if spot.y < feet:
			draw_rect(Rect2(spot, Vector2(1, 2)), Color(src.rim, 0.75))
