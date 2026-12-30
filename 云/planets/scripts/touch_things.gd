extends RefCounted
## 每一套动法一个类，touch.gd 用。加一套动法：写一个 Thing 的子类，登记到 make()。
## 每件东西：setup() 摆好；step(dt) 走一帧，画出来的样子变了就返回 true；paint(on) 画；span() 占的 x 范围。
##   要记住的写 keep() / recall()；滚、滑的时候放进 host.awake，停稳了拿出来。

static func make(type: String) -> Thing:
	match type:
		"bend": return Bend.new()
		"tilt": return Tilt.new()
		"piece": return Piece.new()
		"jar": return Jar.new()
		"rope": return Rope.new()
		"cloth": return Cloth.new()
		"plank": return Plank.new()
		"bench": return Bench.new()
		"bug": return Bug.new()
		"bird": return Bird.new()
		"water": return Water.new()
		"basket", "axle", "cart", "bale", "tile", "eave": return load("res://planets/scripts/touch_tread.gd").make(type)      # 站得上去、踩了才动的
	push_error("没有这种动法：" + type)
	return Thing.new()

class Thing:
	var host: Node2D
	var rule: Dictionary
	var d: Dictionary
	var pic := {}
	var kind := ""
	var key := ""
	var x := 0.0
	var y := 0.0                     # 脚底（挂着的：线）
	var front := false
	var flip := false
	var gone := false
	var cells: Array[int] = []
	func setup() -> void: pass
	func span() -> Vector2:
		var h := float(d.get("w", pic.cells[0][2] if pic.has("cells") else 8.0)) / 2.0
		return Vector2(x - h, x + h)
	func step(_dt: float) -> bool: return false
	func wake_up() -> void: pass     # 刚回到跟前
	func settle() -> void: pass      # 离得太远：直接算到停
	func recall(_m: Array) -> void: pass
	func paint(_on: Node2D) -> void: pass
	func shade_at() -> Array: return []      # 离开原位的：[x, y, 半宽]，脚下要一小条影子
	var shade_was := []              # 上次算影子时在哪，和算出来的那条
	var shade_strip := []
	## 弹簧：v 是速度，返回新的 [位移, 速度]。freq 每秒来回几下，damp 0～1 停得多快
	static func spring(a: float, v: float, to: float, freq: float, damp: float, dt: float) -> Vector2:
		var w := freq * TAU
		v += (-w * w * (a - to) - 2.0 * damp * w * v) * dt
		return Vector2(a + v * dt, v)

	## 取整，带一点回差：正好在两格中间时不来回跳
	static func notch(a: float, was: int) -> int:
		return was if absf(a - was) < 0.62 else roundi(a)

# ================================================================ 草、枯枝
## 画好的几格从最左排到最右，pic.mid 是不动的那格。a：-1 = 倒到最左，1 = 最右；显示哪格由 a 决定
class Bend extends Thing:
	var a := 0.0
	var v := 0.0
	var lv := 0
	var lo := 0
	var hi := 0
	var tall := 0.0
	var half := 0.0
	var pushed := false
	func setup() -> void:
		lo = -int(pic.mid)
		hi = pic.cells.size() - 1 - int(pic.mid)
		tall = pic.cells[int(pic.mid)][3]
		half = pic.tight / 2.0
		wake_up()
	func _lv(was: int) -> int:
		return clampi(notch(a * maxf(-lo, hi), was), lo, hi)
	func wake_up() -> void:
		a = host.wind(x) * float(rule.wind)
		v = 0.0
		lv = _lv(0)
	func step(dt: float) -> bool:
		var to: float = host.wind(x) * float(rule.wind)
		var freq := float(rule.freq)
		var damp := float(rule.damp)
		var on: bool = host.on_me(x, half, y - tall + 2.0, y + 8.0)
		if on:                       # 往两边倒：离身子越近倒得越多；正踩在中间的顺着走的方向倒
			var dx: float = x - host.me.x
			var side := signf(dx) if absf(dx) > 3.0 or absf(host.me.vx) < 10.0 else signf(host.me.vx)
			if side == 0.0: side = 1.0
			to = side * float(rule.most) * (1.15 - 0.6 * absf(dx) / (half + host.HALF))
			freq *= 3.0              # 被身子顶着，跟得紧
			damp = 0.75
			if not pushed and absf(host.me.vx) > 60.0: host.sfx(rule.sound, x, clampf(absf(host.me.vx) / 40.0 - 4.0, 0.0, 3.0))
		elif pushed: v += host.me.vx * 0.022          # 松开那一下带着她的速度
		pushed = on
		if host.hit > 0.0 and not on:
			var far: float = absf(x - host.me.x)
			var reach := float(rule.land) * clampf(host.hit / 260.0, 0.3, 1.3)
			if far < reach and absf(y - host.me.y) < 40.0: v += signf(x - host.me.x) * (1.0 - far / reach) * host.hit * 0.05
		var s := spring(a, v, to, freq, damp, dt)
		a = clampf(s.x, -1.3, 1.3)
		v = s.y if a == s.x else 0.0
		var was := lv
		lv = _lv(lv)
		return lv != was
	func tap(_x: float, what: String, power: float) -> void:
		if what == "pat": v += signf(x - host.me.x) * (3.0 + 4.0 * power)
	func paint(on: Node2D) -> void:
		host.put(on, pic, int(pic.mid) + lv, x, y, flip)

# ================================================================ 踩得翘的大瓦
## 画好的几格：第 0 格平放，越往后坡上那头翘得越高。a = 翘到第几格
class Tilt extends Thing:
	var a := 0.0
	var v := 0.0
	var down := 0.0                  # 整片沉多少
	var dv := 0.0
	var lv := 0
	var dn := 0
	var half := 0.0
	var foot := 0.0                  # 这片瓦跟前的地面多高
	var pushed := false
	var side := 0
	func setup() -> void:
		half = pic.tight / 2.0
		foot = float(d.get("foot", y))
	func step(dt: float) -> bool:
		var on: bool = host.me.here and host.me.ground and absf(host.me.x - x) < half + 4.0 and absf(host.me.y - foot) < 12.0
		if not on and a == 0.0 and v == 0.0 and down == 0.0 and dv == 0.0:
			pushed = false
			return false
		var to := 0.0
		if on:
			var low := 1 if host.me.x >= x else -1            # 踩在下坡那头，上坡那头翘起来；踩回上坡那头，啪地盖下去
			to = 1.3 + minf(absf(host.me.vx) / 300.0, 0.6) if low > 0 else 0.0
			if not pushed or low != side:
				host.sfx(rule.sound, x, 0.0 if low < 0 else -4.0)
				if absf(host.me.vx) > 170.0 or host.hit > 150.0: host.noise(x, foot, float(rule.far))
			side = low
			dv += host.hit * float(rule.hit)
		elif pushed: v += 14.0       # 脚离开，弹一下再落回去
		pushed = on
		var s := spring(a, v, to, float(rule.freq), float(rule.damp), dt)
		a = s.x
		v = s.y
		if a < 0.0:                  # 底下是坡，翘不到下面去：磕一下，弹回来一小半
			if v < -12.0: host.sfx(rule.sound, x, -8.0, 1.1)
			a = 0.0
			v = -v * 0.35
		s = spring(down, dv, float(rule.sink) if on else 0.0, float(rule.freq), float(rule.damp) * 2.0, dt)
		down = s.x
		dv = s.y
		if not on and a < 0.15 and absf(v) < 2.5 and absf(down) < 0.15 and absf(dv) < 2.5:
			a = 0.0; v = 0.0; down = 0.0; dv = 0.0
		var was := Vector2i(lv, dn)
		lv = clampi(notch(a, lv), 0, pic.cells.size() - 1)
		dn = clampi(notch(down, dn), 0, 2)
		return was != Vector2i(lv, dn)
	func paint(on: Node2D) -> void:
		host.put(on, pic, lv, x, y + dn, flip)

# ================================================================ 会滑会滚的小东西：碎瓦、罐子的碎片
class Piece extends Thing:
	var vx := 0.0
	var vy := 0.0
	var turn := 0                    # 现在是转到第几格
	var spin := 0.0                  # 离上次换格过了多久
	var quiet := 0.0
	var trod := false
	var rub := 0.8
	var dip := 0.0                   # 画出来的地面（台阶、瓦脊）比路低几像素，跟着挪过去
	func setup() -> void:
		turn = int(d.get("turn", 0))
		rub = float(rule.get("rub", 0.5))
	func span() -> Vector2:
		return Vector2(x - 4.0, x + 4.0)
	func keep() -> void:
		host.memory()[key] = [roundi(x), roundi(y), turn]
	func recall(m: Array) -> void:
		x = m[0]
		y = m[1]
		turn = int(m[2])
		dip = host.dip_at(x, y)
		host.file(self)
	func throw(ax: float, ay: float) -> void:
		vx = ax
		vy = ay
		quiet = 0.0
		if host.awake.has(self): return
		if host.awake.size() >= host.MOVING: return
		rub = float(rule.get("rub", 0.5)) * host.rng.randf_range(0.88, 1.15)
		host.awake[self] = true
		keep()                       # 还在滚就换了区域，至少记得滚之前在哪
	func step(dt: float) -> bool:
		if not host.awake.has(self):
			_feel()
			return host.awake.has(self)
		_fly(dt)
		return true
	func _feel() -> void:
		var me: Dictionary = host.me
		var far: float = absf(me.x - x)
		var low: bool = me.here and absf(me.y - y) < 10.0
		if low and host.hit > 0.0 and far < 10.0 + host.hit * 0.13:          # 旁边落地：跳起来，往外、往坡下
			var k: float = clampf(host.hit / 300.0, 0.25, 1.3) * (1.0 - 0.5 * far / (10.0 + host.hit * 0.13))
			_go(signf(x - me.x), k)
			return
		var on: bool = low and me.ground and far < host.HALF
		if on and not trod:
			var fast: float = absf(me.vx)
			if fast >= float(rule.loose):
				if host.rng.randf() < 0.55: _go(signf(me.vx), clampf(fast / 225.0, 0.5, 1.0))
				else: throw(0.0, -30.0)
			elif fast > 40.0 and host.rng.randf() < 0.35: throw(0.0, -24.0)       # 慢走：轻轻一颠，落回原处
		trod = on
	## 被带起来：主要往坡下，平地上往 dir 那边
	func _go(dir: float, k: float) -> void:
		var s: float = host.slope_at(x, y)
		var way := signf(s) if absf(s) > 0.2 else dir
		if way == 0.0: way = 1.0
		throw(way * host.rng.randf_range(rule.kick[0], rule.kick[1]) * k, -host.rng.randf_range(rule.hop[0], rule.hop[1]) * k)
		host.sfx(rule.sound, x)
		host.noise(x, y, float(rule.far))
	## 往下掉、碰地弹、被磨慢。子类改 _bump（碰地）和 _drag（每帧磨掉多少）
	func _fly(dt: float) -> void:
		vy = minf(vy + host.G * dt, 460.0)
		x += vx * dt
		y += vy * dt
		spin += dt
		if y > float(host.spec.rect[1]) + float(host.spec.rect[3]) + 300.0:          # 掉没了
			_lost()
			return
		var g: float = host.floor_under(x, y - vy * dt)
		if g == INF or y < g:
			_turn(dt)
			return
		var s: float = host.slope_at(x, g)
		var n := Vector2(s, -1.0).normalized()
		var t := Vector2(1.0, s).normalized()
		var vel := Vector2(vx, vy)
		var into := -vel.dot(n)
		var along := vel.dot(t)
		y = g
		dip = move_toward(dip, host.dip_at(x, g), 1.0)
		if into > 42.0:
			_bump(into)
			if gone: return
			along -= signf(along) * minf(absf(along), into * rub * 0.35)
			into = -into * float(rule.bounce)
		else: into = 0.0
		along = _drag(along, s, dt)
		vel = t * along - n * into
		vx = vel.x
		vy = vel.y
		if into == 0.0 and absf(along) < 9.0 and _holds(s):
			quiet += dt
			if quiet > 0.06: _rest(g)
		else: quiet = 0.0
		_turn(dt)
	func _drag(along: float, s: float, dt: float) -> float:
		return move_toward(along, 0.0, rub * host.G * dt / sqrt(1.0 + s * s))
	func _holds(s: float) -> bool:
		return absf(s) < rub
	func _bump(_into: float) -> void:
		if _into > 70.0: host.sfx(rule.sound, x, -6.0, 1.15)
	func _turn(_dt: float) -> void:
		if spin >= 0.1 and absf(vx) + absf(vy) > 34.0:
			spin = 0.0
			turn = posmod(turn + (1 if vx >= 0.0 else -1), pic.cells.size())
	func _rest(g: float) -> void:
		vx = 0.0
		vy = 0.0
		quiet = 0.0
		x = roundf(x)
		y = roundf(host.floor_under(x, g) if host.floor_under(x, g) != INF else g)
		dip = host.dip_at(x, y)
		host.awake.erase(self)
		host.file(self)
		keep()
	func _lost() -> void:
		gone = true
		host.awake.erase(self)
		host.memory()[key] = [x, y, turn]
	func settle() -> void:
		for i in 1200:
			if not host.awake.has(self): return
			_fly(1.0 / 60.0)
		if host.awake.has(self): _rest(y)
	func paint(on: Node2D) -> void:
		host.put(on, pic, turn, x, y + dip, flip)
	func shade_at() -> Array:                # 罐子的碎片没有原位，一直有
		if gone or not (kind == "罐片" or host.awake.has(self) or absf(x - float(d.x)) >= 1.0): return []
		return [x, y, float(pic.cells[turn][2]) / 2.0]

# ================================================================ 罐子
## 能变身的罐子是 town 里的小物件（d.prop = 名字），它的节点还归 town 管，这里只换它显示哪一格、放在哪。
class Jar extends Piece:
	enum { STAND, TIP, ROLL, LIE }
	var mode := STAND
	var a := 0.0
	var v := 0.0
	var lv := 0
	const SPIN := 720.0              # 画面上最多一秒转多少度
	var ang := 0.0                   # 转了多少度，0 = 直立
	var w := 0.0
	var pushed := false
	var shade := 1.0                 # 影子还剩多少
	var hot := false                 # 她从上面落下来，正要踩到
	var said := -99.0                # 上次什么时候响的（host.small）
	var _idx := -1
	var _node: Sprite2D              # 上次管的那个节点。块放掉再加载会换一个，要重新摆一遍
	var _home := Vector2.ZERO        # 原图左上角离脚底多远
	var _frames := {}

	func setup() -> void:
		w = pic.tight
		if d.has("prop"):
			if d.has("add"): _add()
			_idx = host.area.town._index.get(str(host.spec.block) + "/" + str(d.prop), -1)
			_home = Vector2(-pic.stand[0], -pic.stand[1])
			if _idx < 0:                     # 那块的单子里已经没有它了（有人拿掉、改了名）
				gone = true
				return
			if d.get("follow", false):       # 街上本来就有的（tools/touch_street.py）：不写坐标，它现在摆在哪就是哪，别人挪了不用重出
				var o: Vector2 = host.area.v(host.area.town.props[_idx].spec.at) - host._at - _home
				x = o.x
				y = o.y
	## walk.json 里没有的罐子：在这里登记成 town 的小物件，照样能变、能偷、走近了才加载
	func _add() -> void:
		var o: Vector2 = Vector2(x, y) - Vector2(pic.stand[0], pic.stand[1]) + host._at
		var k := -1
		for i in host.area.book.blocks.size(): if host.area.book.blocks[i].id == host.spec.block: k = i
		var town: Node2D = host.area.town
		if town._index.has(str(host.spec.block) + "/" + str(d.prop)): return
		var sp := {"id": str(host.spec.block) + "/" + str(d.prop), "file": str(d.prop), "pics": str(host.spec.props), "at": [o.x, o.y], "block": k, "zone": "street", "carry": false}
		if d.has("turns_to"): sp["turns_to"] = str(d.turns_to)      # 她变出来的样子单画了一套
		town._add_prop(sp, "", 0.0)
		var ring: Dictionary = host.area.book.rings[host.area.book.blocks[k].ring]
		if ring.wrap:
			town._add_prop(sp.duplicate(true), "@e", ring.w)
			town._add_prop(sp.duplicate(true), "@w", -ring.w)
	func span() -> Vector2:
		return Vector2(x - w / 2.0, x + w / 2.0)
	func tall() -> float:
		return pic.cells[_cell()][3]
	func _cell() -> int:             # 前面几格是斜着晃的样子，后面是滚的样子
		if mode == STAND: return int(pic.mid) + (-lv if flip else lv)
		return int(pic.roll) + turn
	func keep() -> void:
		host.memory()[key] = [roundi(x), roundi(y), turn, mode]
	func recall(m: Array) -> void:
		if m.size() == 1:
			_break_from(m[0])
			return
		x = m[0]
		y = m[1]
		turn = int(m[2])
		mode = STAND if int(m[3]) == STAND else LIE
		ang = turn * _deg()
		shade = 1.0 if mode == STAND else 0.0
		if mode != STAND: dip = host.dip_at(x, y)
		host.file(self)
		_move_prop()
	func _deg() -> float:
		return 360.0 / int(pic.turns)

	func step(dt: float) -> bool:
		if gone: return false
		if _idx >= 0:
			var p: Dictionary = host.area.town.props[_idx]
			if p.gone:                       # 被别人拿走了（偷、搬）
				gone = true
				return true
			if p.node != _node: _dress()
			if p.node == null: return false
			if not host.area.town.shown(p): return false
		_feel()
		if gone: return true
		match mode:
			STAND:
				if a != 0.0 or v != 0.0:
					var s := spring(a, v, 0.0, float(rule.freq), float(rule.damp), dt)
					a = clampf(s.x, -float(rule.most), float(rule.most))
					v = s.y
					if absf(a) < 0.2 and absf(v) < 2.5:
						a = 0.0
						v = 0.0
					var was := lv
					lv = clampi(notch(a, lv), -int(rule.most), int(rule.most))
					if was != lv: _dress()
			TIP:
				shade = move_toward(shade, 0.0, dt / 0.2)
				var l := maxf(pic.high, 10.0)
				spin_v += host.G / l * 0.9 * sin(deg_to_rad(absf(ang) + 6.0)) * signf(spin_v) * dt
				ang += rad_to_deg(spin_v) * dt
				x += vx * dt * 0.5
				y = host.floor_under(x, y)
				turn = _nearest_turn()
				if absf(ang) >= 80.0:
					mode = ROLL
					vx = signf(ang) * maxf(absf(vx), 50.0)
					vy = -30.0
					host.sfx(rule.sound, x, -2.0, 0.9)
				_dress()
			ROLL:
				_fly(dt)
				if not gone: _dress()
		return false                         # town 的节点自己会画；画布上没有它
	var spin_v := 0.0

	func _nearest_turn() -> int:
		return posmod(roundi(ang / _deg()), int(pic.turns))

	func _feel() -> void:
		var me: Dictionary = host.me
		if not me.here:
			hot = false
			return
		var h := tall()
		# 从上面落下来：脚穿过罐口那一刻看多快
		if not me.ground and me.vy > 0.0 and absf(me.x - x) < w / 2.0 + 5.0 and me.y >= y - h and me.y - me.vy / 60.0 <= y - h + 3.0 and not hot:
			hot = true
			if me.vy >= float(rule.get("crack", INF)):
				_smash(me.vx * 0.3, me.vy)
				return
			_knock((me.x - x) / w * 60.0 + me.vx * 0.2, 1.0)
		if me.vy <= 0.0 or me.ground: hot = false
		var on: bool = host.on_me(x, w / 2.0 - 4.0, y - h, y + 10.0) and (me.ground or me.y > y - h + 4.0)
		if on and not pushed and not me.hidden:
			var fast: float = absf(me.vx)
			if rule.has("tip") and fast >= float(rule.tip) and mode in [STAND, LIE]: _topple(me.vx)
			elif fast > 15.0: _knock(me.vx, clampf(fast / 150.0, 0.2, 1.5))
		elif host.hit > 120.0 and absf(me.x - x) < 40.0 and absf(me.y - y) < 14.0: _knock(signf(x - me.x) * host.hit * 0.3, 0.4)
		pushed = on
	func tap(_x: float, what: String, _power: float) -> void:
		if what == "pat" and mode == STAND and not pushed: _knock(signf(x - host.me.x) * 40.0, 0.3)

	func _knock(push: float, k: float) -> void:
		if mode == STAND: v += clampf(push / 150.0, -1.5, 1.5) * float(rule.push)
		elif mode == LIE and absf(push) > 60.0:
			mode = ROLL
			throw(push * 0.4, -20.0)
			_hold(true)
		if rule.has("again"): host.small(self, lerpf(-8.0, 0.0, clampf(k, 0.0, 1.0)))
		else: host.sfx(rule.sound, x, lerpf(-8.0, 0.0, clampf(k, 0.0, 1.0)))
		if k > 0.6 and float(rule.far) > 0.0: host.noise(x, y, float(rule.far) * 0.55)      # far 0 = 街上的小物件：出声，谁都不惊动
	func _topple(push: float) -> void:
		if host.awake.size() >= host.MOVING: return
		host.awake[self] = true
		vx = push * 0.85
		vy = 0.0
		_hold(true)
		if mode == LIE:
			mode = ROLL
			vy = -50.0
		else:
			mode = TIP
			ang = signf(push) * 12.0
			spin_v = signf(push) * 2.6
			a = 0.0
			v = 0.0
			lv = 0
		host.memory()[key] = [roundi(x), roundi(y), turn, mode if mode == STAND else LIE]
		host.sfx(rule.sound, x)
		host.noise(x, y, float(rule.far))
	## 滚：磨得慢，不圆所以每转半圈颠一下
	func _drag(along: float, s: float, dt: float) -> float:
		along = move_toward(along, 0.0, float(rule.get("roll", 0.3)) * host.G * dt / sqrt(1.0 + s * s))
		return clampf(along, -float(rule.get("fastest", 250)), float(rule.get("fastest", 250)))
	func _holds(s: float) -> bool:
		return absf(s) < float(rule.get("roll", 0.3)) * 0.8
	func _bump(into: float) -> void:
		if into >= float(rule.get("smash", 999.0)):
			_smash(vx, into)
			return
		host.sfx(rule.sound, x, clampf(into / 20.0 - 8.0, -8.0, 0.0))
		if into > 60.0: host.noise(x, y, float(rule.far))
	func _turn(dt: float) -> void:
		var was := floorf(ang / 180.0)
		# 图 100 毫秒换一格，罐子小、滚得快时一格能转过半圈，看着像乱翻。所以画面上每格最多转 90 度，宁可打点滑
		ang += clampf(rad_to_deg(vx / maxf(pic.high * 0.45, 4.0)), -SPIN, SPIN) * dt
		if floorf(ang / 180.0) != was and vy >= 0.0 and absf(vx) > 90.0 and y >= host.floor_under(x, y) - 1.0: vy -= absf(vx) * 0.34
		if spin < 0.1: return                # 100 毫秒一格，滚得快也不加快换格
		var to := _nearest_turn()
		if to == turn: return
		spin = 0.0
		turn = to
	func _rest(g: float) -> void:
		var q := 90.0 * roundf(ang / 90.0)   # 停下来总是正着或者躺着，不会斜着立住
		if posmod(roundi(q), 180) == 0 and int(pic.turns) >= 4: q += 90.0
		if absf(ang - q) > _deg() * 0.6 and quiet < 0.2:
			ang = move_toward(ang, q, _deg())
			turn = _nearest_turn()
			quiet = -0.04
			return
		ang = q
		turn = _nearest_turn()
		mode = LIE
		super(g)
		_hold(false)
		_move_prop()
		_dress()

	# ---------------- 碎
	func _smash(push: float, hard: float) -> void:
		host.sfx(rule.crash, x)
		host.noise(x, y, float(rule.crash_far))
		var i := 0
		var all := []
		for s in pic.shards:                  # 每一片从罐子身上原来的位置飞出去，所以碎的那一刻画面不跳
			var t: Thing = host.add({"kind": "罐片", "pic": s.pic, "x": x + (float(s.x) * (-1.0 if flip else 1.0)), "y": y + float(s.y), "key": "%s#%d" % [key, i], "front": i % 3 == 0})
			all.append(t)
			i += 1
			if s.has("base"):                 # 罐底还坐在原地，只被震一下
				t.throw(push * 0.12, -30.0)
				continue
			var out := float(s.x) / maxf(w / 2.0, 1.0)
			t.throw(push * 0.5 + out * hard * 0.30 + host.rng.randf_range(-20, 20), -host.rng.randf_range(0.10, 0.45) * hard * (0.4 + absf(float(s.y)) / maxf(pic.high, 1.0)))
		host.puff(x, y, 7, 0.0, 34.0, 18.0, 2.0)
		_vanish()
		host.memory()[key] = [all.size()]
	func _break_from(n: float) -> void:       # 读回来：碎片各自记着自己在哪
		for i in int(n):
			var s: Dictionary = pic.shards[i]
			var k := "%s#%d" % [key, i]
			if host.by_key.has(k): continue
			host.add({"kind": "罐片", "pic": s.pic, "x": x + float(s.x), "y": y, "key": k, "front": i % 3 == 0})
		_vanish()
	func _vanish() -> void:
		gone = true
		host.awake.erase(self)
		if _idx < 0: return
		var town: Node2D = host.area.town
		var id: String = town.props[_idx].spec.id
		if town.has_prop(id): town.take(id)
		elif not town.props[_idx].gone: town.props[_idx].gone = true
		_node = null

	# ---------------- 和 town 对上
	func _town_ids() -> Array:
		if _idx < 0: return []
		var town: Node2D = host.area.town
		return town._same[town.real(str(town.props[_idx].spec.id))]
	func _hold(on: bool) -> void:             # 滚着的时候不能变成它
		for c in _town_ids():
			var sp: Dictionary = host.area.town.props[host.area.town._index[c]].spec
			if on: sp["mimic"] = false
			else: sp.erase("mimic")
	func _corner() -> Vector2:                # 现在这一格的左上角离脚底多远
		if mode == STAND and lv == 0: return _home
		var c: Array = pic.cells[_cell()]
		return Vector2(-(float(c[2]) - float(c[4])) if flip else -float(c[4]), -float(c[5]))
	func _move_prop() -> void:
		if _idx < 0: return
		var town: Node2D = host.area.town
		town.shove(str(town.props[_idx].spec.id), Vector2(roundf(x), roundf(y + dip)) + _corner() + host._at)
	## 让 town 的节点显示现在这一格
	func _dress() -> void:
		if _idx < 0: return
		var town: Node2D = host.area.town
		for c in _town_ids():
			var p: Dictionary = town.props[town._index[c]]
			if p.node == null: continue
			var dx: float = town.props[town._index[c]].spec.at[0] - town.props[_idx].spec.at[0]
			if not p.node.has_meta("stand"): p.node.set_meta("stand", p.node.texture)
			p.node.texture = p.node.get_meta("stand") if mode == STAND and lv == 0 else _frame(_cell())
			p.node.position = Vector2(roundf(x), roundf(y + dip)) + _corner() + host._at + Vector2(dx, 0)
			if p.shadow:
				p.shadow.modulate.a = shade
				p.shadow.visible = shade > 0.0
			p.img = null if mode == STAND else host.sheet.get_region(_cut(_cell()))
		_node = town.props[_idx].node
	func _cut(i: int) -> Rect2i:
		var c: Array = pic.cells[i]
		return Rect2i(int(c[0]), int(c[1]), int(c[2]), int(c[3]))
	func _frame(i: int) -> AtlasTexture:
		if not _frames.has(i):
			var t := AtlasTexture.new()
			t.atlas = host.tex
			t.region = _cut(i)
			_frames[i] = t
		return _frames[i]
	func paint(on: Node2D) -> void:           # 不归 town 管的罐子（没有 prop）才在这里画
		if _idx < 0: host.put(on, pic, _cell(), x, y + dip, flip)
	func shade_at() -> Array:
		return [] if gone or mode == STAND else [x, y, float(pic.cells[_cell()][2]) / 2.0]

# ================================================================ 绳子，和挂在上面的布
class Rope extends Thing:
	var x1 := 0.0
	var y1 := 0.0
	var n := 0
	var p := PackedFloat32Array()             # 每一节往下多少（离静止时）
	var q := PackedFloat32Array()
	var held := -1                            # 她扒着第几节
	var drawn := PackedInt32Array()
	var gap := 6.0
	var ink: Color
	func setup() -> void:
		x1 = float(d.x1)
		y1 = float(d.get("y1", y))
		n = maxi(4, roundi((x1 - x) / gap))
		gap = (x1 - x) / n
		p.resize(n + 1)
		q.resize(n + 1)
		drawn.resize(n + 1)
		ink = Color(str(d.ink))
	func span() -> Vector2: return Vector2(x, x1)
	## 静止时绳子在 at 处多高：写了 line 就照画的那条弯，没写就两头一拉、中间垂 sag
	func rest_y(at: float) -> float:
		if d.has("line"): return y + float(d.line[clampi(roundi(at - x), 0, d.line.size() - 1)])
		var u := clampf((at - x) / (x1 - x), 0.0, 1.0)
		return lerpf(y, y1, u) + float(d.get("sag", 3.0)) * 4.0 * u * (1.0 - u)
	func off(at: float) -> float:
		var u := clampf((at - x) / gap, 0.0, n - 0.001)
		return lerpf(p[int(u)], p[int(u) + 1], u - int(u))
	## 画出来的绳子在 at 处哪一行。挂在绳上的布也按这个往下挪，不另算
	func row(at: float) -> float:
		var u := clampf((at - x) / gap, 0.0, n - 0.001)
		return roundf(rest_y(at) + lerpf(drawn[int(u)], drawn[int(u) + 1], u - int(u)))
	func step(dt: float) -> bool:
		var me: Dictionary = host.me
		var top: float = me.y - 30.0          # 触手够得到的高度
		if held < 0 and me.here and not me.ground and me.vy > 0.0 and me.x > x + 8.0 and me.x < x1 - 8.0 and absf(top - rest_y(me.x)) < 8.0:
			held = clampi(roundi((me.x - x) / gap), 1, n - 1)
			host.sfx(rule.sound, me.x)
		if held >= 0 and (not me.here or me.ground or absf(x + held * gap - me.x) > 14.0 or top - rest_y(x + held * gap) > float(rule.pull)): held = -1
		var c := float(rule.wave) / gap
		for half in 2:                        # 分两小步，节数多也不发散
			var h := dt / 2.0
			for i in range(1, n):
				if i == held:
					var to: float = clampf(top - rest_y(x + i * gap), 0.0, float(rule.pull))
					q[i] = (to - p[i]) / h * 0.25
					continue
				q[i] += (c * c * (p[i - 1] - 2.0 * p[i] + p[i + 1]) * 0.25 - float(rule.stiff) * p[i] - float(rule.damp) * q[i] + host.wind(x + i * gap) * float(rule.wind) * 40.0) * h
			for i in range(1, n): p[i] += q[i] * h
		var moved := false
		for i in n + 1:
			var k := notch(p[i], drawn[i])
			if k != drawn[i]:
				drawn[i] = k
				moved = true
		return moved
	func paint(on: Node2D) -> void:
		var from := x
		var was := roundf(rest_y(x))
		var at := x + 1.0
		while at <= x1 + 1.0:                 # 一段一段同一高度的横线
			var yy := row(at)
			if yy != was or at > x1:
				host.dot(on, Rect2(from, was, at - from, 1), ink)
				if absf(yy - was) > 1.0 and at <= x1: host.dot(on, Rect2(at - 1.0, minf(was, yy) + 1.0, 1, absf(yy - was) - 1.0), ink)      # 扒得很陡的时候一列落两格以上，补上不断
				from = at
				was = yy
			at += 1.0

class Cloth extends Thing:
	var ROW := 3                              # 几行一条
	var stiff := false                        # 一根绳子吊着的重东西：整根一起摆，不是一节节软下去
	var pushed := false
	var a := PackedFloat32Array()
	var v := PackedFloat32Array()
	var lv := PackedInt32Array()
	var rope: Rope
	var drop := 0
	func setup() -> void:
		ROW = int(rule.get("row", 3))
		stiff = rule.has("stiff")
		var rows := ceili(float(pic.cells[0][3]) / ROW)
		a.resize(rows)
		v.resize(rows)
		lv.resize(rows)
		if d.has("on"): rope = host.by_key.get(str(d.on))
		wake_up()
	func span() -> Vector2:
		var h := float(pic.cells[0][2]) / 2.0 + (130.0 if d.has("deep") else 0.0)       # 挂在远一点那层的，在屏幕上会偏出去
		return Vector2(x - h, x + h)
	func wake_up() -> void:
		for i in a.size():
			a[i] = _want(i)
			v[i] = 0.0
			lv[i] = roundi(a[i])
	func _want(i: int) -> float:
		var u := float(i) / maxf(a.size() - 1.0, 1.0)
		return host.wind(x + i * 2.0) * float(rule.wind) * (u if stiff else pow(u, 1.4))
	func step(dt: float) -> bool:
		var c: Array = pic.cells[0]
		var on: bool = host.on_me(x, float(c[2]) / 2.0 - 3.0, y, y + float(c[3]))
		var moved := false
		if stiff: return _swing(dt)
		if on and not pushed and rule.has("sound") and absf(host.me.vx) > 30.0:
			host.sfx(rule.sound, x)
		pushed = on
		for i in range(1, a.size()):
			var u := float(i) / (a.size() - 1.0)
			var to := _want(i)
			# 每一条跟着上面那条，慢一点：下摆晚到、甩得远
			to = lerpf(to, a[i - 1] * (1.0 + 1.0 / i), 0.45)
			if on and host.me.y - 40.0 < y + (i + 1) * ROW: v[i] += host.me.vx * float(rule.drag) * u * 60.0 * dt
			if rope and rope.held >= 0: v[i] += host.me.vx * 0.01 * u
			var s := spring(a[i], v[i], to, float(rule.freq) * (1.6 - 0.6 * u), float(rule.damp), dt)
			a[i] = clampf(s.x, -float(rule.most) * u - 0.4, float(rule.most) * u + 0.4)
			v[i] = s.y if a[i] == s.x else 0.0
			var k := notch(a[i], lv[i])
			k = clampi(k, lv[i - 1] - 2, lv[i - 1] + 2)          # 上下两条最多错开 2 像素，不然会断
			if k != lv[i]:
				lv[i] = k
				moved = true
		var down := int(rope.row(x) - roundf(rope.rest_y(x))) if rope else 0
		if down != drop:
			drop = down
			moved = true
		return moved
	func _swing(dt: float) -> bool:
		var n := a.size() - 1
		var s := spring(a[n], v[n], _want(n), float(rule.freq), float(rule.damp), dt)
		a[n] = clampf(s.x, -float(rule.most), float(rule.most))
		v[n] = s.y
		var moved := false
		for i in range(1, n + 1):
			var k := notch(a[n] * i / n, lv[i])
			if k != lv[i]:
				lv[i] = k
				moved = true
		return moved
	func paint(on: Node2D) -> void:
		var c: Array = pic.cells[0]
		var at := Vector2(roundf(x) - c[4], roundf(y) - c[5] + drop)
		var i0 := 0
		for i in range(1, a.size() + 1):                    # 错得一样多的几条并成一条画
			if i < a.size() and lv[i] == lv[i0]: continue
			host.blit(on, Rect2(c[0], c[1] + i0 * ROW, c[2], minf(i * ROW, c[3]) - i0 * ROW), at + Vector2(lv[i0], i0 * ROW), flip)
			if ROW == 1 and i < a.size():                   # 细绳串着的：上下两行错开就断，下一行在这一行的位置上多画一道，接住
				for k in range(lv[i0], lv[i], signi(lv[i] - lv[i0])): host.blit(on, Rect2(c[0], c[1] + i, c[2], 1), at + Vector2(k, i), flip)
			i0 = i

# ================================================================ 会沉的木板、棚顶
class Plank extends Thing:
	var a := 0.0
	var v := 0.0
	var lv := 0
	var pushed := false
	var half := 0.0
	func setup() -> void:
		half = float(d.get("w", pic.tight if pic.has("tight") else 20.0)) / 2.0
	func step(dt: float) -> bool:
		var me: Dictionary = host.me
		var on: bool = me.here and me.ground and absf(me.x - x) <= half + 0.5 and absf(me.y - y) < 5.0
		if not on and a == 0.0 and v == 0.0:
			pushed = false
			return false
		if on and host.hit > 0.0: v += host.hit * float(rule.hit) * TAU
		if on and not pushed:
			host.sfx(rule.sound, x, clampf(host.hit / 30.0, 0.0, 8.0))
			_crumbs(1 + roundi(host.hit / 300.0 * float(rule.crumbs) * 2.0))
		pushed = on
		var s := spring(a, v, float(rule.press) if on else 0.0, float(rule.freq), float(rule.damp), dt)
		a = clampf(s.x, -1.0, float(rule.most))
		v = s.y if a == s.x else 0.0
		if not on and absf(a) < 0.2 and absf(v) < 3.0:
			a = 0.0
			v = 0.0
		var was := lv
		lv = clampi(notch(a, lv), -1, int(rule.most))
		return lv != was
	func _crumbs(k: int) -> void:
		var cs: Array = host.soil(x)
		var under: float = y + float(d.get("thick", 4.0))
		for i in mini(k, 10):
			var at: float = x + host.rng.randf_range(-half, half)
			var fall: float = minf(host.floor_under(at, y + 14.0), y + 260.0)
			host.grain(at, under, host.rng.randf_range(-6, 6), host.rng.randf_range(0, 20), sqrt(2.0 * maxf(fall - under, 1.0) / 500.0) + 0.1, 1.0, Color(cs[1 + i % 2]), 0.51, fall)
	func sag(f: Vector2) -> int:
		return lv if absf(f.x - x) <= half + 0.5 and absf(f.y - y) < 5.0 else 0
	func paint(on: Node2D) -> void:
		if pic.has("cells"): host.put(on, pic, 0, x, y + lv, flip)

# ================================================================ 长凳：站上去凳面往下弯，腿不动；她站在哪儿哪儿最深，松开往上弹过头一格
## 凳子还是 town 里那件小物件（d.prop），这里只换它显示哪一格。格子和每一列沉几像素是 tools/touch_bench.py 出的：
## 最深的地方五处，一处四格（沉 1、2、3、弹上去 1）。站的那条平台在 sand_new.json 里
class Bench extends Plank:
	var _idx := -1
	var _node: Sprite2D
	var _shown := -1                          # 现在是第几格，-1 = 原图
	var _peak := 2
	func setup() -> void:
		super.setup()
		_idx = host.area.town._index.get(str(host.spec.block) + "/" + str(d.prop), -1)
		gone = _idx < 0
	func step(dt: float) -> bool:
		if gone: return false
		super.step(dt)
		if pushed:
			var u: float = (float(host.me.x) - x + half - float(pic.legs[0])) / float(pic.legs[1] - pic.legs[0])
			for i: int in pic.peak.size(): if absf(u - float(pic.peak[i])) + 0.02 < absf(u - float(pic.peak[_peak])): _peak = i
		var node: Sprite2D = host.area.town.props[_idx].node      # 走远了 town 会放掉，再来是新的一个
		var now := _cell()
		if node == null or node == _node and _shown == now: return false
		if not node.has_meta("stand"): node.set_meta("stand", node.texture)
		if node != _node and is_instance_valid(_node) and _shown >= 0: _node.offset.y += 1.0
		if (_shown < 0 or node != _node) and now >= 0: node.offset.y -= 1.0      # 弯的格子上头多一行
		elif node == _node and _shown >= 0 and now < 0: node.offset.y += 1.0
		_node = node
		_shown = now
		if now < 0:
			node.texture = node.get_meta("stand")
			return false
		var one := AtlasTexture.new()
		var c: Array = pic.cells[now]
		one.atlas = host.tex
		one.region = Rect2(c[0], c[1], c[2], c[3])
		node.texture = one
		return false                              # 画的是 town，不用重画这边的画布
	func _cell() -> int: return -1 if lv == 0 else _peak * 4 + (lv - 1 if lv > 0 else 3)
	func sag(f: Vector2) -> int:              # 她脚下那一列沉了几格
		if super.sag(f) <= 0: return 0
		var dips: Array = pic.dips[_cell()]
		return int(dips[clampi(int(f.x - x + half), 0, dips.size() - 1)])
	func _crumbs(_k: int) -> void: pass
	func paint(_on: Node2D) -> void: pass

# ================================================================ 小虫、鸟
class Bug extends Thing:
	enum { OUT, RUN, IN, BACK }
	var mode := OUT
	var at := 0.0                             # 现在在哪
	var hole := 0.0
	var t := 0.0
	var wait := 0.0
	var i := 0
	var face := 1
	func setup() -> void:
		at = x
		hole = float(d.hole)
	func span() -> Vector2: return Vector2(minf(x, hole) - 4.0, maxf(x, hole) + 4.0)
	func wake_up() -> void:
		if mode != OUT and not _scary(): 
			mode = OUT
			at = x
	func _scary() -> bool:                    # 站着不动够久、变成东西了，就不怕
		var me: Dictionary = host.me
		return me.here and absf(me.x - at) < float(rule.near) and absf(me.y - y) < 40.0 and me.still < 5.0
	func hear(hx: float, _y: float, loud: float) -> void:
		if mode == OUT and absf(hx - at) < minf(loud, float(rule.startle)): _run()
	func _run() -> void:
		mode = RUN
		t = 0.0
	func step(dt: float) -> bool:
		t += dt
		var was := i
		var ax := roundi(at)
		match mode:
			OUT:
				i = int(t / 0.6) % int(pic.idle)
				if _scary() and (absf(host.me.vx) > 20.0 or host.hit > 0.0 or absf(host.me.x - at) < 12.0): _run()
			RUN, BACK:
				var to := hole if mode == RUN else x
				face = 1 if to > at else -1
				at = move_toward(at, to, float(rule.speed) * (1.0 if mode == RUN else 0.5) * dt)
				i = int(pic.idle) + int(t / 0.1) % int(pic.run)
				if mode == BACK and _scary() and host.me.still < 1.0: _run()
				if at == to:
					mode = IN if mode == RUN else OUT
					t = 0.0
					wait = host.rng.randf_range(rule.back[0], rule.back[1])
			IN:
				if t > wait and not (host.me.here and absf(host.me.x - x) < float(rule.near) * 1.6 and host.me.still < 5.0):
					mode = BACK
					t = 0.0
				return false
		return was != i or roundi(at) != ax or mode == IN
	func paint(on: Node2D) -> void:
		if mode == IN: return
		var g: float = host.floor_under(at, y)
		host.put(on, pic, i, at, g if g != INF and absf(g - y) < 30.0 else y, face < 0)

## 图里写了 out {to [x, y, w, h] 洞口, lift 先抬多高, secs 飞几秒, at [[飞了几成, 从哪格起, 几格], …]} 的（凉沟的鸽子）：不往画面外横着飞，
## 往洞口亮的那头去，越远越小越淡；回来走原路，由小变大
class Bird extends Thing:
	enum { SIT, UP, AWAY, HOME, OUT, BACK }
	var mode := SIT
	var p := Vector2.ZERO
	var vel := Vector2.ZERO
	var t := 0.0
	var wait := 0.0
	var i := 0
	var face := 1
	var peck := 3.0
	var hole := Vector2.ZERO
	var secs := 1.0
	var beat := 0.0                           # 一群一起飞的，翅膀别扇得一样齐
	func setup() -> void:
		p = Vector2(x, y)
		face = -1 if flip else 1
		peck = host.rng.randf_range(2.0, 5.0)
	func span() -> Vector2: return Vector2(x - 6.0, x + 6.0)
	func wake_up() -> void:
		if mode in [SIT, OUT, BACK]: return       # 往洞口去的不出画面，窝那头进出镜头不管它
		if not _scary(): _sit()
	func _sit() -> void:
		mode = SIT
		p = Vector2(x, y)
		t = 0.0
		host.awake.erase(self)
	func _scary() -> bool:
		var me: Dictionary = host.me
		if not me.here or me.still > 4.0: return false
		return absf(me.x - x) < (float(rule.fast) if absf(me.vx) > 170.0 else float(rule.near)) and absf(me.y - y) < 80.0
	func hear(hx: float, _y: float, loud: float) -> void:
		if mode == SIT and absf(hx - x) < minf(loud * 1.2, float(rule.startle)): _off(signf(x - hx))
	func _off(dir: float) -> void:
		if dir == 0.0: dir = 1.0
		if pic.has("out"):
			var o: Array = pic.out.to
			hole = Vector2(o[0] + host.rng.randf() * o[2], o[1] + host.rng.randf() * o[3])
			secs = float(pic.out.secs) * host.rng.randf_range(0.9, 1.15)
			beat = host.rng.randf() * 0.4
			mode = OUT
			t = 0.0
			face = 1
			_along(0.0)
			host.awake[self] = true
			host.sfx(rule.sound, x)
			return
		mode = UP
		t = 0.0
		vel = Vector2(dir * 40.0, -70.0)
		face = int(dir)
		host.awake[self] = true
		host.sfx(rule.sound, x)
	func step(dt: float) -> bool:
		t += dt
		var was := Vector3i(i, roundi(p.x), roundi(p.y))
		match mode:
			SIT:
				if t > peck:
					i = int(pic.idle) + int((t - peck) / 0.1) % int(pic.peck)
					if t > peck + 0.6:
						t = 0.0
						peck = host.rng.randf_range(1.5, 6.0)
						if host.rng.randf() < 0.3: face = -face
				else: i = int(t / 0.8) % int(pic.idle)
				if _scary() and (absf(host.me.vx) > 20.0 or not host.me.ground): _off(signf(x - host.me.x))
			UP:
				vel = vel.move_toward(Vector2(face * 120.0, -62.0 - 14.0 * sin(t * 9.0)), 260.0 * dt)
				p += vel * dt
				_flap()
				if not host.view.grow(14.0).has_point(p): _gone()
			OUT:
				_along(minf(t / secs, 1.0))
				if t >= secs: _gone()
			BACK:
				_along(maxf(1.0 - t / secs, 0.0))
				if t >= secs: _sit()
				elif _scary():                    # 快到窝了又被吓着：掉头从这儿飞回去
					mode = OUT
					t = secs - t
					face = 1
			AWAY:
				if t > wait and not _scary():
					if pic.has("out") and host.view.grow(20.0).has_point(Vector2(x, y)):
						mode = BACK
						t = 0.0
						face = -1
						_along(1.0)
						host.awake[self] = true
						return true
					if host.view.grow(20.0).has_point(Vector2(x, y)):       # 从画面外飞回来
						mode = HOME
						var side := 1.0 if x > host.me.x else -1.0
						p = Vector2(host.view.end.x + 10.0 if side > 0.0 else host.view.position.x - 10.0, minf(y - 60.0, host.view.position.y + 60.0))
						vel = Vector2(-side * 90.0, 10.0)
						host.awake[self] = true
					else: _sit()
			HOME:
				var to := Vector2(x, y) - p
				var far := to.length()
				var want := to.normalized() * clampf(far * 1.9, 14.0, 120.0)
				if far > 40.0: want.y += 10.0 * sin(t * 9.0)
				vel = vel.lerp(want, 1.0 - exp(-dt * 4.0))
				p += vel * dt
				if absf(vel.x) > 6.0: face = 1 if vel.x > 0.0 else -1
				_flap()
				if _scary(): _off(signf(x - host.me.x))
				elif far < 1.5: _sit()
		return mode != AWAY and was != Vector3i(i, roundi(p.x), roundi(p.y))
	## w：0 在窝里，1 在洞口外头。先往上抬，再拐向洞口
	func _along(w: float) -> void:
		var a := Vector2(x, y - 8.0)
		var c := Vector2(lerpf(a.x, hole.x, 0.22), minf(a.y, hole.y) - float(pic.out.lift))
		var k := 1.0 - pow(1.0 - w, 1.7)
		p = a.lerp(c, k).lerp(c.lerp(hole, k), k)
		var row: Array = pic.out.at[0]
		for q in pic.out.at: if w >= float(q[0]): row = q
		i = int(row[1]) + int((t + beat) / 0.1) % int(row[2])
	func _flap() -> void:
		i = int(pic.idle) + int(pic.peck) + int(t / 0.1) % int(pic.fly)
	func _gone() -> void:
		mode = AWAY
		t = 0.0
		wait = host.rng.randf_range(rule.back[0], rule.back[1])
		host.awake.erase(self)
	func settle() -> void: _gone()
	func paint(on: Node2D) -> void:
		if mode != AWAY: host.put(on, pic, i, p.x, p.y, face < 0)
	func shade_at() -> Array:                # 站着的影子画在地上了
		return [p.x, p.y, 4.0] if mode in [UP, HOME] else []

# ================================================================ 水
## {kind 水, x, x1, y 水面, ink [亮, 暗], drips: [{x, top 从哪滴, every 几秒一滴}]}。踩、落、滴都出圈：横着看就是水面上两段往外走的亮线
class Water extends Thing:
	var x1 := 0.0
	var rings: Array = []                     # [中心, 多大了(秒), 多重]
	var drops: Array = []                     # 正在往下掉的 [x, y, 速度]
	var gone_by := 0.0
	var t := 0.0
	func setup() -> void: x1 = float(d.x1)
	func span() -> Vector2: return Vector2(x, x1)
	func ripple(at: float, power: float) -> void:
		if rings.size() < 16: rings.append([at, 0.0, power])
	func _splash(at: float, v: float) -> void:
		ripple(at, clampf(v / 200.0, 0.5, 2.0))
		for k in clampi(int(v / 28.0), 2, 12):
			host.grain(at, y - 1.0, host.rng.randf_range(-1, 1) * (18.0 + v * 0.18), -host.rng.randf_range(0.25, 0.6) * v, 1.2, 1.0 + k % 2, Color(d.ink[k % 2]), 0.9, y)
	func step(dt: float) -> bool:
		var me: Dictionary = host.me
		var was := t
		t += dt
		var busy := not rings.is_empty() or not drops.is_empty()
		if me.here and me.x > x and me.x < x1 and me.y > y - 1.0 and me.y < y + 24.0:
			if host._was.y <= y and me.vy > 60.0:
				_splash(me.x, me.vy)
				host.sfx(rule.splash, me.x)
			elif absf(me.vx) > 10.0:
				gone_by += dt
				if gone_by > float(rule.step):
					gone_by = 0.0
					ripple(me.x, absf(me.vx) / 200.0)
					host.sfx(rule.sound, me.x, -6.0)
		for q in d.get("drips", []):
			if floorf((t + q.x) / q.every) != floorf((was + q.x) / q.every): drops.append([float(q.x), float(q.top), 0.0])
		for q in drops:
			q[2] += host.G * dt
			q[1] += q[2] * dt
			if q[1] >= y:
				ripple(q[0], 0.6)
				host.sfx(rule.sound, q[0])
				host.sfx([rule.sound[0], float(rule.sound[1]) - 9.0], q[0], 0.0, 0.96, 0.28)      # 回音
				host.sfx([rule.sound[0], float(rule.sound[1]) - 16.0], q[0], 0.0, 0.93, 0.55)
		drops = drops.filter(func(q): return q[1] < y)
		for r in rings: r[1] += dt
		rings = rings.filter(func(r): return r[1] < float(rule.life))
		return busy or not rings.is_empty()
	func paint(on: Node2D) -> void:
		for q in drops: host.dot(on, Rect2(roundf(q[0]), roundf(q[1]) - 2, 1, 2), Color(d.ink[0]))
		for r in rings:
			var k: float = r[1] / float(rule.life)
			var far := roundf(r[1] * float(rule.speed) * (1.0 - 0.35 * k) * (0.7 + 0.3 * r[2]))
			var l := maxf(1.0, roundf((1.0 - k) * (2.0 + 2.0 * r[2])))
			for s in [-1.0, 1.0]:
				var a := clampf(r[0] + s * far - (l if s < 0.0 else 0.0), x, x1 - l)
				host.dot(on, Rect2(roundf(a), y, l, 1), Color(d.ink[0 if k < 0.6 else 1]))
