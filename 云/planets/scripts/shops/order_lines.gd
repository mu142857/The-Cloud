extends RefCounted
## 每行依次为中、英、法。@ 是玩家说的话。菜单内只放短选项，价钱留在上一句。
# 中文沿用场景中居民的名字。
const SPEAKERS := {
	"gangpo":["Granny Vat","Mamie Jarre"], "manyi":["Auntie Man","Tante Man"],
	"zhengyi":["Auntie Steam","Tante Vapeur"], "kit":["Uncle Jiao","Oncle Jiao"],
	"bet":["Uncle Tuo","Oncle Tuo"], "catch":["Douzi","Douzi"], "gate":["Agent","Agent"]
}
const BUTTON := {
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
	# 12-30 陶瓦镇。两家隔着面馆，只有听完一家当面说的话，才会到另一家传话。
	"meet_gangpo":[
		["年轻人，头一回来吧？那你可来对地方了！","First time here, youngster? You came to the right potter!","Première visite, mon petit ? Tu as frappé à la bonne porte !"],
		["我缸婆烧的罐子，摔地上，先看砖裂没裂！","Drop one of Granny Vat’s jars, check the floor for cracks first!","Si tu lâches une jarre de Mamie Jarre, regarde d’abord si le sol est fendu !"],
		["面馆东边开拉坯铺的满姨，逢人就夸她的罐子轻。","Auntie Man runs the pottery east of the noodle shop. Brags about her light jars.","À l’est du resto, Tante Man vante la légèreté de ses jarres."],
		["少用一半泥，我还能让罐子飞呢！","Give me half the clay and I’ll make mine fly!","Avec moitié moins d’argile, moi, je les fais voler !"]],
	"meet_manyi":[
		["来，伸一根指头，勾住罐耳。提提看。","Here, hook one finger through the handle. Lift.","Passe un doigt dans l’anse. Soulève un peu."],
		["@这么轻？","@It’s so light!","@C’est si léger !"],
		["嫌轻？面馆西边有家百缸铺，你去找缸婆。","Too light? Try Granny Vat at Hundred Vats, west of the noodle shop.","Trop léger ? Va voir Mamie Jarre aux Cent Jarres, à l’ouest du resto de nouilles."],
		["她家的罐子，空着就得两只手提。","Takes both hands to lift one of hers empty.","Il faut les deux mains pour soulever ses jarres à vide."],
		["@那打满了水呢？","@What about when it’s full of water?","@Et une fois la jarre pleine d’eau ?"],
		["要不，我替你问问井边还有没有空房？","Shall I see if there’s a room to rent by the well?","Tu veux que je te cherche une chambre à louer près du puits ?"]],
	"reply_gangpo":[
		["年轻人，买只罐子，撸什么袖子呀？","Rolling up your sleeves just to buy a jar, youngster?","Tu retrousses tes manches pour acheter une jarre ?"],
		["@满姨说，您家的空罐子都得两只手提。","@Auntie Man says it takes two hands to lift yours empty.","@Tante Man dit qu’il faut deux mains pour les soulever, même vides."],
		["好哇！她怎么不说，去年刮大风，谁家的罐子满街跑？","Oh, did she tell you whose jars rolled down the street in last year’s gale?","Ah oui ? Elle t’a dit de qui étaient les jarres qui dévalaient la rue par grand vent ?"],
		["我追了三条街！","I chased them for three blocks!","J’ai couru trois rues pour les rattraper !"]],
	"reply_manyi":[
		["怎么，想掂掂我家的罐子？","Want to feel how light mine are?","Tu veux soupeser une de mes jarres ?"],
		["@缸婆说，您少用了一半泥。","@Granny Vat says you skimp on clay. Half as much, she said.","@Mamie Jarre dit que vous économisez la moitié de l’argile."],
		["是呀。论厚道，谁比得上缸婆？","True. Nobody’s as generous as Granny Vat.","C’est vrai. Qui est plus généreuse que Mamie Jarre ?"],
		["她怕你拎个空罐子回去，先替你装了半罐泥。","She can’t bear to send you home with an empty jar. So she fills it halfway with clay.","Elle n’oserait pas te vendre une jarre vide. Alors elle la remplit à moitié d’argile."]],
	"again_gangpo":[["挑罐子尽管上手！那排刻了字的，手给我收回去。","Pick up any jar you like! Hands off the ones with writing.","Touche à tout ! Sauf aux jarres gravées. Bas les pattes !"]],
	"again_manyi":[["又来啦。把袖子挽一挽，别沾了泥。","Back again? Roll up your sleeves. The clay sticks.","Te revoilà. Remonte tes manches, l’argile colle."]],
	"price_gangpo":[["拿我的罐子比比！{price} 元，多给一分我都扔回去！","Try mine! {price}. Give me one more cent and I’ll throw it back!","Essaie la mienne ! {price}. Un sou de plus et je te le jette à la figure !"]],
	"price_manyi":[["我这儿一只 {price} 元。你自己就能搬走。","Mine are {price} each. No need to hire a porter.","Les miennes sont à {price}. Pas besoin de payer un porteur."]],
	"heard_gangpo":[
		["@哎哟，这罐子里装了什么？这么沉！","@Oof! What’s in this jar? It weighs a ton!","@Ouh là ! Qu’est-ce qu’il y a là-dedans ? Ça pèse une tonne !"],
		["空的！底儿厚，搁地上稳当！","Nothing! Good thick base. Won’t tip over!","Rien ! Avec un fond pareil, elle ne bascule pas !"],
		["上回我跟我家老头吵架，他说要把这罐子摔了。","Last time we had a row, my old man swore he’d smash it.","La dernière fois qu’on s’est disputés, mon vieux a juré de la casser."],
		["@真摔了？","@Did he?","@Il l’a fait ?"],
		["他憋得满脸通红，冲我嚷嚷……","He went red in the face trying to lift it. Then he yelled…","Il est devenu tout rouge à force de tirer dessus. Et il m’a crié…"],
		["“你倒是搭把手啊！”","“Well, give me a hand!”","« Tu pourrais m’aider, quand même ! »"]],
	"heard_manyi":[
		["来，看看我脚边这只罐子。瞧见这道细缝没？","See the jar by my feet? Notice the fine crack?","Regarde la jarre à mes pieds. Tu vois cette fêlure ?"],
		["@您也卖裂罐子？","@You sell cracked jars?","@Vous vendez des jarres fêlées ?"],
		["不卖。面馆西边的缸婆，上个月烧裂了一整窑。","No. Granny Vat, west of the noodle shop, lost a whole kilnful last month.","Non. Mamie Jarre, à l’ouest du resto, a raté toute une fournée le mois dernier."],
		["我全买下来了。","I bought the lot.","J’ai tout acheté."],
		["@您买这么多裂罐子干什么？","@What do you need all those cracked jars for?","@Qu’allez-vous faire de toutes ces jarres fêlées ?"],
		["……这只不卖。你到底挑不挑罐子？","…This one stays here. Are you buying?","…Celle-ci reste ici. Tu en achètes une ?"]],
	"second_gangpo":[
		["@这排罐底怎么都刻了个满字？","@Why do these all say Man on the bottom?","@Pourquoi ces jarres portent toutes le nom de Man ?"],
		["拉坯铺的满姨刻的。那时候她才这么高。","Auntie Man from the pottery carved those. She was this tall.","C’est Tante Man, la potière. Elle était haute comme ça."],
		["头一天跟我学徒，一个字刻了一下午。","Her first day as my apprentice. Took her all afternoon to carve her name.","Son premier jour d’apprentissage chez moi. Tout un après-midi pour graver son nom."],
		["@这只多少钱？","@How much for this one?","@Combien pour celle-ci ?"],
		["这排不卖。你把手松开。","That row’s not for sale. Let go.","Cette rangée n’est pas à vendre. Lâche ça."]],
	"second_manyi":[
		["手往里收一点。对，缸婆当年就这么教我拉坯。","Tuck your hand in a little. Yes. That’s how Granny Vat taught me.","Rentre un peu la main. Voilà. Mamie Jarre m’a appris à tourner comme ça."],
		["@她是您师父？那您怎么把铺子开得离她这么近？","@Your teacher? Why open a shop so close to hers?","@Votre maître ? Pourquoi ouvrir si près de chez elle ?"],
		["我在街尾开铺那年，她天天推车给我送泥。","When my shop was down the street, she wheeled clay to me every day.","Quand j’étais au bout de la rue, elle me livrait l’argile en charrette tous les jours."],
		["后来搬到这儿，她膝盖就不疼了。","I moved here. Her knees stopped hurting.","Depuis que je suis ici, elle n’a plus mal aux genoux."]],
	"cracks_gangpo":[
		["@满姨说，她买了您那一窑裂罐。","@Auntie Man said she bought all your cracked jars.","@Tante Man m’a dit qu’elle avait acheté vos jarres fêlées."],
		["她要拿去砸碎铺路。我没同意。","Wanted to smash them up to pave the street. I said no.","Elle voulait les casser pour paver la rue. J’ai dit non."],
		["@后来呢？","@And then?","@Et après ?"],
		["下雨那天，我从家走到她铺子，脚底下一点泥也没有。","It rained. I walked to her shop. Not a speck of mud on my shoes.","Il a plu. Je suis allée chez elle. Pas une trace de boue sous mes chaussures."],
		["……她给我留了两块，垫门槛。","…She saved me two pieces for the doorstep.","…Elle m’en a gardé deux pour caler le seuil."]],
	"cracks_manyi":[
		["@缸婆还留着您刻字的罐子。","@Granny Vat still has the jars you carved.","@Mamie Jarre a gardé les jarres que vous avez gravées."],
		["她是不是说我一个满字刻了一下午？","Did she say it took me all afternoon to carve my name?","Elle t’a dit que j’avais mis tout l’après-midi à graver mon nom ?"],
		["@嗯。","@Yes.","@Oui."],
		["我早就刻完了。","I’d finished ages before.","J’avais fini depuis longtemps."],
		["她把手搁在我手上。我一说刻完，她就得走了。","Her hand was over mine. If I said I was done, she’d leave.","Sa main était posée sur la mienne. Si je disais que j’avais fini, elle partirait."]],
	"meet_zhengyi":[
		["来，坐灶边上。吃面吧？吃碗吗？","Sit by the stove. Noodles? Will you eat the bowl too?","Assieds-toi près du feu. Des nouilles ? Tu manges le bol aussi ?"],
		["@您是问我吃几碗？","@You mean how many bowls?","@Vous voulez dire combien de bols ?"],
		["我问你吃不吃碗。昨晚那位，喝完汤就把碗给啃了。","I mean the bowl. Last night a fellow drank his soup, then ate the bowl.","Je parle du bol. Hier soir, un client a bu son bouillon et croqué le bol."]],
	"ask_zhengyi":[["左右两家陶器铺都卖碗。帮姨捎一只？姨给你 {bowl} 元。","Both potters next door sell bowls. Bring me one? I’ll pay {bowl}.","Les deux potières à côté vendent des bols. Tu m’en rapportes un pour {bowl} ?"]],
	"offer_zhengyi":[["你口袋里那只陶碗，{bowl} 元卖给姨，成吗？","That bowl in your pocket… would you sell it to me for {bowl}?","Ton bol, là dans ta poche… tu me le vends pour {bowl} ?"]],
	"again_zhengyi":[["快坐，水刚开。想吃什么？","Sit down, the water’s boiling. What’ll you have?","Assieds-toi, l’eau bout. Tu veux quoi ?"]],
	"second_zhengyi":[
		["你捎来的那只碗，我给夜里赶路的人留着。","I’m saving that bowl you brought for anyone who comes by late.","Je garde ton bol pour les voyageurs qui arrivent tard."],
		["@要是没人来呢？","@What if nobody comes?","@Et si personne ne vient ?"],
		["那就轮到姨吃夜宵啦。","Then it’s my turn for a midnight snack.","Alors ce sera mon petit souper."]],
	"meet_catch":[["嘘！陪我解盘残局。你赢了我给钱，别让我娘听见。","Psst! Solve a chess puzzle. I’ll pay you if you win. Don’t tell Mum.","Chut ! Résous une fin de partie. Je te paie si tu gagnes. Pas un mot à maman."]],
	"again_catch":[["嘘。我娘在数罐子，落子轻点。","Shh. Mum’s counting jars. Set the pieces down softly.","Chut. Maman compte les jarres. Pose tes pièces doucement."]],
	"heard_catch":[
		["@这棋子是你磨的？","@Did you make these pieces?","@Tu as taillé ces pièces ?"],
		["嗯。我爹说了，下棋比挣钱要紧。","Yep. Dad says chess matters more than money.","Oui. Papa dit que les échecs comptent plus que l’argent."],
		["@你爹是谁？","@Who’s your dad?","@C’est qui, ton père ?"],
		["你先答应我，不跟他说我在这儿赌钱。","Promise you won’t tell him I’m betting on it.","Promets-moi de ne pas lui dire que je joue de l’argent."]],
	"second_catch":[
		["@你拿什么磨的棋子？","@What did you make them from?","@Tu les as taillées dans quoi ?"],
		["一只罐子。摔成了九十六片。","A jar. Broke into ninety-six pieces.","Une jarre. Cassée en quatre-vingt-seize morceaux."],
		["@你数过？","@You counted?","@Tu as compté ?"],
		["我娘数的。她说只找回来九十五片。","Mum did. She said she only found ninety-five.","Maman, oui. Elle dit en avoir retrouvé quatre-vingt-quinze."],
		["@最后一片呢？","@And the last one?","@Et le dernier ?"],
		["你手里捏着呢。","You’re holding it.","Tu l’as dans la main."]],
	"meet_bet":[["猜陶片正反，敢不敢？有花的算正。输赢各五十。","Call the toss? Pattern up is heads. Fifty either way.","Pile ou face avec un tesson ? Le motif, c’est face. On mise cinquante."]],
	"again_bet":[["这回你挑陶片。我挑朝上的那面。","You pick the shard this time. I’ll pick the side that lands up.","Choisis le tesson. Moi, je choisis le côté qui tombe dessus."]],
	"heard_bet":[
		["@这枚陶片两面一样吗？","@Are both sides the same?","@Les deux côtés sont pareils ?"],
		["当然不一样！","Of course not!","Bien sûr que non !"],
		["@给我看看。","@Let me see.","@Faites voir."],
		["……咱们换一枚。","…Let’s use a different one.","…Changeons de tesson."]],
	"second_bet":[
		["@上次您收起来那枚陶片呢？","@Where’s the shard you put away?","@Et le tesson que vous avez rangé ?"],
		["开面馆的蒸姨拿去垫桌脚了。","Auntie Steam uses it to prop up a table at her noodle shop.","Tante Vapeur cale une table avec, au resto de nouilles."],
		["@她发现您耍赖了？","@Did she catch you cheating?","@Elle vous a vu tricher ?"],
		["没。那张桌子只要垫上它，汤就往我这边洒。","No. But with that shard under it, the soup spills my way.","Non. Mais avec ce tesson dessous, la soupe se renverse de mon côté."]],
	"meet_kit":[["窑边卖杂货，兼补口袋。你先摸摸，袋底还在不在？","Kiln supplies! I mend pockets too. Feel yours. Still got a bottom?","Fournitures pour le four ! Je reprise les poches. La tienne a encore un fond ?"]],
	"again_kit":[["你摸摸口袋，少了什么？我这儿都有。","Check your pockets. What’s missing? I sell it.","Fouille tes poches. Il te manque quoi ? Je l’ai en stock."]],
	"heard_kit":[
		["@您缝的口袋够深吗？","@How deep are your pockets?","@Elles sont profondes, vos poches ?"],
		["上一个客人回来找我，说钱丢了。","My last customer came back. Said he’d lost his money.","Mon dernier client est revenu. Il avait perdu son argent."],
		["@破了？","@A hole?","@Un trou ?"],
		["没。他把胳膊伸到底，钱找着了，还摸出去年丢的钥匙。","No. He found the money at the bottom, along with last year’s lost keys.","Non. Au fond, il a retrouvé son argent et ses clés perdues l’an dernier."]],
	"second_kit":[
		["@这口袋里面怎么还有一只口袋？","@Why is there a pocket inside this pocket?","@Pourquoi une poche dans la poche ?"],
		["放你不想让人摸走的东西。","For things you don’t want stolen.","Pour tes objets de valeur."],
		["@那外面这只呢？","@And the outer one?","@Et celle de dehors ?"],
		["留张纸条。","Leave a note.","Glisse un billet."],
		["@写什么？","@Saying what?","@Avec quoi dessus ?"],
		["窑边杂货，补袋八折。","Kiln Supplies. Twenty percent off pocket repairs.","Bazar du four. Moins vingt pour cent sur les reprises."]],
	"postcard":[
		["森林站还没通。先给您留这个价，不收钱。","The Forest station isn’t open yet. I’ll hold that price. No charge.","La gare de la Forêt est fermée. Je vous garde ce tarif. Rien à payer."],
		["@我看您招牌上写着奥斯卡星际运输……","@Your sign says Oscar Interstellar Transport…","@Sur votre enseigne, je lis Transport interstellaire Oscar…"],
		["@万一你们把我送错星球呢？","@What if you send me to the wrong planet?","@Et si vous m’envoyez sur la mauvaise planète ?"],
		["@有限责任公司，总得赔点吧？","@A limited liability company has to pay something, right?","@Une société à responsabilité limitée doit bien me dédommager ?"],
		["您念反了。我们是责任有限公司。","Read it again. It says Liability Limited.","Relisez. Ici, on limite la responsabilité."],
		["大奥斯卡说，有限的是责任。","Big Oscar says it’s the responsibility that’s limited.","Le Grand Oscar dit que c’est notre responsabilité qui a des limites."],
		["@真有人被送错过？","@Has that ever happened?","@C’est déjà arrivé ?"],
		["有个客人给我寄过一张明信片。","One passenger sent me a postcard.","Un voyageur m’a envoyé une carte postale."],
		["说那地方连条街都没有，问我怎么回来。","Said there wasn’t even a street there. Asked how to get home.","Pas une seule rue, disait-il. Il demandait comment rentrer."],
		["@后来呢？","@What happened?","@Et ensuite ?"],
		["今年又寄来一张。","Another card came this year.","Une autre carte est arrivée cette année."],
		["他当上市长了。","He’s the mayor now.","Il est maire maintenant."]],
	"quote_gate":[["上次给您报的 {price} 元，别跟总部说。","I quoted you {price}. Don’t tell head office.","Je vous ai proposé {price}. Pas un mot au siège."]],
	"meet_gate":[["坐折跃机去森林星？您买往返票，还是干脆办张终身票？","Warp to the Forest Planet? Round trip or a lifetime pass?","Un saut vers la planète Forêt ? Aller-retour ou carte à vie ?"]],
	"again_gate":[["您总算来了。总部又寄来一张缴费单。","At last! Another bill from head office.","Enfin ! Encore une facture du siège."]],
	"heard_gate":[
		["@这台折跃机是您开的？","@Is this your warp machine?","@Ce téléporteur est à vous ?"],
		["奥斯卡星际运输责任有限公司，陶瓦镇加盟店。","Oscar Interstellar Transport, Liability Limited. Pottery Town franchise.","Transport interstellaire Oscar, responsabilité limitée. Franchise de Bourg-Poterie."],
		["本公司不受政府监管。逃犯也尽管放心坐！","No government oversight. Fugitives welcome!","Aucun contrôle de l’État. Fugitifs bienvenus !"],
		["@那这机器坏了，政府也不管？","@So if it breaks, the government won’t help?","@Et en cas de panne, l’État ne fait rien ?"],
		["我这是加盟店，自负盈亏。","I’m a franchisee. Repairs come out of my pocket.","Je suis franchisé. Je paie les réparations."],
		["这台奥斯卡穿越机ZPB-r9015，用几次就坏。","This Oscar ZPB-r9015 breaks down every few trips.","Cet Oscar ZPB-r9015 tombe en panne tous les trois trajets."],
		["镇上一半人连去趟集市的路费都舍不得。","Half this town won’t pay for a ride to market.","La moitié du village économise même le trajet au marché."],
		["总部每月还要收我三千二百元加盟费！","And head office charges me 3,200 a month!","Et le siège me facture 3 200 par mois !"],
		["我问过解约。光解约费就得十二万。","I asked about quitting. That costs 120,000.","Partir ? Résilier coûte 120 000."],
		["……所以，您办张终身票吧？","…So, a lifetime pass?","…Alors, une carte à vie ?"]],
	"second_gate":[
		["@您自己办了终身票吗？","@Do you have a lifetime pass?","@Vous avez une carte à vie ?"],
		["办了。员工福利。","Yes. Staff perk.","Oui. Avantage du personnel."],
		["@哪条线？","@Which route?","@Quelle ligne ?"],
		["柜台到总部。","Counter to head office.","Du guichet au siège."],
		["@那您怎么还没去解约？","@Then why haven’t you gone to cancel?","@Alors pourquoi ne pas aller résilier ?"],
		["接收站就在总部。回来得自己想办法。","The receiver’s at head office. Getting back is up to me.","L’arrivée est au siège. Pour rentrer, je me débrouille."]],
	"bowl_pocket":[["收陶碗一只  {bowl} 元","Buying 1 bowl · {bowl}","Achète 1 bol · {bowl}"]],
	"bowl_price":[["今天急收一只。交给我能拿 {bowl} 元。","Need one bowl today. I'll pay {bowl}.","Un bol pour {bowl} aujourd’hui."]],
	"bowl_confirm":[["卖一只陶碗给蒸姨，收 {bowl} 元？","Sell one bowl for {bowl}?","Vendre un bol pour {bowl} ?"]],
	"bowl_sold":[["这回可不能让他再啃碗了！  +{bowl} 元","No more eating bowls!  +{bowl}","Qu’il ne croque pas ce bol ! +{bowl}"]],
	"hint":[["门口那块砖又松了。","That doorstep is loose again.","Le seuil bouge encore."],["别让满姨听见。她一天得从这儿路过八回。","Don't tell Man. She walks past eight times a day.","Pas un mot à Man. Elle passe huit fois par jour."]],
	"errand":[
		["缸婆每天跨门槛，左脚先过去。","Granny always steps over the sill with her left foot first.","Mamie passe toujours le pied gauche en premier."],
		["今天换右脚了。","Today she led with her right.","Aujourd’hui, c’était le droit."],
		["@你不是一直低头拉坯吗？","@Aren't you always looking down at your wheel?","@Tu ne quittes jamais ton tour des yeux, si ?"],
		["低着头才看得见脚。","How else would I see her feet?","C’est comme ça que je vois ses pieds."],
		["窑边杂货铺的焦叔和缸婆都卖碎陶片。买两把，替缸婆垫平门槛。工钱 {pay} 元，别提我。","Buy two lots of scraps from the tinker or Granny. Level her step for {pay}. Don't mention me.","Achète deux lots de tessons chez le bricoleur ou Mamie. Cale son seuil pour {pay}. Ne parle pas de moi."],
	],
	"accepted":[["陶片带给缸婆。要是她问谁叫你来的……","Take the scraps to Granny. If she asks who sent you…","Porte les tessons à Mamie. Si elle demande qui t’envoie…"],["你就说这条街见不得不平的事。","Say this street won't stand for anything crooked.","Dis que cette rue ne tolère rien de travers."]],
	"remind":[["找焦叔买两把碎陶片，去缸婆那儿修门槛。","Two lots of scraps from the tinker. Fix Granny's step.","Deux lots de tessons chez le bricoleur. Cale le seuil de Mamie."]],
	"threshold":[
		["先别动。我拿这砖当门铃呢。","Leave it. That brick is my doorbell.","Doucement. Cette brique me sert de sonnette."],
		["@满姨走过来，您就听得见？","@So you can hear Auntie Man coming?","@Pour entendre Tante Man arriver ?"],
		["……你拿谁的钱替我修？","…Who's paying you to fix it?","…Qui te paie pour ça ?"],
		["@说是我，满姨以后帮我包货。说实话，缸婆能给寄售的陶器落款，多卖 {bonus} 元。","@Keep it quiet for free wrapping, or name her for Granny's mark, worth {bonus} extra per shipment.","@Garder le secret pour l’emballage offert, ou dire la vérité pour la signature de Mamie, +{bonus} par envoi."],
		["@用两把碎陶片，收 {pay} 元。我要怎么答？","@Two lots of scraps. Pay {pay}. What do I say?","@Deux lots de tessons. Gain {pay}. Que répondre ?"],
	],
	"quiet":[["你自己？那你回去告诉你自己，明早过来吃饭。","Just you? Tell yourself to come to breakfast tomorrow.","Toi seul ? Alors dis-toi de venir déjeuner demain."],["@收到 {pay} 元。满姨以后替我包货，寄售不用带布了。","@Earned {pay}. Man will wrap my shipments for free.","@Reçu {pay}. Man emballera mes envois gratuitement."]],
	"signed":[["我就知道。她小时候撒谎也是先给人钱。","I knew it. Even as a child she paid someone else to lie.","Je le savais. Déjà petite, elle payait les autres pour mentir."],["拿来，我给你刻个底款。总站认这个。","I'll sign the base. They know my mark at the terminal.","Je signe le fond. Au terminal, on connaît ma marque."],["@收到 {pay} 元。以后每件寄售的陶器多卖 {bonus} 元。","@Earned {pay}. Signed pottery pays {bonus} extra per shipment.","@Reçu {pay}. La signature rapporte {bonus} de plus par envoi."]],
	"thanks_quiet":[["缸婆今早来我店里，一脚把我的门槛踩松了。","Granny Vat loosened my step this morning with one kick.","Mamie Jarre a descellé mon seuil ce matin d’un coup de pied."],["说这样我也知道她什么时候来。","Says now I'll hear her coming too.","Comme ça, moi aussi je l’entendrai venir."]],
	"thanks_signed":[["缸婆给我送了只碗。底下刻了个满字。","Granny Vat sent a bowl with my name on the base.","Mamie Jarre m’a offert un bol avec mon nom gravé dessous."],["就这么个字，她刻了一下午。","One little word. Took her all afternoon.","Un seul mot. Elle y a passé l’après-midi."]],
	"door":[["修得挺平。满姨走过的时候，得自己学一声砖响。","It's level. Now Auntie Man has to make the clunk herself.","Bien plat. Maintenant, Tante Man imite le bruit de la brique."]],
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
	"jar":[["这趟收一只陶罐。镇上面馆两边的陶器铺，哪家都行。","One jar. Try either side of the noodle shop.","Une jarre. Il y a une potière de chaque côté du resto de nouilles."]],
	"clay_bowl":[["上回那罐子卖了。这趟要一只陶碗。","The jar sold. This time they want a bowl.","La jarre est vendue. Cette fois ils veulent un bol."]],
	"cloth":[["再带块布。拉坯铺的满姨、窑边卖杂货的焦叔都有。焦叔还做衬垫。","Get cloth from Auntie Man at the wheel or Jiao by the kiln. He makes padding too.","Prends du tissu chez Man au tour ou Jiao près du four. Il fait aussi des garnitures."]],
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
	"bag_full":["口袋装不下。这笔没动。","Pocket full. No deal.","Poche pleine. Rien de changé."],
}

static func lines(key: String, lang: int, params: Dictionary) -> Array:
	var rows: Array = LINES[key] if LINES.has(key) else CARGO[key]
	var result := []
	for row in rows:
		var line: String = row[lang].format(params)
		if line.begins_with("@"): line = "主角　"+line.substr(1)
		result.append(line)
	return result
