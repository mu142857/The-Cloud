extends Node2D
## 门边飘着的：孢子慢慢落，雪从门里斜着吹进来几片，砂岩门上漏下一股细沙。
## 数在 data/oscar_terminal.json 每层的 motes 里，和离线预览（tools/oscar_terminal/worlds.py 的 drift）同一组、同一个算法，
## 只按时间算位置，100 毫秒动一格。每条：[种类, x, y, 往右几格一秒, 往下几格一秒, 活几秒, 错开几秒, 左右晃几格, 大小, 隔多久来一回]。
## 沙那条的「左右晃几格」写的是它落到哪一行。
const TONE := {
	"spore": [Color8(214, 246, 226), Color8(150, 206, 190)],
	"flake": [Color8(236, 242, 250), Color8(186, 200, 220)],
	"sand": [Color8(246, 196, 128), Color8(214, 146, 84)],
}

var all: Array = []
var _beat := -1


func at(clock: float) -> void:
	var b := int(clock * 10.0)
	if b != _beat and not all.is_empty():
		_beat = b
		queue_redraw()


func _grit(i: float, s: float) -> float:
	return fposmod(sin(i * 12.9898 + s * 4.1) * 43758.5453, 1.0)


func _draw() -> void:
	var t := _beat / 10.0
	for m: Array in all:
		var life: float = m[5]
		var q := fmod(t + m[6], m[9] if m[9] > 0.0 else life)
		if q >= life:
			continue
		var ink: Array = TONE[m[0]]
		var n: float = m[8]
		if m[0] == "sand":                 # 一股细沙：头先落到底，尾巴后走
			var bottom: float = m[7]
			var fall: float = m[4]
			var low := minf(bottom, m[2] + fall * q)
			var high := maxf(m[2], bottom - fall * (life - q)) if life - q < (bottom - m[2]) / fall else float(m[2])
			var i := floorf((high - fall * q) / 9.0)
			while i * 9.0 + fall * q < low:      # 一绺一绺的，长短不一，越往下越散
				var from := i * 9.0 + fall * q
				var v := _grit(i, m[6])
				var a := roundf(maxf(high, from))
				var b := roundf(minf(low, from + 3.0 + 8.0 * v))
				var side := floorf((maxf(high, from) - m[2]) / (bottom - m[2]) * 2.4 * (_grit(i, m[6] + 5.0) - 0.3) + 0.5)
				if b > a and v > 0.14:
					draw_rect(Rect2(m[1] + side, a, 2 if n > 1.0 and v > 0.5 else 1, b - a), ink[0 if v > 0.6 else 1])
				i += 1.0
			if low >= bottom:
				draw_rect(Rect2(m[1] - 2 - _beat % 2, bottom - 1, 5 + n, 1), ink[0])
			continue
		var u := q / life
		draw_rect(Rect2(roundf(m[1] + m[3] * q + sin(q * 1.7 + m[6]) * m[7]), roundf(m[2] + m[4] * q), n, n), ink[0 if u > 0.15 and u < 0.8 else 1])
