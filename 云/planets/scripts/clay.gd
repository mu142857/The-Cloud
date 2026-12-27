extends RefCounted
## 转盘上那坨泥怎么动。只有数，不画。手感是在 ../云/tools/sand_town/小游戏/拉坯_泥.py 里调的，改数两边一起改。
## a = 上头歪出去几成（-1～1，右为正），v = 歪得多快。泥越歪越快，往另一边推才回来，推过了头要再扶回来。
## 三截：一截慢慢倒，一截两下一停，最后一截又快又没准。转盘自己慢下来就算做完，歪的也收。
## 头一回按错会塌，满姨托一下（HELP）；以后每塌一回泥就乖一点（ease），手慢的也拉得成，只是歪。

enum {PULL, FALL, HELP, DONE}
const PARTS := [{"g": 1.3, "p": 3.6, "c": 2.2, "sec": 6.5, "tall": 20.0}, {"g": 2.3, "p": 5.4, "c": 2.5, "sec": 7.5, "tall": 30.0}, {"g": 3.7, "p": 8.6, "c": 2.4, "sec": 8.5, "tall": 41.0}]
const ROWS := 44                     # 最多多高
const SOFT := 17.0                   # 最上头这么多格是软的
const EASE := 0.6
const BACK := 4.8                    # 塌一回多给几秒
const MARK := 4.0                    # 塌过的那下在身上留多歪
const SHAPES := [[[0, 12.5], [0.3, 13.5], [0.6, 12], [0.85, 8], [1, 3]], [[0, 10], [0.3, 11.5], [0.6, 11.5], [0.85, 11], [1, 11.5]],
	[[0, 7.5], [0.25, 10.5], [0.55, 12.5], [0.85, 12.5], [1, 13.2]], [[0, 7.4], [0.18, 10.8], [0.4, 13.8], [0.56, 13.4], [0.7, 10], [0.82, 6.3], [0.91, 5.9], [1, 8.4]]]
const SMOOTH := [1, 2, 3, 4, 3, 2, 1]

var a := 0.0
var v := 0.0
var part := 0                        # 第几截
var t := 0.0                         # 这一截几秒了
var all := 0.0
var tall := 11.0
var turn := 0.0                      # 转了几圈
var spin := 0.0                      # 一秒几圈
var hand := 0.4                      # 手扶在多高的地方（几成）
var push := 0
var state := PULL
var st := 0.0
var taught := false
var falls := 0
var fat := 0.0                       # 塌下来胖出一圈
var ease := 1.0
var _fat_v := 0.0
var _kicks := []                     # [第几秒, 往哪边, 多大劲, 推多久]
var _set := PackedFloat32Array()     # 每一层：已经硬成多歪、这会儿甩出去多少、甩得多快、手按下去的坑
var _off := PackedFloat32Array()
var _off_v := PackedFloat32Array()
var _dent := PackedFloat32Array()
var _rng := RandomNumberGenerator.new()

func start(knows: bool) -> void:
	taught = knows
	for q: PackedFloat32Array in [_set, _off, _off_v, _dent]: q.resize(ROWS)
	_rng.randomize()
	_kicks = _tune(0)

func _coin(k: float) -> int: return 1 if _rng.randf() < k else -1

func _tune(k: int) -> Array:
	var o := []
	var d := 1 if k == 0 else _coin(0.5)
	var at: float = [0.7, 0.6, 0.4][k]
	while at < float(PARTS[k].sec) - 0.4:
		if k == 0:
			o.append([at, d, 1.5, 0.9])
			at += 2.1
			d = -d
		elif k == 1:
			o.append([at, d, 3.9, 0.24])
			o.append([at + 0.62, -d, 4.4, 0.24])
			at += 2.0
			d *= _coin(0.5)
		else:
			o.append([at, d, 6.6 + 2.8 * _rng.randf(), 0.16])
			at += 0.44 + 0.34 * _rng.randf()
			d *= -_coin(0.68)
	return o

func _go(s: int) -> void:
	state = s
	st = 0.0

func step(want: int, dt: float) -> void:
	push = want if state == PULL else 0
	all += dt
	st += dt
	var q: Dictionary = PARTS[mini(part, 2)]
	var going := state != DONE
	spin += ((1.7 if going else 0.0) - spin) * (1.0 - exp(-dt * (2.2 if going else 1.6)))
	turn += spin * dt
	if state == PULL: _pull(q, dt)
	elif state == FALL:
		if falls >= 5: _finish()                                  # 怎么都扶不住：就这么一坨，也收
		elif st > 0.75: _go(PULL if taught else HELP)
	elif state == HELP:                                            # 满姨的手从右边伸过来托着
		if st > 0.62:
			a += (0.0 - a) * (1.0 - exp(-dt * 5.0))
			tall += (13.0 - tall) * (1.0 - exp(-dt * 3.0))
		if st > 2.6:
			taught = true
			part = 0
			t = 0.0
			v = 0.0
			_kicks = [[0.5, 1, 1.5, 0.9]]
			for k: Array in _tune(0).slice(1): _kicks.append([k[0] + 0.9, k[1], k[2], k[3]])
			_go(PULL)
	_swing(dt)

## 她走开了：没人扶，转盘自己慢慢停，泥软下来一点，歪着留在盘上。回来接着 step() 就行。goal = 手搭着的时候一秒转几圈
func rest(dt: float, goal := 0.0) -> void:
	push = 0
	spin += (goal - spin) * (1.0 - exp(-dt * (3.0 if goal > 0.0 else 0.9)))
	if goal == 0.0 and spin < 0.02: spin = 0.0
	turn += spin * dt
	v = 0.0
	a += (clampf(a, -0.3, 0.3) - a) * (1.0 - exp(-dt * 2.0))
	_swing(dt)

func _pull(q: Dictionary, dt: float) -> void:
	t += dt
	var f := 0.0
	for k: Array in _kicks: if k[0] <= t and t < k[0] + k[3]: f += k[1] * k[2]
	v += (q.g * ease * a - q.c * v + q.p * (0.35 + 0.65 * ease) * push + f * ease) * dt
	a += v * dt
	var low := 11.0 if part == 0 else float(PARTS[part - 1].tall)
	tall = minf(q.tall, tall + (q.tall - low) / (q.sec * 0.5) * maxf(0.0, 1.0 - absf(a) / 0.75) * dt)
	hand += (minf(0.8, 0.3 + 0.5 * fmod(all * 0.45, 1.0)) - hand) * dt * 5.0
	if push != 0:
		var i := int(hand * tall)
		for j in range(maxi(0, i - 5), mini(ROWS, i + 6)): _dent[j] = maxf(-1.6, _dent[j] - 0.9 * dt * exp(-pow((j - i) / 2.2, 2.0)))
	if absf(a) >= 1.0: _drop()
	elif t >= q.sec:
		part += 1
		t = 0.0
		taught = true                                              # 第一截自己扶住了，不用教
		if part == 3 or tall < q.tall - 3.5: _finish()             # 这一截没长够：就停在这儿，碗也是一只
		else: _kicks = _tune(part)

func _drop() -> void:
	var d := 1.0 if a > 0.0 else -1.0
	falls += 1
	if taught: ease *= EASE
	_go(FALL)
	v = 0.0
	a = (0.45 if taught else 0.92) * d
	tall = maxf(9.5, tall - (9.0 if taught else 20.0))
	_fat_v = 26.0
	t = maxf(0.0, t - BACK)
	for i in ROWS: _set[i] = _set[i] * 0.7 + d * MARK * minf(1.0, i / 12.0)

func _finish() -> void:
	_go(DONE)
	push = 0
	for i in ROWS: _set[i] += _off[i] * 0.55
	a *= 0.2
	v = 0.0

## 每一层慢半拍跟着下面那层，甩过头再晃回来；软的那截会记住自己歪过，往下的已经硬了
func _swing(dt: float) -> void:
	var lo := maxf(0.0, tall - SOFT)
	for i in ROWS:
		var u := clampf((i - lo) / minf(SOFT, tall), 0.0, 1.0) if i <= tall + 1.0 else 1.0
		var w := 19.0 - 8.0 * u
		_off_v[i] += ((a * 10.5 * pow(u, 1.4) - _off[i]) * w * w - 0.5 * w * _off_v[i]) * dt
		_off[i] += _off_v[i] * dt
		if (state == PULL or state == HELP) and i <= tall + 1.0: _set[i] += (a * 9.0 * u - _set[i]) * dt * 0.8 * u
	_fat_v += (-160.0 * fat - 9.0 * _fat_v) * dt
	fat += _fat_v * dt

## 长成什么样只看多高：0 坨，1 杯，2 碗，3 罐
func grown() -> float:
	return maxf(0.0, (tall - 11.0) / 9.0 if tall < 20.0 else 1.0 + (tall - 20.0) / 10.0 if tall < 30.0 else 2.0 + (tall - 30.0) / 11.0)

static func _along(k: int, u: float) -> float:
	var p: Array = SHAPES[k]
	for i in range(1, p.size()):
		if u <= float(p[i][0]): return lerpf(p[i - 1][1], p[i][1], (u - float(p[i - 1][0])) / (float(p[i][0]) - float(p[i - 1][0])))
	return float(p[-1][1])

## 这一刻每一层的 (正中偏多少, 半径)，从底往上。存档存的也就是这个
func shape() -> PackedVector2Array:
	var h := maxi(6, roundi(tall))
	var g := grown() if tall > 12.0 else 0.0
	var k := mini(2, int(g))
	var f := smoothstep(0.0, 1.0, g - k)
	var on := minf(1.0, spin)
	var o := PackedVector2Array()
	for i in h:
		var u := float(i) / maxi(1, h - 1)
		var c := 0.0
		for j in 7:
			var n := clampi(i + j - 3, 0, h - 1)
			c += (_set[n] + _off[n]) * SMOOTH[j] / 16.0
		c += (0.35 + absf(v) * 0.3) * u * sin(turn * TAU) * on
		var r := lerpf(_along(k, u), _along(k + 1, u), f) * (1.0 + maxf(-0.1, fat * 0.22) * (1.0 - u * 0.6))
		o.append(Vector2(c, maxf(3.0, r + _dent[i] + 0.35 * minf(1.0, h / 20.0) * sin(i * 1.37 - turn * TAU) * on)))
	return o

func mouth() -> float: return clampf((grown() - 0.25) * 2.2, 0.0, 1.0) if tall > 12.5 else 0.0
