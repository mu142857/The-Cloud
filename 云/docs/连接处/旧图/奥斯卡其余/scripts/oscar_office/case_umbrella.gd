extends RefCounted
## 第二单：免费的伞。步骤怎么写见 case_198.gd。
## 她一共八句。收伞不在答复里选，是玩家在桌面上自己把伞收了，计价器就不响了。
const PAY := 300
const CLIENT := "hedgehog"
const SHADE := "shade_hedgehog"
const TABLE := preload("res://planets/scripts/oscar_office/bench_umbrella.gd")
const AFTER := "gift"
## 撑着伞、收了伞坐着、站在桶边。伞撑着的时候对话框让到伞上头。
const MOUTH := [[-20.0, 112.0], [-24.0, 142.0], [-22.0, 150.0]]
const MOODS := {"bench": 1, "drop": 2}
const BELL := [0]
const CUES := {
	"offer": [[0.1, "brolly_swing", -12.0, 1.0], [0.5, "brolly_set", -8.0, 1.0], [0.55, "splash", -15.0, 1.2]],
	"pop": [[0.1, "brolly_swing", -14.0, 1.15], [0.45, "brolly_open", -5.0, 1.0], [0.55, "splash", -13.0, 1.1], [0.95, "ding", -8.0, 1.0], [1.5, "brolly_close", -9.0, 1.1]],
	"down": [[0.1, "chair_creak", -13.0, 1.2], [0.3, "boots", -11.0, 1.0]],
	"drop": [[0.3, "brolly_swing", -16.0, 0.9], [0.45, "bucket", -9.0, 1.0]],
}

## 八片伞面。不管往哪边转，第几个转到灯下就读第几句，所以最后读到的总是要害那句。手工断行，一片最多四行。
const BENCH := {
	"terms": [
		[["This umbrella", "is free."], ["本伞免费。"], ["Ce parapluie", "est gratuit."]],
		[["So is", "the handle."], ["伞柄也免费。"], ["Le manche", "aussi."]],
		[["For use in", "rain only."], ["仅限雨天使用。"], ["À n'utiliser que", "sous la pluie."]],
		[["Do not get", "it wet."], ["请勿淋湿。"], ["Ne pas", "mouiller."]],
		[["Two people", "count as two", "umbrellas."], ["两人合撑，", "算两把。"], ["À deux dessous,", "cela compte", "pour deux."]],
		[["Rain landing", "on it belongs", "to us."], ["落在伞上的雨", "归本公司。"], ["La pluie tombée", "dessus est", "à nous."]],
		[["By opening it,", "you agree to", "the above."], ["撑开本伞，", "即视为同意。"], ["L'ouvrir,", "c'est accepter", "ce qui précède."]],
		[["Umbrella: free.", "Staying dry", "under it: billed", "by the hour."], ["伞免费。", "伞下的干燥", "按小时计。"], ["Parapluie gratuit.", "Être au sec :", "facturé", "à l'heure."]],
	],
	"rate": 12, "owed": 2592, "clock": 9,                       # 一格十二块；坐下时已经撑了九天，9 × 24 × 12；下一格从几点印起
	"unit": ["12", "12 元", "12"],
}

const STEPS := [
	["say", "client", ["They were handing out free umbrellas on the corner nine days ago. I took one.", "九天前，街口免费发伞。我领了一把。", "Il y a neuf jours, on distribuait des parapluies gratuits au coin de la rue. J'en ai pris un."]],
	["say", "client", ["Hear that meter on the shaft? Each ding costs me 12. I'm up to almost 2,600.", "听，伞杆上这块表一叮，我就多欠12块。快两千六了。", "Le compteur sur le manche, vous l'entendez ? Chaque ding me coûte 12. J'en suis à presque 2 600."]],
	["say", "self", ["Did you ask what they're charging you for?", "你没问问他们收的什么钱？", "Vous leur avez demandé ce qu'ils vous facturaient ?"], [10, 4]],
	["say", "client", ["I did. He pointed up. I thought he meant the sky. Look under here.", "问了。他往上一指，我还以为他指的是天。您看这伞里头。", "Si. Il a pointé le doigt en l'air. J'ai cru qu'il me montrait le ciel. Regardez sous la toile."]],
	["act", "offer"],
	["bench"],
	["hush", 1.6],
	["say", "client", ["It's stopped.", "它不响了。", "Il ne sonne plus."], "still"],
	["hush", 0.9],
	["say", "client", ["So how do I get home?", "那我怎么回家？", "Et je rentre comment, moi ?"]],
	["ask", [
		[["Under the umbrella.", "撑伞回去。", "Sous le parapluie."], ["act", "pop"]],
		[["Wait for the rain to stop.", "等雨停。", "Attendez que ça s'arrête."], ["say", ["Has it ever stopped on this street?", "这条街的雨停过吗？", "Elle s'est déjà arrêtée, dans cette rue ?"], "gaze"]],
		[["In the rain.", "淋着回去。", "Sous la pluie."], ["end"]],
	]],
	["say", "client", ["Do they charge for getting wet?", "淋雨要钱吗？", "Et se mouiller, c'est payant ?"]],
	["say", "self", ["Not yet.", "暂时不要。", "Pas encore."], [24, 2]],
	["pay"],
	["act", "down"],
	["walk", "out_a"],
	["act", "drop"],
	["say", "client", ["You can have the umbrella. It's free.", "伞送你了，免费的。", "Je vous laisse le parapluie. C'est gratuit."]],
	["walk", "out_b"],
	["pass"],
]
