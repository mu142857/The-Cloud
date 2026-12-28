extends SceneTree
## 只测内存中的账本，不开关卡、不接触正式存档。
const ECO := preload("res://planets/scripts/economy.gd")
const LEDGER := preload("res://planets/scripts/shops/ledger.gd")
const ORDERS := preload("res://planets/scripts/shops/orders.gd")
var eco := ECO.new()
var cash := LEDGER.new(eco)
var jobs := ORDERS.new(cash)
var failures := 0

func check(ok: bool, tag: String) -> void:
	if not ok:
		failures += 1
		printerr("ORDER FAIL ",tag)

func _initialize() -> void:
	eco.new_game("canyon",{"clay_bowl":2})
	var till := cash.till("zhengyi")
	check(cash.trade("zhengyi","clay_bowl",true).ok and cash.money()==320,"supper")
	check(cash.till("zhengyi")==till-320 and not eco.has("zhengyi").stock.has("clay_bowl"),"bowl stays at table")
	check(not cash.trade("zhengyi","clay_bowl",true).ok and cash.clean("clay_bowl")==1,"one per day")
	eco.restock()
	check(cash.offer("zhengyi","clay_bowl")==320,"new day")
	eco.guard_pocket("zhengyi")
	check(cash.offer("zhengyi","clay_bowl")==0 and cash.offer("zhengyi","greens")>0,"only favour suspended")

	eco.new_game("canyon",{"jar":1,"cloth":1})
	var q := jobs.quote()
	var snapshot := eco.to_save()
	check(not jobs.ship(q).ok and eco.to_save()==snapshot,"postage missing")
	cash.deposit(100)
	check(jobs.ship(q).ok and cash.money()==0 and cash.clean("jar")==0 and cash.clean("cloth")==0,"ship once")
	check(eco.from_save(JSON.parse_string(JSON.stringify(eco.to_save()))),"in transit save")
	check(not jobs.ship(q).ok and not jobs.collect().ok,"no resend or early cash")
	eco.restock()
	eco.restock()
	check(eco.from_save(eco.to_save()) and jobs.collect().ok and cash.money()==1100,"collect after two nights")
	check(not jobs.collect().ok and jobs.quote().item=="clay_bowl","no duplicate collection")
	eco.new_game("canyon",{"coin":1,"cloth":1})
	eco.gift("jar",{}, {})
	eco.steal("gangpo","jar")
	check(not jobs.ship(jobs.quote()).ok and eco.count("jar")==2,"gifts and theft excluded")

	for answer in ["quiet","signed"]:
		eco.new_game("canyon",{"coin":1,"jar":1,"shard_scrap":4})
		check(not jobs.accept().ok,"hear both first")
		cash.book().heard_manyi = true
		cash.book().heard_gangpo = true
		check(jobs.accept().ok and not jobs.accept().ok,"accept once")
		eco.guard_pocket("manyi")
		check(not jobs.pave(answer).ok and cash.clean("shard_scrap")==4,"guarded")
		eco.restock()
		var old := jobs.quote()
		check(jobs.pave(answer).ok and cash.money()==640 and cash.clean("shard_scrap")==2,"pave and pay")
		check(not jobs.pave(answer).ok and not jobs.ship(old).ok,"no double reward or stale quote")
		check(eco.from_save(eco.to_save()) and cash.book().paving==answer,"remember choice")
		if answer=="signed":
			check(jobs.pack_case().ok and not jobs.pack_case().ok and cash.money()==520,"one case")
			check(jobs.quote().amount==1500 and jobs.quote().pack=="case","signed ware")
		else:
			check(jobs.quote().amount==1100 and jobs.quote().pack=="free","wrapped for free")
		check(jobs.ship(jobs.quote()).ok and not cash.book().has("case"),"send with favour")
		eco.guard_pocket("gangpo")
		eco.restock()
		check(jobs.collect().ok and cash.money()==(1920 if answer=="signed" else 1640),"locked payout")
	print("ORDER END failures=",failures)
	quit(failures)
