extends Node2D
## 从折跃站去的芦苇地。正篇那张（art/reed_field）只搭房间，不进正篇：不碰存档、剧情进度、背包、成就。
## 主角、镜头的名字和 scenes/forest_test.tscn 那几张一样，far.gd 照同一个办法落地。
## room_stage.gd、reed_field.gd 把这个节点当 story_world 问：chen、room、level、prop_state()。
const STAGE := preload("res://scripts/room_stage.gd")
const BIRDS := "res://audio/ambient/forest_birds.ogg"      # 正篇芦苇地放的那条，一样轻
const BIRDS_DB := -22.0
const LOOK := 36.0
const FOLLOW := 3.0

@onready var chen: Node2D = $Chen
@onready var cam: Camera2D = $Camera

var stage := STAGE.new()
var room := "reed_field"
var level: Node = null
var _birds := AudioStreamPlayer.new()


func _ready() -> void:
	process_priority = 1              # 主角走完这一步再夹边、再对镜头
	stage.setup(room, self)
	add_child(stage)
	move_child(stage, 0)
	chen.position.x = stage.origin.x + 1226.0
	chen.ground_fn = stage.ground_y
	chen._snap()
	chen.set_env("reeds", Callable(), room, stage.origin)
	cam.position = Vector2(_cam_target(), stage.cam_y())
	stage.update(0.0, cam.position)
	var song: AudioStreamOggVorbis = load(BIRDS).duplicate()
	song.loop = true
	_birds.stream = song
	_birds.bus = "SFX"
	_birds.volume_db = -60.0
	add_child(_birds)
	if DisplayServer.get_name() != "headless":
		_birds.play()
		create_tween().tween_property(_birds, "volume_db", BIRDS_DB, 2.0).set_trans(Tween.TRANS_SINE)


func prop_state(_id: String) -> String:
	return ""


func _cam_target() -> float:
	return stage.clamp_cam_x(chen.position.x + chen.facing * LOOK)


func _process(delta: float) -> void:
	var wall: Vector2 = stage.walls()
	if chen.position.x < wall.x or chen.position.x > wall.y:
		chen.position.x = clampf(chen.position.x, wall.x, wall.y)
		chen._snap()
	cam.position.x = lerpf(cam.position.x, _cam_target(), 1.0 - exp(-FOLLOW * delta))
	cam.position.y = stage.cam_y()
	stage.update(delta, cam.position)
