extends "res://scripts/snow_spindle_test.gd"
## 初照台公园。滑手在真正的冰面上掉头，停电时日光灯只剩冷玻璃和悬架。
const SKATE_A := preload("res://art/snow_solarium/skater_0.png")
const SKATE_B := preload("res://art/snow_solarium/skater_1.png")
const COLD_GLOBE := preload("res://art/snow_solarium/far_poweroff.png")
const DAY_GLOBE := preload("res://art/snow_solarium/far.png")
var skater := Sprite2D.new()
var last_dark := false

func _ready() -> void:
	super._ready()
	skater.texture = SKATE_A
	skater.z_index = chen.z_index - 1
	skater.centered = true
	skater.offset = Vector2(0, -24)
	skater.position = Vector2(1068, 781)
	add_child(skater)
	last_dark = not flag("poweroff")
	update_power()

func _physics_process(dt: float) -> void:
	super._physics_process(dt)
	var phase := elapsed * 0.35
	skater.position = Vector2(roundf(1068 + 69 * sin(phase)), 781)
	skater.flip_h = cos(phase) < 0.0
	skater.texture = SKATE_B if sin(elapsed * 2.8) > 0.42 else SKATE_A
	update_power()

func update_power() -> void:
	var dark := flag("poweroff")
	if last_dark == dark:
		return
	last_dark = dark
	for layer in layers:
		if str(layer.name) == "far":
			layer.texture = COLD_GLOBE if dark else DAY_GLOBE
		layer.modulate = Color(0.43,0.46,0.58) if dark else Color.WHITE
	skater.modulate = Color(0.60,0.63,0.73) if dark else Color.WHITE
