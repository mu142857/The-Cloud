extends "res://planets/scripts/look_hero.gd"
## 商业城里的主角：动作全是 look_hero.gd 的。穿上律师袍就把画她的那张图换成袍子那张，两边一格对一格（tools/oscar_robe.py），脱下换回来。
## 背包里一点就换（oscar_bag.gd 改 ROBE.worn，这里每个物理帧看一眼）。砂岩星的文件一个不动。
const ROBE := preload("res://planets/scripts/oscar_robe.gd")
const SLEEVE := preload("res://planets/scripts/oscar_mall/robe_climb.gdshader")
const LONGER := 6.0                    # 袍子的下摆比大衣低几行，触手从更低的地方出来

var _robed := false

func _ready() -> void:
	super()
	_change()

func tick(dt: float) -> void:
	if _robed != ROBE.worn:
		_change()
		b._hem_v += 40.0 * b.facing      # 换上、脱下，下摆荡一下
	super(dt)

func _change() -> void:
	_robed = ROBE.worn
	(_arms.material as ShaderMaterial).shader = SLEEVE if _robed else CLIMB
	for c: ColorRect in [_coat, _arms, _front]:
		(c.material as ShaderMaterial).set_shader_parameter("sheet", ROBE.art("robe") if _robed else SHEET)

func _put(c: ColorRect, d: Dictionary) -> void:
	if _robed and d.has("hem") and b.mode in ["ground", "air", "climb"] and b.flat <= 0.02:
		d = d.duplicate()
		d["hem"] = float(d["hem"]) + LONGER
	super(c, d)

## 蜷成一团：和 look_hero.gd 里的一样，只有缩好的那几张图不同。那边改了，这里要跟着改。
func hide_now() -> void:
	if not _robed:
		super()
		return
	if state != FREE: return
	_feel(player.feet() - Vector2(0, 1), true)
	if player.state == "ground": _planks(player.feet() - Vector2(0, 1))      # 桥、吊床踩着是弯的，变的东西照弯的摆
	_wire(player.feet() - Vector2(0, 1), 0.0)
	_begin_curl()
	if _watched():                  # 有人盯着：蜷一下就弹回来
		_bounce(0.0)
		return
	_finish_job()
	_lean_at = INF
	for i in MIMIC.CW: _drops[i] = _drop_at(i - MIMIC.FX)
	_pad = 0
	var land := PackedInt32Array()                           # 真的坡。身子歪不过 7 格，变成的东西要贴着地
	for i in MIMIC.CW: land.append(_land_at(i - MIMIC.FX))
	for i in MIMIC.CW: _pad = maxi(_pad, maxi(-_drops[i], -land[i]))
	var feet: Vector2 = player.feet()
	var job := player.area.mimic_source(feet) as Dictionary
	job["x"] = feet.x
	var both := _rgba(ROBE.art("robe_ball"))                                  # 三块：朝右缩好的她；同一个位置上整顶帽子和牌子（手没挡着的样子）；朝左缩好的她。缩好的两块就是她最后一格的样子，一个点不差，接上去不闪
	var three := both.get_width() >= MIMIC.CW * 3
	for i in 2:
		var im := both.get_region(Rect2i((2 if i == 0 and player.facing < 0 and three else i) * MIMIC.CW, 0, MIMIC.CW, MIMIC.CH))
		if player.facing < 0 and (i == 1 or not three):                     # 帽子那块翻过来，脚心还在 FX 那一列
			im.flip_x()
			var o := Image.create_empty(MIMIC.CW, MIMIC.CH, false, Image.FORMAT_RGBA8)
			o.blit_rect(im, Rect2i(0, 0, MIMIC.CW - 1, MIMIC.CH), Vector2i(1, 0))
			im = o
		job["ball" if i == 0 else "full"] = im
	job["tip"] = _rgba(TIP)
	job["tip_side"] = 1 if int(feet.x) % 2 == 0 else -1
	job["drops"] = _drops.duplicate()
	job["land"] = land
	job["pad"] = _pad
	_job_out = {}
	_job = WorkerThreadPool.add_task(_compute.bind(job, _job_out))
	_bump_t = 9.0
	state = CURLING
	_t = 0.0
