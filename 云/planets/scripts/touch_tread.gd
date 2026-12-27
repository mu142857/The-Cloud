extends RefCounted
## 站得上去、踩了才动的几样，各照自己的料来：菜筐瘪、瓦片磕、翻了的大车歪、破车架前后滚、草料包压出坑、土屋顶掉土。
## touch.gd 的规矩见 touch_things.gd 开头。格子是 ../云/tools/sand_town/踩得动/出.py 画的，tools/touch_tread.py 写成 data/maps/touch_踩_*.json；手感的数在 data/touch.json。
## 菜筐、大车、破车架、草料包是跨块的大图（stream.gd 的 wides，d.wide = 图名），这里只换它显示哪一格；瓦片、罐子盖在原画上，往上翘一格。
## 都不碰能不能站、站多高，只把画出来的她往下挪几像素。

const T := preload("res://planets/scripts/touch_things.gd")

static func make(type: String) -> RefCounted:
	match type:
		"basket": return Basket.new()
		"axle": return Axle.new()
		"cart": return Cart.new()
		"bale": return Bale.new()
		"tile": return Tile.new()
		"eave": return Eave.new()
	return null

# ================================================================ 换大图的格子
class Wide extends T.Thing:
	var on := false                  # 她这会儿踩着
	var u := 0.0                     # 她在这张图里第几列
	var now := -1                    # 显示第几格，-1 = 原图
	var left := 0.0
	var _node: Node
	var _was: Texture2D
	var _shown := -1
	func setup() -> void: left = float(d.left)
	func watch() -> bool:            # 落上来的那一下返回 true
		var me: Dictionary = host.me
		var had := on
		on = me.here and me.ground and me.x >= float(d.x0) and me.x <= float(d.x1) and absf(me.y - y) < 5.0
		if on: u = me.x - left
		return on and (not had or host.hit > 0.0)
	func show_cell() -> void:
		var node: Node = null
		for w: Dictionary in host.area.stream.wides:
			if str(w.spec.pic).get_file().get_basename() == str(d.wide): node = w.node
		if not is_instance_valid(node): node = null
		if node == null or node == _node and _shown == now:
			if node == null: _node = null
			return
		if node != _node: _was = (node as Sprite2D).texture      # 走远了会放掉，再来是新的一个
		_node = node
		_shown = now
		if now < 0:
			(node as Sprite2D).texture = _was
			return
		var one := AtlasTexture.new()
		var c: Array = pic.cells[now]
		one.atlas = host.tex
		one.region = Rect2(c[0], c[1], c[2], c[3])
		(node as Sprite2D).texture = one
	func dip() -> int: return 0
	func sag(f: Vector2) -> int:
		return dip() if on and absf(f.y - y) < 5.0 and f.x >= float(d.x0) and f.x <= float(d.x1) else 0
	func near_peak() -> int:
		var best := 0
		for i: int in pic.peak.size(): if absf(u - float(pic.peak[i])) < absf(u - float(pic.peak[best])): best = i
		return best
	func column(row: Array) -> int: return int(row[clampi(int(u), 0, row.size() - 1)])

# ================================================================ 菜筐：脚下那只瘪一点，松开慢慢鼓回来，不弹过头
class Basket extends Wide:
	var a := 0.0
	var which := 0
	var lv := 0
	func step(dt: float) -> bool:
		if watch():
			host.small(self, clampf(host.hit / 40.0, 0.0, 7.0))
			a = maxf(a, 1.0 + clampf(host.hit * float(rule.hit), 0.0, 1.0))
		if on and near_peak() != which:
			which = near_peak()
			a = maxf(a, 1.3)
			host.small(self, -3.0)
		var to := 1.0 if on else 0.0
		a = move_toward(a, to, dt / float(rule.back))
		lv = clampi(notch(a, lv), 0, 2)
		now = -1 if lv == 0 else which * 2 + lv - 1
		show_cell()
		return false
	var said := -99.0
	func dip() -> int: return 0 if now < 0 else column(pic.dips[now])

# ================================================================ 翻了的大车：板搁在轮子上，站哪头歪哪头，轮子跟着转小半格，穗子慢半拍
class Axle extends Wide:
	var a := 0.0
	var v := 0.0
	var lv := 0
	var tail := 0.0                  # 穗子
	var tv := 0.0
	var tl := 0
	var quiet := 0.0
	func step(dt: float) -> bool:
		if watch():
			quiet = 0.0
			host.sfx(rule.sound, x, clampf(host.hit / 40.0, 0.0, 6.0))
		var arm := clampf((u - float(pic.mid)) / float(pic.arm), -1.0, 1.0)
		if on and host.hit > 0.0: v += signf(arm) * host.hit * float(rule.hit) * TAU
		var s := spring(a, v, arm * float(rule.press) if on else 0.0, float(rule.freq), float(rule.damp), dt)
		a = clampf(s.x, -2.0, 2.0)
		v = s.y if a == s.x else 0.0
		s = spring(tail, tv, clampf(-v * 0.12, -1.4, 1.4), 1.9, 0.12, dt)
		tail = s.x
		tv = s.y
		if not on and absf(a) < 0.15 and absf(v) < 1.0 and absf(tail) < 0.2 and absf(tv) < 1.0:
			a = 0.0; v = 0.0; tail = 0.0; tv = 0.0
		var had := lv
		lv = clampi(notch(a, lv), -2, 2)
		tl = clampi(notch(tail, tl), -1, 1)
		quiet += dt
		if had != lv and absi(lv) > absi(had) and absf(v) > 4.0 and quiet > 0.45:      # 歪到头才磕一声，不是每晃一下都响
			quiet = 0.0
			host.sfx(rule.sound, x, -7.0, 0.8)
		now = -1 if lv == 0 and tl == 0 else (lv + 2) * 3 + tl + 1
		show_cell()
		return false
	func dip() -> int: return column(pic.dips[lv + 2])

# ================================================================ 破车架：轮子前后滚半格，板跟着平移，滚两下停住
class Cart extends Wide:
	var a := 0.0
	var v := 0.0
	var lv := 0
	func step(dt: float) -> bool:
		if watch():
			var way := signf(host.me.vx) if absf(host.me.vx) > 20.0 else (1.0 if u < float(pic.mid) else -1.0)
			v += way * (float(rule.push) + host.hit * float(rule.hit))
			host.sfx(rule.sound, x, clampf(host.hit / 40.0, 0.0, 6.0))
		elif on: v += (host.me.vx - float(host._was.vx)) * -float(rule.kick)      # 起步、急停：脚往后蹬
		var s := spring(a, v, 0.0, float(rule.freq), float(rule.damp), dt)
		a = clampf(s.x, -3.0, 3.0)
		v = s.y if a == s.x else -s.y * 0.3        # 顶到石墩，磕回来
		if absf(a) < 0.2 and absf(v) < 1.5:
			a = 0.0; v = 0.0
		lv = clampi(notch(a, lv), -3, 3)
		now = -1 if lv == 0 else lv + 3
		show_cell()
		return false

# ================================================================ 草料包：慢慢压出一个坑，走开很久才回来，扑几根草屑
class Bale extends Wide:
	var a := 0.0
	var which := 0
	var lv := 0
	func step(dt: float) -> bool:
		if watch():
			host.sfx(rule.sound, x, clampf(host.hit / 40.0, 0.0, 7.0))
			a = maxf(a, clampf(host.hit * float(rule.hit), 0.0, 3.0))
			for i in 2 + roundi(host.hit / 45.0):
				var side := 1.0 if i % 2 == 0 else -1.0
				host.grain(host.me.x + side * host.rng.randf_range(4.0, 12.0), y - 1.0, side * host.rng.randf_range(12.0, 48.0), -host.rng.randf_range(18.0, 60.0), host.rng.randf_range(0.6, 1.2), 1.0, Color(rule.straw[i % rule.straw.size()]), 0.3)
		if on: which = near_peak()       # 坑跟着脚走
		a = move_toward(a, float(rule.press) if on else 0.0, dt / float(rule.down if on else rule.back))
		lv = clampi(notch(a, lv), 0, 4)
		now = -1 if lv == 0 else which * 4 + lv - 1
		show_cell()
		return false
	func dip() -> int: return 0 if now < 0 else column(pic.dips[now])

# ================================================================ 瓦檐：脚下那片磕一下，踩这头那头翘。松的那几片头一回踩到会崩一小块掉到街上
class Tile extends T.Thing:
	var up := 0.0                    # 还翘多久
	var head := 0
	var trod := false
	var chipped := false
	var lit := false
	func recall(_m: Array) -> void: chipped = true
	func step(dt: float) -> bool:
		var me: Dictionary = host.me
		var half := float(d.w) / 2.0
		var on: bool = me.here and me.ground and absf(me.x - x) <= half and absf(me.y - float(d.foot)) < 6.0
		var was := lit
		if on and (not trod or host.hit > 0.0) and (absf(me.vx) > 25.0 or host.hit > 0.0):
			head = 1 if me.x < x else 0
			up = float(rule.up) * (1.6 if host.hit > 120.0 else 1.0)
			host.sfx(rule.sound, x, clampf(host.hit / 40.0, 0.0, 6.0), host.rng.randf_range(0.9, 1.2))
			if d.get("loose", false) and not chipped or host.hit > float(rule.crack): _chip()
		elif on and trod and up > 0.0 and (me.x < x) != (head == 1): up = 0.0      # 走到另一头，啪地盖回去
		trod = on
		up = maxf(up - dt, 0.0)
		lit = up > 0.0
		return lit != was
	func _chip() -> void:
		if d.get("loose", false) and not chipped:
			chipped = true
			host.memory()[key] = [1]
		var from := float(d.foot) + 5.0
		var to: float = minf(host.floor_under(x, from + 16.0), from + 260.0)
		var fall := sqrt(2.0 * maxf(to - from, 1.0) / (980.0 * 0.6))
		for i in 3: host.grain(x + host.rng.randf_range(-3.0, 3.0), from, host.rng.randf_range(-9.0, 9.0), host.rng.randf_range(-24.0, 0.0), fall + 0.4, 2.0 if i == 0 else 1.0, Color(rule.chip[i % rule.chip.size()]), 0.6, to)
		host.sfx(rule.land, x, 0.0, 1.0, fall)
	func paint(on: Node2D) -> void:
		if lit: host.blit(on, _r(pic.cells[head]), Vector2(float(d.left), y))
	static func _r(c: Array) -> Rect2: return Rect2(c[0], c[1], c[2], c[3])

# ================================================================ 土屋顶：自己不沉。落得重，檐口掉一溜土，顶上的罐子、烟囱磕一下
class Eave extends T.Thing:
	var t := 9.0                     # 落地过了多久
	var hard := 0.0
	var lv := []
	func setup() -> void: for q in d.hops: lv.append(0)
	func step(dt: float) -> bool:
		var me: Dictionary = host.me
		if me.here and me.ground and host.hit > 0.0 and me.x >= float(d.x0) and me.x <= float(d.x1) and absf(me.y - y) < 6.0:
			hard = clampf(host.hit / 260.0, 0.25, 1.3)
			t = 0.0
			host.sfx(rule.sound, me.x, clampf(host.hit / 50.0, 0.0, 5.0))
			var to: float = minf(host.floor_under(me.x, y + 24.0), y + 260.0)
			for i in roundi(float(rule.crumbs) * hard):
				var at: float = clampf(me.x + host.rng.randf_range(-22.0, 22.0), float(d.x0) + 1.0, float(d.x1) - 1.0)
				host.grain(at, y + 5.0, host.rng.randf_range(-3.0, 3.0), host.rng.randf_range(0.0, 34.0), sqrt(2.0 * maxf(to - y, 1.0) / 500.0) + 0.1, 2.0 if i % 5 == 0 else 1.0, Color(rule.soil[i % rule.soil.size()]), 0.51, to)
			if hard > 0.45 and not d.hops.is_empty(): host.sfx(rule.rattle, float(d.hops[0].at[0]), -2.0, 1.0, 0.09)
		if t > 1.2: return false
		t += dt
		var new := false
		for i: int in d.hops.size():
			var q: Dictionary = d.hops[i]
			var s: float = (t - float(q.hop) * 0.045) / (0.16 + 0.05 * float(q.hop))      # 摞得高的晚一点起、跳得高一点
			var h := roundi(float(q.hop) * hard * maxf(4.0 * s * (1.0 - s), 0.0)) if s > 0.0 and s < 1.0 else 0
			h = mini(h, int(q.hop))
			if h != lv[i]: new = true
			lv[i] = h
		return new
	func span() -> Vector2: return Vector2(float(d.x0), float(d.x1))
	func paint(on: Node2D) -> void:
		for i: int in d.hops.size(): if lv[i] > 0:
			var q: Dictionary = d.hops[i]
			host.blit(on, Rect2(q.cell[0], q.cell[1], q.cell[2], q.cell[3]), Vector2(float(q.at[0]), float(q.at[1]) - float(lv[i])))
