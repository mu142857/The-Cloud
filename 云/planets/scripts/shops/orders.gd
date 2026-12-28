extends RefCounted
## 陶瓦镇人情和寄售。只存已经发生的事，报价时不扣货。晨间结算由 economy.restock 推进。
const REPAIR := 240
const CASE_FEE := 120
const POSTAGE := 100
const SIGNATURE := 400
const CONSIGN := {"jar":1100, "clay_bowl":900}
var ledger: RefCounted
var eco: RefCounted

func _init(counter: RefCounted) -> void:
	ledger = counter
	eco = counter.eco

# 同一位店主在不同阶段提供不同的谈话。护包时可照常买卖，私下的忙等明早再谈。
func topic(pid: String) -> String:
	var b: Dictionary = ledger.book()
	match pid:
		"manyi":
			if b.has("paving"): return "thanks"
			if b.get("repair",false): return "remind"
			if b.has("heard_manyi") and b.has("heard_gangpo"): return "errand"
		"gangpo":
			if b.get("repair",false): return "threshold"
			if b.has("paving"): return "door"
			if b.has("heard_gangpo") and b.has("heard_manyi"): return "hint"
		"zhengyi":
			if not b.get("supper",false): return "bowl"
		"kit":
			if b.get("case",false): return "packed"
			if b.get("paving","")!="quiet": return "packing"
		"gate":
			if b.has("shipment"): return "collect" if b.shipment.ready else "transit"
			return "consign"
	return ""

# 按实际寄出的顺序换货。睡几晚、读几次档都不会换掉已谈好的单。
func quote() -> Dictionary:
	var b: Dictionary = ledger.book()
	var item := "clay_bowl" if int(b.get("sent",0))%2 else "jar"
	var signed_pot: bool = b.get("paving","")=="signed" and not eco.guarding("gangpo")
	var pack := "cloth"
	if b.get("paving","")=="quiet" and not eco.guarding("manyi"): pack = "free"
	elif b.get("case",false): pack = "case"
	return {"item":item, "pack":pack, "amount":int(CONSIGN[item])+(SIGNATURE if signed_pot else 0)}

func accept() -> Dictionary:
	if topic("manyi")!="errand" or eco.guarding("manyi"): return eco._no("later")
	return eco._do(func(): ledger.book().repair = true, {})

func pave(answer: String) -> Dictionary:
	if answer not in ["signed","quiet"] or topic("gangpo")!="threshold": return eco._no("later")
	if eco.guarding("gangpo") or eco.guarding("manyi"): return eco._no("guard")
	if ledger.clean("shard_scrap")<2: return eco._no("scraps")
	if ledger.till("manyi")<REPAIR: return eco._no("till")
	return eco._do(func():
		ledger._remove("shard_scrap")
		ledger._remove("shard_scrap")
		ledger._till("manyi",-REPAIR)
		ledger._change(REPAIR)
		ledger.book().erase("repair")
		ledger.book().paving = answer
		,{"amount":REPAIR})

func pack_case() -> Dictionary:
	if topic("kit")!="packing": return eco._no("later")
	if ledger.clean("shard_scrap")<2: return eco._no("scraps")
	if ledger.money()<CASE_FEE: return eco._no("money")
	return eco._do(func():
		ledger._remove("shard_scrap")
		ledger._remove("shard_scrap")
		ledger._change(-CASE_FEE)
		ledger._till("kit",CASE_FEE)
		ledger.book()["case"] = true
		eco.s.paid = true
		,{"amount":-CASE_FEE})

func ship(agreed: Dictionary) -> Dictionary:
	var q := quote()
	if topic("gate")!="consign" or agreed!=q: return eco._no("later")
	if ledger.clean(q.item)<1: return eco._no(q.item)
	if q.pack=="cloth" and ledger.clean("cloth")<1: return eco._no("cloth")
	if ledger.money()<POSTAGE: return eco._no("money")
	return eco._do(func():
		ledger._remove(q.item)
		if q.pack=="cloth": ledger._remove("cloth")
		if q.pack=="case": ledger.book().erase("case")
		ledger._change(-POSTAGE)
		ledger.book().shipment = {"item":q.item, "amount":q.amount, "ready":false}
		eco.s.paid = true
		,{"amount":-POSTAGE})

func collect() -> Dictionary:
	if topic("gate")!="collect": return eco._no("later")
	var b: Dictionary = ledger.book()
	var amount: int = b.shipment.amount
	return eco._do(func():
		ledger._change(amount)
		b.erase("shipment")
		b.sent = int(b.get("sent",0))+1
		,{"amount":amount})
