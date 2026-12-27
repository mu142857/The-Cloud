extends RefCounted
## 只读镇西原图的路面、桥板与沟底。角色照常走 area.gd 的碰撞和岔路。
var zero := Vector2.ZERO
var road := PackedFloat32Array()
var under := PackedFloat32Array()

func setup(area: Node2D) -> void:
	zero = (area.v(area.nodes[area.key("sand_zhenxi/飞船")])-Vector2(330,405.2)).round()
	var block: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://planets/art/areas/sand_zhenxi/walk.json"))
	road.resize(1969)
	road.fill(405.0)
	under.resize(1969)
	for path in block.paths:
		if path.a in ["西边","飞船","车马店门口","车马店口","桥西头","桥东头"] and path.b in ["飞船","车马店门口","车马店口","桥西头","桥东头","下街西口"]:
			_fill(road,path.points)
		if path.a in ["桥西头","沟里","绳梯脚","沟东脚"] and path.b in ["沟里","绳梯脚","沟东脚","桥东头"]:
			_fill(under,path.points)

func _fill(out: PackedFloat32Array, points: Array) -> void:
	for i in range(1,points.size()):
		var a: Array = points[i-1]
		var b: Array = points[i]
		for x in range(roundi(a[0]),roundi(b[0])+1):
			if x >= 0 and x < out.size(): out[x] = lerpf(a[1],b[1],inverse_lerp(a[0],b[0],x))

func floor_at(x: float) -> float:
	return zero.y+road[clampi(roundi(x-zero.x),0,1968)]

func below(x: float) -> float:
	return maxf(floor_at(x),zero.y+under[clampi(roundi(x-zero.x),0,1968)])

func covered(p: Vector2) -> bool:
	return p.x-zero.x > 1498 and p.x-zero.x < 1950 and p.y > floor_at(p.x)+19
