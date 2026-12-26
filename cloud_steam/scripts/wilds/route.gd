extends "res://scripts/wilds/ground.gd"
## 坐标都相对于 sand_zhenxi。没有第二张地图，也不在存档点切关。
const STOPS := [330,865,1438,1955]
const POST := -25.0
const TURN := 4.65
const REST := 8.0
const LAP := 13.6
const DOG := 8.5
const DROP := 1.04
const GAP := 1.64
const PASS := 14.0
var hazards: Array[Dictionary] = []
var stage := 0

func reset(index: int) -> void:
	stage = index
	hazards.clear()
	for pair in [["s",620],["d",1120],["e",1327],["c",1710]]:
		hazards.append({"kind":pair[0],"x":zero.x+pair[1],"time":-1.0,"lock":0.0,"trail":0.0,"sniff":false,"alert":false})
	# 复活点后方保持安静。桥西头仍看得到哨眼，合眼待机。
	if stage > 0: hazards[0].time = REST+0.1
	if stage > 1: hazards[1].time = DOG

func post() -> Vector2:
	var x: float = zero.x + STOPS[stage]
	return Vector2(x,floor_at(x)-1)

func carrier(t: float) -> Vector2:
	var x := zero.x+1710.0
	return Vector2(x+48*(1-smoothstep(0.0,1.5,t))-maxf(t-5,0)*47,
		zero.y+155+sin(t*2)*2-123*(1-smoothstep(0,1.22,t))-146*smoothstep(5.1,7.4,t))

func beam_on(q: Dictionary) -> bool:
	return q.time >= 0 and fposmod(q.time,6.45)<3.15

func gaze(q: Dictionary) -> float:
	return sin(fposmod(q.time,6.45)*1.62-1.1)

func scan(q: Dictionary) -> float:
	return q.x+gaze(q)*39

func dog_at(q: Dictionary) -> float:
	var t: float = q.time
	var nose: float = q.x+280
	var mark: float = q.trail if q.sniff else q.x-165
	var stop := (nose-mark)/113.0
	if t < stop: return nose-t*113
	var linger := 1.52 if q.sniff else 0.46
	var late := maxf(0,t-stop-linger)
	if q.sniff: return mark+minf(1.12,late)*104-maxf(0.0,late-1.12)*153
	return mark-late*136

func dog_way(q: Dictionary) -> int:
	var since: float = q.time-(q.x+280-q.trail)/113.0-1.52
	return 1 if q.sniff and since>0 and since<1.12 else -1

func sniffing(q: Dictionary) -> bool:
	return q.sniff and absf(dog_at(q)-q.trail)<3.0

func patrol(q: Dictionary) -> Array:
	var t: float = q.time
	var out := []
	if t < 0 and q.kind != "s": return out
	if q.kind == "s":
		var back := t >= TURN
		var u := smoothstep(TURN,REST,t) if back else 1.0-smoothstep(0.0,4.15,t)
		out.append(["disc",q.x+lerpf(-227,170,u),112.0+sin(t*2.3)*3,59.0,t>=0 and t<REST,back,0])
	elif q.kind == "c":
		for i in 3:
			var start := DROP+GAP*i
			var fly := t-start
			if fly < 0 or fly>8.5: continue
			# 小艇留在舱门背后，垂直落出后才转向和开灯。
			var bay := carrier(start)+Vector2((1-i)*55,83)
			var x := bay.x-maxf(fly-0.42,0.0)*134
			var y := lerpf(bay.y,zero.y+300.0-13*i,smoothstep(0,0.72,fly))
			out.append(["small",x,floor_at(x)-y,48.0,fly>0.43,false,i])
	return out

func hit(q: Dictionary,p: Vector2) -> bool:
	if q.time < 0 or covered(p): return false
	var above := floor_at(p.x)-p.y
	match q.kind:
		"d":
			var ahead := (p.x-dog_at(q))*dog_way(q)
			return above < 38 and ahead > -12 and ahead < 83
		"e": return beam_on(q) and absf(p.x-scan(q)) < 64.0-maxf(0,above)*0.46
		_:
			for lamp in patrol(q):
				if lamp[4] and absf(p.x-lamp[1]) < lamp[3]-maxf(0,above)*0.32: return true
	return false
