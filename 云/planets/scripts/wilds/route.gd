extends "res://planets/scripts/wilds/ground.gd"
## 坐标都相对于 sand_zhenxi。没有第二张地图，也不在存档点切关。
const STOPS := [330,865,1438,1955]
const POST := -25.0
const TURN := 4.65
const REST := 8.0
const LAP := 13.6
const EYE_CYCLE := 6.45
const SHUT := 3.15
const WIND_UP := EYE_CYCLE-0.78
const EYE_REACH := 103.0  # 摆幅 39 加地面光锥半宽 64
const SHELL := 1210.0
const FORK := 1488.0
const STAIRS := 1782.0
var crab := SHELL
var scurrying := false

const DOG := 12.0
const CROUCH := 1.6
const LEAP := 2.02
const LAND := 2.88
const DROP := 1.04
const GAP := 1.64
const PASS := 16.0
var hazards: Array[Dictionary] = []
var stage := 0

# 货台的陶盖，按猎犬的时钟走。只在本次搜查有效，不碰背包。
const CLACK := 0.50
const BOUNCES := [CLACK, 0.78, 0.94]
const REST_X := 166.0
var tossed := -1.0
var palm := 0.0
var chase := -1.0
var pursuit_x := 0.0
var reach_lid := 0.0

func reset(index: int) -> void:
	stage = index
	crab = FORK if index==2 else SHELL
	scurrying = false
	tossed = -1.0
	chase = -1.0
	hazards.clear()
	for pair in [["s",620],["d",1120],["e",1327],["c",1710]]:
		hazards.append({"kind":pair[0],"x":zero.x+pair[1],"time":-1.0,"lock":0.0,"trail":0.0,"marks":PackedFloat32Array(),"sniff":false,"alert":false})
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
	return q.time >= 0 and fposmod(q.time,EYE_CYCLE)<SHUT

# 只在走得完时才催人出发。把起步、读提示和五帧解除伪装都算进去。
func room_to_cross(q: Dictionary,p: Vector2,hidden: bool,moving := false) -> bool:
	if q.time < 0 or beam_on(q): return false
	var remaining := EYE_CYCLE-fposmod(q.time,EYE_CYCLE)
	var walk := maxf(0,q.x+EYE_REACH-p.x)/150.0
	return remaining >= walk+(0.03 if moving else 0.40)+(0.50 if hidden else 0.0)

# 寄居蟹先看灯。桥头和阶梯脚各停一下，等她看得见再往前跑。
func follow_crab(p: Vector2,dt: float) -> void:
	scurrying = false
	if stage < 1: return
	var x := p.x-zero.x
	var goal := crab
	if crab < FORK and (hazards[2].time>=SHUT or stage>=2):
		goal = FORK
	elif crab >= FORK and crab < STAIRS and (crab>FORK or x>=1378):
		goal = STAIRS
	elif crab >= STAIRS and (crab>STAIRS or (x>1680 and covered(p))):
		goal = 2280.0
	if goal <= crab: return
	var slope := (below(zero.x+crab+2)-below(zero.x+crab-2))*0.25
	crab = move_toward(crab,goal,dt*197.0/sqrt(1+slope*slope))
	scurrying = true

func gaze(q: Dictionary) -> float:
	return sin(fposmod(q.time,EYE_CYCLE)*1.62-1.1)

func scan(q: Dictionary) -> float:
	return q.x+gaze(q)*39

func can_flick() -> bool:
	var dog := hazards[1]
	return stage == 1 and tossed < 0 and dog.time >= 0 and dog.time < 3.84

func flick(x: float) -> void:
	if not can_flick(): return
	tossed = hazards[1].time
	palm = x

func lid_x(age: float) -> float:
	if age < 0.10: return palm - 36.0
	if age < CLACK: return palm - lerpf(36,105,(age-0.10)/(CLACK-0.10))
	if age < 0.78: return palm - lerpf(105,145,(age-CLACK)/0.28)
	if age < 0.94: return palm - lerpf(145,161,(age-0.78)/0.16)
	return palm - lerpf(161,REST_X,smoothstep(0.94,1.17,age))

func chase_lid(q: Dictionary) -> bool:
	# 落地声才改变目标。已经扑出就先落回地面，不在半空改方向。
	if tossed < 0 or chase >= 0 or q.time < tossed+CLACK: return false
	if q.time >= LEAP and q.time < LAND: return false
	pursuit_x = dog_at(q)
	chase = maxf(LEAP,q.time)
	if chase > q.time: pursuit_x = q.x+47
	var distance := pursuit_x-(palm-REST_X+43.0)
	reach_lid = chase+clampf(distance/315.0,0.55,1.46)
	return true

func after_noise(q: Dictionary) -> bool:
	return chase >= 0 and q.time >= chase

func flight(q: Dictionary) -> float:
	var land := reach_lid if chase == LEAP else LAND
	return clampf((q.time-LEAP)/(land-LEAP),0,1)

# 先压低身子，扑到最后一处脚印前，嗅闻、越过、突然折返，最后向西撤。
# 起扑前锁定落点。伪装不会被识破，跑过留痕会多检查一次。
func turn_end(q: Dictionary) -> float:
	if after_noise(q): return reach_lid+0.82
	return 5.88 if q.sniff else 5.08

func dog_at(q: Dictionary) -> float:
	var t: float = q.time
	if after_noise(q):
		var nose := palm-REST_X+43.0
		if t < reach_lid:
			var u := (t-chase)/(reach_lid-chase)
			return lerpf(pursuit_x,nose,1.0-pow(1.0-u,1.35))
		return nose-maxf(0,t-turn_end(q))*218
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
	if after_noise(q): return -1
	return 1 if q.time>=4.38 and q.time<5.08 else -1

func sniffing(q: Dictionary) -> bool:
	if after_noise(q): return q.time>=reach_lid and q.time<turn_end(q)
	return (q.time>=LAND and q.time<3.84) or (q.time>=5.08 and q.time<turn_end(q))

func dog_gone(q: Dictionary,p: Vector2) -> bool:
	return (after_noise(q) or q.time>=turn_end(q)) and dog_at(q)<p.x-68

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
			return above < 46 and ahead > -18 and ahead < (106 if flight(q)>0 and flight(q)<1 else 83)
		"e": return beam_on(q) and absf(p.x-scan(q)) < 64.0-maxf(0,above)*0.46
		_:
			for lamp in patrol(q):
				if lamp[4] and absf(p.x-lamp[1]) < lamp[3]-maxf(0,above)*0.32: return true
	return false
