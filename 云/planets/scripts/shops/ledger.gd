extends RefCounted
## 陶瓦镇柜台。沿用 economy 的实物、钱包、补货、整笔回滚和存档。
## 1 串陶片折 100 元。不到一串的零钱留在账上，凑齐即进大衣。
const CASH := {"shard":100,"stamped_shard":200,"coin":400}
const POTS := ["jar","clay_bowl"]
const OTHER := {"gangpo":"manyi","manyi":"gangpo"}
const KITS := {"lining":400,"manual":250}
# 柜台的标价和收购范围。食堂的一碗面与缝在大衣上的装备不回收。
const GOODS := {
	"gangpo":{"jar":300,"clay_bowl":200,"roof_tile":200,"shard_scrap":60},
	"manyi":{"jar":300,"clay_bowl":200,"cloth":400,"salt":300},
	"zhengyi":{"greens":300,"melon_strip":200},
	"kit":{"cloth":400,"copper_bead":400,"shard_scrap":60}
}
const BOWL := 320 # 蒸姨每天给晚归的客人添一只碗，单独收一次
const ESCROW := 400 # 缸婆要留下买铜铃的钱
var eco: RefCounted

func _init(e: RefCounted) -> void:
	eco = e

func book() -> Dictionary:
	var place: Dictionary = eco.s.places.canyon
	if not place.has("counter"): place.counter = {}
	# 12-29 接陶片换成残局。旧档里买过接片手套的，换成同价的旧棋谱。
	if place.counter.erase("glove"): place.counter.manual = true
	return place.counter

func clean(id: String) -> int:
	return eco.count(id,false)-eco.count_stolen(id)

func money() -> int:
	var value := int(book().get("change",0))
	for id in CASH: value += clean(id)*int(CASH[id])
	return value

func _remove(id: String) -> void:
	# 不自动拿礼物或赃物抵价，尤其不能在混有合法货时由 _take 优先洗掉赃物。
	for entry in eco.s.bag:
		if entry.id==id and not entry.has("stolen") and not entry.has("from"):
			entry.n -= 1
			if entry.n==0: eco.s.bag.erase(entry)
			return

func _change(delta: int) -> void:
	var amount := int(book().get("change",0))+delta
	for id in CASH:
		while amount<0 and clean(id)>0:
			_remove(id)
			amount += int(CASH[id])
	# 需要找零时不拆大衣里别的物件。若额外一串放不下，零钱暂留柜台。
	var stack := int(eco.data.bag.stack.shard)
	var room: int = maxi(0,eco.capacity()-eco.slots_used())*stack + posmod(-eco.count("shard"),stack)
	var stacks := mini(room,floori(amount/100.0))
	if stacks>0: eco._put("shard",stacks)
	book().change = amount-100*stacks

func deposit(delta: int) -> Dictionary:
	if money()+delta<0: return eco._no("poor")
	return eco._do(func(): _change(delta),{"amount":delta})

func till(pid: String) -> int:
	var purse: Dictionary = eco.has(pid).purse
	return int(purse.get("shard",0))*100+int(eco.has(pid).get("loose",0))

func _till(pid: String, delta: int) -> void:
	var value := till(pid)+delta
	var trader: Dictionary = eco.has(pid)
	trader.loose = value%100
	if value<100: trader.purse.erase("shard")
	else: trader.purse.shard = floori(value/100.0)

func price(pid: String, id: String) -> int:
	if pid=="zhengyi" and id=="noodles": return eco.ask(pid,id)*100
	if not GOODS.get(pid,{}).has(id): return 0
	if not POTS.has(id): return GOODS[pid][id]
	var base := int(GOODS[pid][id])
	# 别家刚卖出一件，本店同款降一成。再卖出就换对面降价。
	var last: String = book().get("sale_"+id,"")
	return roundi(base*0.9) if last==OTHER[pid] else base

func offer(pid: String, id: String) -> int:
	if pid=="zhengyi" and id=="clay_bowl":
		return 0 if book().get("supper",false) or eco.guarding(pid) else BOWL
	return roundi(price(pid,id)*0.8) if GOODS.get(pid,{}).has(id) else 0

func can_pay(pid: String, id: String, reserve: bool) -> bool:
	return till(pid)-offer(pid,id)>=(ESCROW if pid=="gangpo" and reserve else 0)

func trade(pid: String, id: String, selling: bool, reserve := true) -> Dictionary:
	var n := offer(pid,id) if selling else price(pid,id)
	if n<=0: return eco._no("refused")
	var stock: Dictionary = eco.has(pid).stock
	if selling:
		if clean(id)<1: return eco._no("no_goods")
		if not can_pay(pid,id,reserve): return eco._no("broke")
	else:
		if int(stock.get(id,0))<1: return eco._no("empty")
		if money()<n: return eco._no("poor")
	var delta := n if selling else -n
	return eco._do(func():
		if selling:
			_remove(id)
			if pid=="zhengyi" and id=="clay_bowl":
				book().supper = true # 上桌使用，不能从货架买回再卖
			else:
				eco._add(stock,id,1)
				eco._add(eco.has(pid).bought,id,1)
		else:
			eco._add(stock,id,-1)
			if id!="noodles": eco._put(id,1)
			if id in POTS: book()["sale_"+id] = pid
			eco.s.paid = true
		_till(pid,-delta)
		_change(delta)
		var key := "visits_"+pid
		book()[key] = int(book().get(key,0))+1
		,{"amount":delta})

func equip(id: String) -> Dictionary:
	if not KITS.has(id) or book().get(id,false): return eco._no("owned")
	if money()<int(KITS[id]): return eco._no("poor")
	return eco._do(func():
		_change(-int(KITS[id]))
		book()[id] = true
		eco.s.paid = true
		,{"amount":-int(KITS[id])})

## 豆子的残局解开了几局。每局的钱只给一次，进度和钱一起落账。
func cleared() -> int:
	return int(book().get("endgame",0))

func solve(k: int, pay: int) -> Dictionary:
	if k!=cleared(): return eco._no("done")
	return eco._do(func():
		_change(pay)
		book().endgame = k+1
		,{"amount":pay})

func toss(guess: int) -> Dictionary:
	if guess not in [0,1]: return eco._no("refused")
	if money()<50: return eco._no("poor")
	var side := randi_range(0,1)
	var delta := 50 if side==guess else -50
	var result := deposit(delta)
	result["side"] = side
	return result

# 物品栏与容量计算使用相同的堆叠规则。礼物单放，混在一起的同类物品先卖自有的。
func inventory(pid: String) -> Array:
	var slots := []
	var piles := {}
	for e: Dictionary in eco.s.bag:
		var id: String = e.id
		var name: String = eco.item_name(id)
		if e.has("from"):
			slots.append([id,name,0,id,1,"别人送的，留着吧。"])
			continue
		if piles.has(id): continue
		piles[id] = true
		var n: int = eco.count(id,false)
		var owned := clean(id)
		var stack: int = eco.data.bag.stack.get(id,1)
		while n>0:
			var count := mini(n,stack)
			var bid := offer(pid,id)
			var why := ""
			if owned<=0: why = "这东西来路不明，我可不敢收。"
			elif eco.is_money(id): why = "这是钱，买东西时用。"
			elif bid<=0: why = "这件我用不上。"
			slots.append([id,name,bid if why=="" else 0,id,count,why])
			n -= count
			owned -= count
	return slots
