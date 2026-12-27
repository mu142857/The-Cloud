extends Node
## 每间房自己的环境声：views 里写 sound（循环的声音文件）和 loud（分贝，不写 0）。换房时旧的淡出、新的淡入，两边叠着走，不硬停也不留空。
## 走在两间交界的地方，两边的声音按各占几成一起响。main.gd 建，换区域、换星球它还在，所以那时也是淡过去的。

const AMBIENCE := preload("res://planets/scripts/ambience.gd")      # 砂岩星球的底声，按位置算，不按房间
const MIX := preload("res://planets/scripts/mix.gd")                # 谁让谁
const SEC := 2.0                     # 从没有到全响要几秒
var main: Node
var voices := {}                     # 声音文件 → {node, level 0～1, loud}

func _ready() -> void:
	for k: GDScript in [AMBIENCE, MIX]:
		var a: Node = k.new()
		a.main = main
		main.add_child.call_deferred(a)

func _process(dt: float) -> void:
	var want := {}
	if main.area and main.area.stream:
		for q in main.area.rooms_at(main.player.position):
			var path := str(q[0].get("sound", ""))
			if path == "": continue
			want[path] = want.get(path, 0.0) + q[1]
			if not voices.has(path): _start(path, float(q[0].get("loud", 0.0)))
	for path in voices.keys():
		var v: Dictionary = voices[path]
		v.level = move_toward(v.level, want.get(path, 0.0), dt / SEC)
		v.node.volume_db = v.loud + linear_to_db(maxf(sin(v.level * PI / 2.0) * (1.0 - 0.7 * (main.air.press if main.air else 0.0)), 0.0001))          # 飞碟来了，别的声音压下去
		if v.level > 0.0 or want.has(path): continue
		v.node.queue_free()
		voices.erase(path)

func _start(path: String, loud: float) -> void:
	var s := AudioStreamPlayer.new()
	s.stream = load(path)
	s.volume_db = -80.0
	add_child(s)
	s.play()
	voices[path] = {"node": s, "level": 0.0, "loud": loud}
