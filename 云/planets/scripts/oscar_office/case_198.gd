extends RefCounted
## 第一单：还差一百九十八。不用先去商业城，客户带来的小票就是线索。
##
## 一单就是一张表，office.gd 从上往下一步一步演，加单照着这个写一份，再填进 office.gd 的 CASES。会的步骤：
##   ["act", 动作]                         客户演一遍（oscar_office_people.py / oscar_office_hog.py 的 acts）
##   ["say", "client" / "self", 三语, 样子]   说一句。样子：客户是动作名，主角是 hero.png 的 [行, 格]，可以不写
##   ["bench"]                            摊开凭据，玩家动手。用 TABLE 那张桌面，数和字在 BENCH 里
##   ["ask", [[三语, 反应], …]]             给答复。反应：["end"] 对了，往下走；["say", 三语, 样子] 客户回一句；["act", 动作] 只演不说；["renew"] 续卡那一下
##   ["pay"]                              领报酬
##   ["hush", 几秒]                        谁也不说话
##   ["walk", 路线]                        客户自己走（office.json 里那位的 paths）
##   ["slips"] / ["chair"] / ["next"]      只有这一单用：两张单子并排、推椅子挤着坐、下一位见习律师推门进来
##   ["pass"]                             客户从窗外走过去
## 旁边几样，不用的可以不写：
##   CLIENT 谁来；SHADE 墙上的影子；TABLE 哪张桌面；AFTER 做完以后屋里留着什么（"squeeze" / "gift"）
##   MOUTH 对话框的尖角离身子正中多远、多高，一种样子一项；MOODS 演完哪个动作就换到第几种样子（写 bench 就是收桌面的时候换）；CUES 动作里第几秒出什么声；BELL 哪几种样子计价器在响
const CLIENT := "pelican"
const SHADE := "shade_client"
const TABLE := preload("res://planets/scripts/oscar_office/bench_tape.gd")
const AFTER := "squeeze"
const MOUTH := [[-26.0, 131.0]]
const MOODS := {"take": 1}
const PAY := 300

## 凭据摊在桌上的样子。纸带多长、一截多宽由 fee / save 算好写进 office.json，改了这里要重跑 oscar_office_export.py bench。
const BENCH := {
	"fee": 9999, "save": 99, "times": 99,
	"by_hand": 3,                                              # 前几张要玩家自己撕、自己贴
	"tape": ["Card fee  9,999", "卡费  9,999 元", "Adhésion  9,999"],
	"renew": ["Renewal  9,999", "续卡  9,999 元", "Renouvellement  9,999"],
	"coupon": ["Renew now", "立即续卡", "Renouveler"],
	"terms": ["Terms", "会员条款", "Conditions"],
	"cap": ["Max. 99 off each", "每次最多省 99", "99 max. par achat"],
	"limit": ["99 uses only", "限用 99 次", "Limite : 99 achats"],
	"saved": ["Total saved", "累计已省", "Total économisé"],
	# 刷满以后会员卡的小屏轮着放这几页，每页两行
	"pages": [
		[["Congratulations!", "恭喜您！", "Félicitations !"], ["Saved 9,801", "累计已省 9,801", "Gagné : 9,801"]],
		[["You are only", "距离回本", "Il ne manque"], ["198 short!", "仅差 198 元", "que 198 !"]],
		[["Renew now", "立即续卡", "Renouveler"], ["9,999", "9,999 元", "9,999"]],
	],
	"gap": "198",
	"bill": ["Invoice", "缴费单", "Facture"], "bill_sum": ["Lawyer  15,000", "律师费  15,000 元", "Avocat  15,000"],
	"wage": ["Pay slip", "工资条", "Bulletin"], "wage_sum": ["Today  300", "今日  300 元", "Jour  300"],
}

const STEPS := [
	["act", "take"],
	["say", "client", ["I can't take it anymore. I can't stop crying...", "我受不了了，我一直在哭...", "J'en peux plus, j'arrête pas de pleurer..."]],
	["say", "client", ["Counselor, you've got to help me!", "律师大人，你必须帮帮我！", "Maître, il faut que vous m'aidiez !"]],
	["say", "self", ["Take your time. What happened?", "别急，慢慢说。出什么事了？", "Prenez votre temps. Que s'est-il passé ?"], [10, 4]],
	["say", "client", ["I paid 9,999 for a discount card at the mall.", "我在商业城办了张会员卡，花了9999块。", "J'ai payé 9 999 pour une carte de fidélité au centre commercial."]],
	["say", "client", ["The clerk promised I'd save that much in discounts.", "店员跟我保证，光靠打折就能把卡钱省回来。", "Le vendeur m'a juré que les remises couvriraient le prix de la carte."]],
	["say", "client", ["Last night I covered my bed in receipts. By dawn I was still 198 short.", "昨晚我把小票铺了一床。我算到天亮，还差198块。", "J'ai étalé les tickets sur mon lit. J'ai compté toute la nuit. Il manque 198."]],
	["say", "client", ["I saved 99 each time. They must've missed two receipts. Could you count them?", "每回都省99块，他们肯定漏算了两张。您帮我数数？", "J'ai économisé 99 à chaque fois. Ils ont dû oublier deux tickets. Vous voulez bien compter ?"]],
	["say", "self", ["Okay. First receipt... Big Oscar's Bathwater.", "第一张……大奥斯卡洗澡水？", "Voyons. Premier ticket… Eau du bain du Grand Oscar."], [10, 4]],
	["say", "self", ["Same on the second one. Wait, is that all you bought?", "第二张也是。怎么全是这个？", "Pareil sur le deuxième. Attendez, vous n'avez acheté que ça ?"], [21, 13]],
	["say", "client", ["The gift shop sells it. They say they bottle it while it's still warm.", "礼品店卖的。说是他一出浴缸，就趁热装瓶。", "La boutique de souvenirs en vend. Paraît qu'ils la mettent en bouteille encore chaude."]],
	["say", "self", ["What did you need all that bathwater for?", "你买这么多洗澡水干吗？", "Et vous en faites quoi, de toute cette eau ?"], [10, 4]],
	["say", "client", ["To save money! One bottle gets you the full 99 off.", "省钱啊！买一瓶就能省满99块。", "Des économies ! Une bouteille suffit pour avoir les 99 de remise."]],
	["say", "client", ["Every time I bought one, I went right back to the end of the line.", "买完一瓶，我就去队尾接着排。", "Après chaque bouteille, je retournais faire la queue."]],
	["bench"],
	["say", "self", ["I counted all 99 receipts. You saved 9,801. They didn't miss any.", "99张小票，一张都没漏。你一共省了9801块。", "J'ai compté les 99 tickets. Ça fait 9 801 de remise. Ils n'en ont oublié aucun."], [10, 4]],
	["say", "self", ["You'd need 101 discounts to break even. Look at the back. You only get 99.", "得刷101次才够卡钱。你翻过来瞧瞧，上面写着「限用99次」。", "Il faudrait 101 achats pour amortir la carte. Regardez au dos. Elle s'arrête à 99."], [13, 6]],
	["say", "client", ["So that's why they wouldn't ring up bottle number 100. Should I renew like they said?", "难怪我买第100瓶的时候，店员让我先续卡。那我续吗？", "Voilà pourquoi le vendeur a voulu me faire renouveler la carte à la centième bouteille. Je la renouvelle ?"], "fret"],
	["ask", [
		[["Renew it.", "续吧。", "Renouvelez-la."], ["renew"]],
		[["Buy two more bottles.", "再买两瓶试试。", "Achetez deux bouteilles de plus."], ["say", ["Where would I put them? Even the tub's full.", "我往哪儿放啊？浴缸里都摆满了。", "Je les mets où ? Même la baignoire est pleine."]]],
		[["Don't. That's another 9,999.", "别续。续一次又得交9999块。", "Non. Il faudrait repayer 9 999."], ["end"]],
	]],
	["say", "client", ["I paid this firm 15,000 for legal advice and all I get is “Don't renew”?", "我给你们事务所交了一万五，就换来一句「别续」？", "J'ai payé 15 000 au cabinet pour qu'on me dise « Ne renouvelez pas » ?"], "roar"],
	["pay"],
	["say", "self", ["You paid 15,000? My pay slip says 300.", "一万五？我才拿了三百啊。", "15 000 ? Sur ma fiche de paie, il y a marqué 300."], [24, 2]],
	["slips"],
	["say", "client", ["Bring your chair over here.", "你把椅子搬过来。", "Approchez votre chaise."], "wave"],
	["say", "self", ["What for?", "干吗？", "Pourquoi ?"], [21, 13]],
	["say", "client", ["Sit on my side. We both need a lawyer now.", "坐我这边。咱俩一起等律师。", "Asseyez-vous de mon côté. On va attendre l'avocat ensemble."], "talk0"],
	["chair"],
	["next"],
]
