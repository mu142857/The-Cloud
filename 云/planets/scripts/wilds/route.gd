extends "res://planets/scripts/wilds/ground.gd"
## 坐标都相对于 sand_zhenxi。没有第二张地图，也不在存档点切关。
const STOPS := [330,865,1438,1955]
const POST := -25.0
const TURN := 4.65
const REST := 8.0
const LAP := 13.6
const DOG := 9.2
const CROUCH := 1.6
const LEAP := 2.02
const LAND := 2.88
const DROP := 1.04
const GAP := 1.64
const PASS := 16.0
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

# 先压低身子，扑到最后一处脚印前，嗅闻、越过、突然折返，最后向西撤。
# 起扑前锁定落点。伪装不会被识破，跑过留痕会多检查一次。
func turn_end(q: Dictionary) -> float:
	return 5.88 if q.sniff else 5.08

func dog_at(q: Dictionary) -> float:
	var t: float = q.time
	var hold: float = q.x+40
	if t<CROUCH: return q.x+280-150*t
	if t<LEAP: return hold+7*smoothstep(CROUCH,LEAP,t)
	var mark: float = q.trail
	if t<LAND: return lerpf(hold+7,mark+43,1-pow((LAND-t)/(LAND-LEAP),1.6))
	if t<3.84: return mark+43-7*smoothstep(LAND,3.84,t)
	if t<4.38: return mark+36-105*smoothstep(3.84,4.38,t)
	var reach := 94.0 if q.sniff else 48.0
	if t<5.08: return mark-69+(69+reach)*smoothstep(4.38,5.08,t)
	return mark+reach-maxf(t-turn_end(q),0.0)*218

func dog_way(q: Dictionary) -> int:
	return 1 if q.time>=4.38 and q.time<5.08 else -1

func sniffing(q: Dictionary) -> bool:
	return (q.time>=LAND and q.time<3.84) or (q.time>=5.08 and q.time<turn_end(q))

func dog_gone(q: Dictionary,p: Vector2) -> bool:
	return q.time>=turn_end(q) and dog_at(q)<p.x-68

func bridge_clear(q: Dictionary,p: Vector2) -> bool:
	# 末艇的后沿完全离开脚下，才允许解除伪装。
	if q.time < DROP+2*GAP+0.72: return false
	for lamp in patrol(q):
		if lamp[1]+lamp[3]+10>p.x: return false
	return true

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
			return above < 46 and ahead > -18 and ahead < (106 if q.time>=LEAP and q.time<LAND else 83)
		"e": return beam_on(q) and absf(p.x-scan(q)) < 64.0-maxf(0,above)*0.46
		_:
			for lamp in patrol(q):
				if lamp[4] and absf(p.x-lamp[1]) < lamp[3]-maxf(0,above)*0.32: return true
	return false
