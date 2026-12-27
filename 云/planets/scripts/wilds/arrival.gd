extends "res://planets/scripts/main.gd"
## 从荒野来时直接站在镇口。原来的地点和时段表仍供镇内各项任务使用。
const PIXEL := preload("res://planets/scripts/steal_text.gd")
var entering := true

func enter_at(key: String) -> void:
	super.enter_at("sand_huaishu/下街西口" if entering and area.id == "sand" and key == "sand_zhenxi/飞船" else key)
	entering = false

func _ready() -> void:
	super._ready()
	# 自己的过场层，玩家一进镇就能动，不和门、换区共用 fade。
	var dusk := ColorRect.new()
	dusk.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dusk.size = VIEW
	dusk.color = Color("301f2c")
	ui.add_child(dusk)
	var crowd := AudioStreamPlayer.new()
	crowd.stream = preload("res://planets/audio/sfx/amb_crowd.wav")
	crowd.volume_db = -30
	add_child(crowd)
	crowd.tree_exiting.connect(crowd.stop)
	# 无声自测在淡入刚开始时就切换场景，Dummy 驱动还没有消费播放请求。
	if AudioServer.get_driver_name() != "Dummy": crowd.play()
	var title := Label.new()
	title.text = ["陶瓦镇", "Tile Town", "Village des tuiles"][lang]
	title.add_theme_font_override("font", PIXEL.font())
	title.add_theme_font_size_override("font_size",28)
	title.add_theme_color_override("font_color",Color("ffe3a0"))
	title.add_theme_color_override("font_outline_color",Color("382432"))
	title.add_theme_constant_override("outline_size",2)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.size = Vector2(480,32)
	title.position.y = 32
	ui.add_child(title)
	var tw := create_tween()
	tw.tween_property(dusk,"color",Color(0.95,0.46,0.21,0.16),1.55)
	tw.parallel().tween_property(crowd,"volume_db",-14.0,1.55)
	tw.tween_property(dusk,"modulate:a",0.0,3.0)
	tw.parallel().tween_property(crowd,"volume_db",-50.0,3.0)
	tw.parallel().tween_property(title,"modulate:a",0.0,1.5).set_delay(1.5)
	tw.tween_callback(crowd.queue_free)
	tw.tween_callback(dusk.queue_free)
	tw.tween_callback(title.queue_free)
