extends RefCounted
## 每行依次为中、英、法。@ 是玩家说的话。菜单内只放短选项，价钱留在上一句。
const BUTTON := {
	"bowl":["缺只碗","A bowl","Un bol"],
	"hint":["门槛","Step","Seuil"],
	"errand":["帮个忙","A favor","Un service"],
	"remind":["碎陶片","Scraps","Tessons"],
	"threshold":["修门槛","Fix step","Réparer"],
	"thanks":["那天的事","That day","Ce jour"],
	"door":["新门槛","New step","Le seuil"],
	"packing":["配衬垫","Padding","Garniture"],
	"packed":["问衬垫","My pad","Mon colis"],
	"consign":["寄售陶器","Ship pots","Expédier"],
	"transit":["查货单","Track","Suivi"],
	"collect":["领货款","Collect","Encaisser"],
	"accept":["接下了","I'll do it","D’accord"],
	"quiet":["我自己修","Just me","Moi seul"],
	"signed":["满姨托的","Aunt Man","Tante Man"],
	"pack":["做一个","Buy one","En faire"],
	"send":["交货寄出","Ship it","Envoyer"],
	"claim":["收下货款","Take pay","Prendre"],
	"back":["再想想","Go back","Retour"],
}
const LINES := {
	"bowl":[
		["昨晚那位客人把碗也吃了。","Last night a customer ate the bowl too.","Hier soir, un client a mangé son bol."],
		["@他哪颗星来的？","@What planet was he from?","@Il venait de quelle planète ?"],
		["隔壁街。说我这面跟碗一个口感。","Two doors down. Says he couldn't tell it from the noodles.","De la rue voisine. Même texture que mes nouilles, il paraît."],
		["去对门买只陶碗。点面时从大衣递给我，今天我出 {bowl} 元。","Buy a bowl at either pottery. Sell it from your coat here for {bowl} today.","Achète un bol chez une potière. Vends-le depuis ton manteau ici pour {bowl} aujourd’hui."],
	],
	"bowl_price":[["今天急收一只。交给我能拿 {bowl} 元。","Need one bowl today. I'll pay {bowl}.","Un bol pour {bowl} aujourd’hui."]],
	"bowl_confirm":[["卖一只陶碗给蒸姨，收 {bowl} 元？","Sell one bowl for {bowl}?","Vendre un bol pour {bowl} ?"]],
	"bowl_sold":[["这回给他上铁勺。  +{bowl} 元","He gets an iron spoon.  +{bowl}","Cuillère en fer pour lui. +{bowl}"]],
	"hint":[["门口那块砖又松了。","That doorstep is loose again.","Le seuil bouge encore."],["别让对门听见。她一天得从这儿路过八回。","Don't tell Man. She walks past eight times a day.","Pas un mot à Man. Elle passe huit fois par jour."]],
	"errand":[
		["缸婆每天跨门槛，左脚先过去。","Granny always steps over the sill with her left foot first.","Mamie passe toujours le pied gauche en premier."],
		["今天换右脚了。","Today she led with her right.","Aujourd’hui, c’était le droit."],
		["@你不是一直低头拉坯吗？","@Aren't you always looking down at your wheel?","@Tu ne quittes jamais ton tour des yeux, si ?"],
		["低着头才看得见脚。","How else would I see her feet?","C’est comme ça que je vois ses pieds."],
		["去焦叔或缸婆那儿买两把碎陶片，替她垫平门槛。工钱 {pay} 元，别提我。","Buy two lots of scraps from the tinker or Granny. Level her step for {pay}. Don't mention me.","Achète deux lots de tessons chez le bricoleur ou Mamie. Cale son seuil pour {pay}. Ne parle pas de moi."],
	],
	"accepted":[["陶片带给缸婆。要是她问谁叫你来的……","Take the scraps to Granny. If she asks who sent you…","Porte les tessons à Mamie. Si elle demande qui t’envoie…"],["你就说这条街见不得不平的事。","Say this street won't stand for anything crooked.","Dis que cette rue ne tolère rien de travers."]],
	"remind":[["找焦叔买两把碎陶片，去缸婆那儿修门槛。","Two lots of scraps from the tinker. Fix Granny's step.","Deux lots de tessons chez le bricoleur. Cale le seuil de Mamie."]],
	"threshold":[
		["先别动。我拿这砖当门铃呢。","Leave it. That brick is my doorbell.","Doucement. Cette brique me sert de sonnette."],
		["@她走过来，你就听得见？","@So you can hear her come over?","@Pour l’entendre approcher ?"],
		["……你拿谁的钱替我修？","…Who's paying you to fix it?","…Qui te paie pour ça ?"],
		["@说是我，满姨以后帮我包货。说实话，缸婆能给寄售的陶器落款，多卖 {bonus} 元。","@Keep it quiet for free wrapping, or name her for Granny's mark, worth {bonus} extra per shipment.","@Garder le secret pour l’emballage offert, ou dire la vérité pour la signature de Mamie, +{bonus} par envoi."],
		["@用两把碎陶片，收 {pay} 元。我要怎么答？","@Two lots of scraps. Pay {pay}. What do I say?","@Deux lots de tessons. Gain {pay}. Que répondre ?"],
	],
	"quiet":[["你自己？那你回去告诉你自己，明早过来吃饭。","Just you? Tell yourself to come to breakfast tomorrow.","Toi seul ? Alors dis-toi de venir déjeuner demain."],["@收到 {pay} 元。满姨以后替我包货，寄售不用带布了。","@Earned {pay}. Man will wrap my shipments for free.","@Reçu {pay}. Man emballera mes envois gratuitement."]],
	"signed":[["我就知道。她小时候撒谎也是先给人钱。","I knew it. Even as a child she paid someone else to lie.","Je le savais. Déjà petite, elle payait les autres pour mentir."],["拿来，我给你刻个底款。总站认这个。","I'll sign the base. They know my mark at the terminal.","Je signe le fond. Au terminal, on connaît ma marque."],["@收到 {pay} 元。以后每件寄售的陶器多卖 {bonus} 元。","@Earned {pay}. Signed pottery pays {bonus} extra per shipment.","@Reçu {pay}. La signature rapporte {bonus} de plus par envoi."]],
	"thanks_quiet":[["她今早来我店里，一脚把我的门槛踩松了。","She loosened my step this morning with one kick.","Elle a descellé mon seuil ce matin d’un coup de pied."],["说这样我也知道她什么时候来。","Says now I'll hear her coming too.","Comme ça, moi aussi je l’entendrai venir."]],
	"thanks_signed":[["她给我送了只碗。底下刻了个满字。","She sent a bowl with my name on the base.","Elle m’a offert un bol avec mon nom gravé dessous."],["就这么个字，她刻了一下午。","One little word. Took her all afternoon.","Un seul mot. Elle y a passé l’après-midi."]],
	"door":[["修得挺平。她走过的时候，得自己学一声砖响。","It's level. Now she has to make the clunk herself.","Bien plat. Maintenant, elle imite le bruit de la brique."]],
	"packing":[["运罐子？我把碎陶片磨成粉，塞进旧袖子。","Shipping pots? I fill old sleeves with crushed pottery.","Tu expédies des pots ? Je bourre de vieilles manches de terre cuite pilée."],["@碎罐子保护好罐子？","@Broken pots protect whole ones?","@Des pots cassés pour protéger les autres ?"],["也算有个好下场。两把碎陶片加 {case_fee} 元，抵一次寄售的布。","A decent afterlife. Two lots of scraps and {case_fee} replace the cloth for one shipment.","Une belle fin. Deux lots de tessons et {case_fee} remplacent le tissu pour un envoi."]],
	"pack":[["衬垫送到折跃站了。下次寄货不用带布。","Your padding is at the gate. No cloth needed next time.","La garniture est au guichet. Pas de tissu au prochain envoi."]],
	"packed":[["已经寄存在折跃站。你再拿一个，罐子放哪儿？","It's at the gate. With two pads, where would the pot go?","Elle est au guichet. Avec deux garnitures, où mettrais-tu le pot ?"]],
}
const WRAP := {
	"cloth":["另交一块布","one cloth","un tissu"],
	"free":["满姨包好","free wrapping","emballage offert"],
	"case":["用掉衬垫","use padding","avec garniture"],
}
const CARGO := {
	"first":[["总站古董店在收陶器。昨天烧的也收。","The terminal antique shop buys pottery. Yesterday's batch will do.","L’antiquaire du terminal achète même les pots cuits hier."],["@昨天的也叫古董？","@Antiques from yesterday?","@Des antiquités d’hier ?"],["他们按出土日期算。泥是几百万年前的。","They date the clay. Millions of years old.","Ils datent l’argile. Des millions d’années."]],
	"jar":[["这趟收一只陶罐，陶瓦镇两家都行。","One jar this trip. Either potter will do.","Une jarre cette fois. Les deux potières font l’affaire."]],
	"clay_bowl":[["上回那罐子卖了。这趟要一只陶碗。","The jar sold. This time they want a bowl.","La jarre est vendue. Cette fois ils veulent un bol."]],
	"cloth":[["再带一块布包好。满姨和焦叔都有，焦叔也能配衬垫。","Bring cloth from Man or the tinker. He also makes padding.","Prends du tissu chez Man ou le bricoleur. Il fait aussi des garnitures."]],
	"free":[["满姨已经包好了。她说布头多得是。","Man wraps it for free. Says she has scraps to spare.","Man offre l’emballage. Elle a des chutes à revendre."]],
	"case":[["焦叔寄存的衬垫正好用上。","We'll use the padding you ordered.","On utilisera ta garniture."]],
	"stamp":[["缸婆落了款。总站肯多出 {bonus} 元。","Granny's mark adds {bonus} to the price.","La signature de Mamie ajoute {bonus} au prix."]],
	"lost":[["今天她正护着包，不肯帮忙。明早再问，或者照原价寄。","She's guarding her bag. Wait until morning or ship at the regular rate.","Elle surveille son sac. Attends demain ou envoie au tarif normal."]],
	"consign":[["{ware}一件，{wrap}。运费 {fee} 元，明早领 {amount} 元。寄吗？","{ware}, {wrap}. Pay {fee} now, get {amount} tomorrow. Ship?","{ware}, {wrap}. Frais {fee}, gain demain {amount}. Envoyer ?"]],
	"send":[["货走了。睡一晚，再来领 {amount} 元。","Sent. Sleep a night and come back for {amount}.","Envoi parti. Reviens après une nuit pour toucher {amount}."]],
	"transit":[["别盯着机器。它一紧张就把货发回来。明早领 {amount} 元。","Don't stare. It gets nervous and sends things back. Collect {amount} tomorrow.","Ne la fixe pas. Nerveuse, elle renvoie tout. Reviens demain pour tes {amount}."]],
	"collect":[["古董店签收了。货款 {amount} 元，现在结清？","The antique shop signed for it. Collect {amount} now?","L’antiquaire a signé. Encaisser {amount} maintenant ?"]],
	"claim":[["{amount} 元，数数。","{amount}. Count it.","{amount}. Vérifie."],["@他们挂了多少钱？","@What price did they put on it?","@Et leur prix de vente ?"],["{retail} 元。另外收一笔文物保护费。","{retail}. Plus a heritage preservation fee.","{retail}. Plus les frais de conservation du patrimoine."]],
}
const ERROR := {
	"guard":["她今天一直护着包。明早再来帮忙吧。","She's watching her bag. Come back tomorrow.","Elle surveille son sac. Reviens demain."],
	"later":["这单变了。咱们重新谈。","The terms changed. Let's start over.","L’offre a changé. On reprend."],
	"till":["满姨今天没那么多现钱。明早再来。","Man's till is short. Try tomorrow.","La caisse de Man est vide. Reviens demain."],
	"scraps":["要两把自己的碎陶片。缸婆和焦叔都卖。","Bring two lots of your own scraps. Granny and the tinker sell them.","Il faut deux lots de tessons à toi. Mamie et le bricoleur en vendent."],
	"money":["手上的现钱还不够。","Not enough cash.","Pas assez d’argent."],
	"jar":["得有只来路清楚的陶罐。礼物也不能寄。","Bring a jar. No gifts or stolen goods.","Il faut une jarre. Ni cadeau ni vol."],
	"clay_bowl":["得有只来路清楚的陶碗。礼物也不能寄。","Bring a bowl. No gifts or stolen goods.","Il faut un bol. Ni cadeau ni vol."],
	"cloth":["还差一块自己的布。或者找焦叔做衬垫。","Bring your own cloth or order padding from the tinker.","Apporte ton tissu ou commande une garniture."],
	"bag_full":["大衣装不下。这笔没动。","Coat full. No deal.","Manteau plein. Rien de changé."],
}

static func lines(key: String, lang: int, params: Dictionary) -> Array:
	var rows: Array = LINES[key] if LINES.has(key) else CARGO[key]
	var result := []
	for row in rows:
		var line: String = row[lang].format(params)
		if line.begins_with("@"): line = "主角　"+line.substr(1)
		result.append(line)
	return result
