"""金融街店铺的数据：谁、站哪、卖什么、偷什么、口袋什么格局、台词。改这里，跑 python3 -B oscar_shops/book.py，
同时写出 data/oscar_mall_shops.json 和 docs/奥斯卡商业城/店铺台词.md。作者改了 md 里的句子，要抄回这里。
一句话 = [中, 英, 法]。钱都是元。口袋坐标和 scripts/steal_game.gd 的 POCKETS 一样（AREA 92,84 296×180，手从 240,254 伸进去）。"""
import json, sys
from pathlib import Path
P = Path(__file__).resolve().parents[2]
T = lambda *a: list(a)
# 东西：名、多重（1～4）、标价、典当行给多少、一句话、响不响（碰到走神条掉几成）
THINGS = {
 "man_jar": dict(name=T("满姨的罐子", "Auntie Man’s Jar", "Jarre de Man"), w=3, tag=3000, pawn=300, once=True, noise=.30, note=T("罐底有个指印。是满姨的。", "There’s a thumbprint on the bottom. It’s Auntie Man’s.", "Une empreinte sous la jarre. C’est celle de Man.")),
 "old_bowl": dict(name=T("「古」陶碗", "“Ancient” Bowl", "Bol « ancien »"), w=2, tag=2000, pawn=200, noise=.18, note=T("碗底还粘着一根面条。", "There’s still a noodle stuck to it.", "Il reste une nouille au fond.")),
 "dug_shard": dict(name=T("出土陶片", "Excavated Shard", "Tesson de fouille"), w=1, tag=400, pawn=40, note=T("在陶瓦镇，路就是拿它铺的。", "In the clay town, they pave roads with these.", "Au village des potiers, on en pave les routes.")),
 "spare_lens": dict(name=T("备用放大镜", "Spare Magnifier", "Loupe de rechange"), w=1, tag=500, pawn=90, note=T("上面全是他自己的鼻印。", "Covered in his own nose prints.", "Couverte de traces de son nez.")),
 "shop_bell": dict(name=T("铜铃", "Copper Bell", "Clochette"), w=2, tag=800, pawn=110, noise=.35, note=T("一偷就响。", "Rings when stolen.", "Elle sonne quand on la vole.")),
 "price_tags": dict(name=T("一叠空价签", "Blank Price Tags", "Étiquettes vierges"), w=1, tag=0, pawn=5, note=T("零已经印好了，前面随便填。", "The zeros are already printed. Just add a number in front.", "Les zéros sont déjà imprimés. Il suffit d’ajouter un chiffre devant.")),
 "top_hat": dict(name=T("压扁的高帽", "Flattened Top Hat", "Haut-de-forme aplati"), w=2, tag=1200, pawn=120, note=T("一拍就弹起来。", "Tap it and it pops up.", "Une tape, et il se redresse.")),
 "hat_pin": dict(name=T("珍珠帽针", "Pearl Hatpin", "Épingle à perle"), w=1, tag=260, pawn=90, note=T("珍珠是真的，针也是真的。小心。", "The pearl is real. So is the pin. Careful.", "La perle est vraie. La pointe aussi. Attention.")),
 "feather": dict(name=T("一根羽毛", "Feather", "Plume"), w=1, tag=180, pawn=50, note=T("别让鹭先生看见。", "Don’t let the heron see it.", "À ne pas montrer au héron.")),
 "ribbon": dict(name=T("一卷绸带", "Roll of Ribbon", "Rouleau de ruban"), w=1, tag=120, pawn=30, note=T("帽子上拆下来的。", "It came off a hat.", "Il vient d’un chapeau.")),
 "tape": dict(name=T("软尺", "Tape Measure", "Mètre ruban"), w=1, tag=60, pawn=10, note=T("只有大号那几格磨花了。", "Only the big numbers are worn.", "Seuls les grands chiffres sont usés.")),
 "deposit": dict(name=T("客人的定金", "A Customer’s Deposit", "Acompte d’un client"), w=1, cash=80, note=T("信封上写着「头太大，加钱」。", "The envelope says: “Large head. Charge extra.”", "Sur l’enveloppe : « Grosse tête. Supplément. »")),
 "gold_watch": dict(name=T("金怀表", "Gold Pocket Watch", "Montre en or"), w=2, tag=1800, pawn=260, note=T("停在开盘的那一刻。", "It stopped the moment trading opened.", "Arrêtée à l’ouverture de la Bourse.")),
 "cigar": dict(name=T("雪茄", "Cigar", "Cigare"), w=1, tag=300, pawn=60, note=T("说好赚了钱才抽。还没抽过。", "He was saving it for a profit. Still unsmoked.", "Pour fêter un gain. Jamais fumé.")),
 "stock": dict(name=T("一张股票", "Share Certificate", "Action"), w=1, tag=5000, pawn=5, note=T("按纸的价钱收。", "Bought at the price of paper.", "Reprise au prix du papier.")),
 "small_change": dict(name=T("一把零钱", "Small Change", "Petite monnaie"), w=1, cash=120, note=T("这才是他真正有的钱。", "This is the only money he actually has.", "C’est tout l’argent qu’il a vraiment.")),
 "full_card": dict(name=T("刷满的会员卡", "Used-Up Member Card", "Carte épuisée"), w=1, tag=9999, pawn=5, note=T("九十九个格子，全打了孔。", "Ninety-nine boxes, all punched.", "Quatre-vingt-dix-neuf cases, toutes poinçonnées.")),
 "hanky": dict(name=T("手帕", "Handkerchief", "Mouchoir"), w=1, tag=90, pawn=15, note=T("湿的。今天收盘以后用过。", "Damp. Used after today’s close.", "Humide. Servi après la clôture.")),
 "sample": dict(name=T("洗澡水（小样）", "Bathwater (Sample)", "Eau du bain (échantillon)"), w=1, tag=100, pawn=0),
 "bathwater": dict(name=T("大奥斯卡洗澡水", "Big Oscar’s Bathwater", "Eau du bain du Grand Oscar"), w=2, tag=9900, pawn=1),
 "member": dict(name=T("会员卡", "Member Card", "Carte de membre"), tag=9999, off=.01, cap=99, times=99)}
R = lambda x, y, w, h: [x, y, w, h]
# at 店主站哪；ask 主角站多近能说话；menu 选项；see 平常几秒看不见一回、一回多久
SHOPS = {
 "antique": dict(name=T("大奥斯卡古董典藏店", "Big Oscar Antiques", "Antiquités du Grand Oscar"), who=T("鼹老板", "Mr. Mole", "M. Taupe"), kind="鼹", at=[832, 1380], face=-1, menu=["talk", "trade", "steal", "leave"], sell=["man_jar", "old_bowl", "dug_shard"],
  hello=T("陶罐，三千。世间仅存一件。", "Clay jar. Three thousand. The only one left in the world.", "Jarre en terre. Trois mille. La seule au monde."),
  talk=[["me", T("这种罐子，陶瓦镇三百一个。", "In the clay town these are three hundred.", "Au village des potiers, c’est trois cents.")], ["who", T("在那边是旧货。到我这儿，是文物。", "Over there it’s old. Over here it’s antique.", "Là-bas, c’est vieux. Ici, c’est ancien.")]],
  sold=T("包好了。您要是拿回来退，它就又是旧货了。", "All wrapped. If you bring it back, it’s just old again.", "C’est emballé. Si vous la rapportez, elle redevient vieille."), poor=T("看看不要钱。看久了要。", "Looking is free. Looking for long isn’t.", "Regarder, c’est gratuit. Longtemps, c’est payant."),
  steal=dict(when=T("他把放大镜贴到眼睛上看罐子", "", ""), every=[7, 11], sec=4.5, blind=T("别说话，我在看年代。", "Quiet. I’m checking its age.", "Chut. Je cherche son âge."), after=T("放大镜在。罐子呢？", "Here’s my magnifier. Where’s the jar?", "La loupe est là. Et la jarre ?"), guard=T("包我抱着呢。再近一步我就喊了。", "I’m holding on to this bag. One more step and I shout.", "Je tiens mon sac. Un pas de plus et je crie."),
   bag="木箱，垫着草", straps=[R(92, 150, 100, 6), R(278, 206, 110, 6)], spots=[[330, 246], [140, 244], [300, 198], [232, 102], [124, 144], [362, 193]], things=["price_tags", "dug_shard", "spare_lens", "shop_bell", "old_bowl", "man_jar"], rule=dict(pull=.85, time=[60, 60, 45]),
   ask=dict(q=T("你看这罐子几岁？", "How old would you say this jar is?", "Quel âge a cette jarre, selon vous ?"), opts=[[T("三千。", "3,000.", "Trois mille."), T("价签上也这么写。", "That’s what the price tag says.", "C’est écrit sur l’étiquette."), .4], [T("上礼拜。", "Last week.", "Une semaine."), T("小点儿声。", "Keep your voice down.", "Parlez moins fort."), .2], [T("看看罐底？", "Look under it?", "Et dessous ?"), T("罐底怎么了？", "What about the bottom?", "Quoi, dessous ?"), -.25]]))),
 "hats": dict(name=T("帽子店", "Hatter", "Chapelier"), who=T("企鹅师傅", "Mr. Penguin", "M. Pingouin"), kind="企鹅", at=[926, 1380], face=1, menu=["talk", "trade", "steal", "leave"], sell=["top_hat", "feather", "ribbon"],
  hello=T("欢迎。您的头多大？", "Welcome. How big is your head?", "Bienvenue. Quel est votre tour de tête ?"),
  talk=[["me", T("我有帽子了。", "I already have a hat.", "J’ai déjà un chapeau.")], ["who", T("那您缺的是头。", "Then what you need is another head.", "Alors il vous manque une tête.")]],
  sold=T("正合适。摘不下来是正常的。", "Perfect fit. It’s normal if it won’t come off.", "Parfait. S’il ne s’enlève plus, c’est normal."), poor=T("那量一量吧。量头免费，说尺寸收费。", "Then let me measure you. Measuring is free. Telling you isn’t.", "Je peux vous mesurer. Mesurer est gratuit. Le résultat, non."),
  steal=dict(when=T("他踩着帽盒量客人的头，自己的帽子滑下来盖住眼睛", "", ""), every=[6, 9], sec=3.6, blind=T("正量着呢……谁把灯关了？", "I’m measuring… Who turned off the lights?", "Je mesure… Qui a éteint ?"), after=T("少了一顶帽子。还好，头没少。", "One hat missing. No heads, at least.", "Il manque un chapeau. Aucune tête, heureusement."), guard=T("帽子我改用绳子系着了。您请回。", "I tie my hat on now. Good day.", "Mon chapeau est attaché, maintenant. Bonne journée."),
   bag="圆帽盒，隔着硬纸板", straps=[R(176, 84, 5, 104), R(290, 84, 5, 104)], spots=[[236, 206], [136, 214], [346, 210], [234, 122], [132, 122], [346, 118]], things=["tape", "ribbon", "deposit", "feather", "hat_pin", "top_hat"], rule=dict(time=[50, 50, 38]),
   ask=dict(q=T("他的头几寸？我看不见。", "What’s his head size? I can’t see.", "Son tour de tête ? Je ne vois rien."), opts=[[T("量不完。", "Off the tape.", "Ça dépasse."), T("那算两顶的钱。", "Then I’ll charge for two hats.", "Alors je facture deux chapeaux."), .4], [T("我也看不见。", "Me neither.", "Moi non plus."), T("你的帽子也滑了？", "Did yours slip too?", "Le vôtre a glissé aussi ?"), .25], [T("把帽子抬抬。", "Lift your hat.", "Levez-le."), T("哦！亮了。", "Oh! There’s the light.", "Oh ! La lumière."), -.35]]))),
 "club": dict(name=T("俱乐部", "Club", "Cercle privé"), who=T("长颈鹿先生", "Mr. Giraffe", "M. Girafe"), kind="长颈", at=[1808, 1380], face=-1, menu=["talk", "steal", "leave"], sell=[],
  hello=T("涨了！你看见没有？涨了！", "It’s up! Did you see that? It’s up!", "Ça monte ! Vous avez vu ? Ça monte !"),
  talk=[["me", T("什么涨了？", "What’s up?", "Qu’est-ce qui monte ?")], ["who", T("不知道。反正我买的那个没涨。", "No idea. Not the one I bought.", "Aucune idée. Pas ce que j’ai acheté.")]],
  steal=dict(when=T("他抬头看门上的行情牌", "", ""), every=[5, 8], sec=5.0, blind=T("嘘，牌子又翻了。", "Shh. The board’s changing.", "Chut. Le tableau change."), after=T("又跌了？怎么连口袋都轻了。", "Down again? Even my pocket feels lighter.", "Encore en baisse ? Même ma poche est plus légère."), guard=T("今天不看牌子了。看口袋。", "No board today. I’m watching my pocket.", "Aujourd’hui, je surveille ma poche."),
   bag="大衣里袋，缎子衬里，很深", straps=[R(92, 196, 90, 5), R(298, 196, 90, 5), R(256, 150, 56, 5)], spots=[[232, 186], [140, 230], [338, 230], [130, 150], [352, 150], [261, 120]], things=["hanky", "full_card", "small_change", "cigar", "stock", "gold_watch"], rule=dict(time=[55, 55, 40], hand=dict(first=14, gap=11, sec=2.5, inspect="stock")),
   ask=dict(q=T("那是六还是九？", "Is that a six or a nine?", "C’est un six ou un neuf ?"), opts=[[T("九。", "Nine.", "Un neuf."), T("那我发财了！", "Then I’m rich!", "Alors je suis riche !"), .4], [T("六。", "Six.", "Un six."), T("那更该买了。", "Then it’s time to buy more.", "Alors il faut racheter."), .35], [T("你口袋开了。", "Pocket’s open.", "Votre poche."), T("我口袋怎么了？", "What about my pocket?", "Quoi, ma poche ?"), -.35]]))),
 "pawn": dict(name=T("典当行", "Pawnbroker", "Prêteur sur gages"), who=T("猫头鹰先生", "Mr. Owl", "M. Hibou"), kind="鸮", at=[1594, 1590], face=-1, menu=["talk", "sell", "leave"], sell=[],
  hello=T("东西放下。哪来的不用说。", "Put it down. No need to say where it’s from.", "Posez ça là. Ne dites pas d’où ça vient."),
  talk=[["me", T("真不问？", "You really won’t ask?", "Vous ne demandez vraiment pas ?")], ["who", T("我的头能转到后面去。那边什么也看不见。", "My head turns all the way round. I can’t see a thing back there.", "Ma tête fait un tour complet. Derrière, je ne vois rien.")]],
  offer=T("标价我不看。{pawn}。", "I don’t read price tags. {pawn}.", "Je ne lis pas les étiquettes. {pawn}."), sold=T("我可没问过这东西哪来的。", "I never asked where this came from.", "Moi, je n’ai jamais demandé d’où ça venait."), empty=T("空着手来？那您是来当自己的？", "Empty-handed? Pawning yourself, then?", "Les mains vides ? Vous venez vous mettre en gage ?"), robe=T("律师袍不收。上一个卖袍子的，把我告了。", "No lawyers’ gowns. The last one who sold me his sued me.", "Pas de robe d’avocat. Le dernier m’a fait un procès.")),
 "soap": dict(name=T("大奥斯卡洗澡水", "Big Oscar’s Bathwater", "L’eau du bain du Grand Oscar"), who=T("河马太太", "Mrs. Hippo", "Mme Hippo"), kind="河马", at=[4152, 1350], face=-1, menu=["talk", "trade", "leave"], sell=["sample", "bathwater"],
  hello=T("今早刚泡过，还热着。整瓶九千九，小样一百。", "Fresh this morning, still warm. 9,900 a bottle, 100 for a sample.", "Du bain de ce matin, encore tiède. 9 900 la bouteille, 100 l’échantillon."),
  talk=[["me", T("真有人买？", "People buy this?", "Il y a des gens qui achètent ça ?")], ["who", T("有位客人买了九十九瓶。现在他自己没地方洗澡了。", "One customer bought ninety-nine. Now he has nowhere to bathe.", "Un client en a pris quatre-vingt-dix-neuf. Il n’a plus de place pour se laver.")]],
  sold=T("趁热喝。", "Drink it while it’s warm.", "Buvez pendant que c’est tiède."), drink=T("喝起来像自来水，感觉买到假货了。", "Tastes like tap water. I think I bought a fake.", "On dirait de l’eau du robinet. Je crois que c’est un faux."), poor=T("钱不够？那闻一下吧。闻完请排队。", "Not enough? Have a sniff, then. Back of the line after.", "Pas assez ? Alors sentez. Ensuite, au bout de la file.")),
 "member": dict(name=T("会员柜台", "Members’ Desk", "Guichet des membres"), who=T("蛤蟆经理", "Mr. Toad", "M. Crapaud"), kind="蛤蟆2", at=[4452, 1450], face=1, menu=["talk", "trade", "leave"], sell=["member"],
  hello=T("会员卡，9,999。买什么都打九十九折。", "Membership, 9,999. One percent off everything.", "La carte, 9 999. Un pour cent de remise sur tout."),
  talk=[["me", T("那要花多少才能回本？", "How much do I have to spend to break even?", "Il faut dépenser combien pour la rentabiliser ?")], ["who", T("这个问题，会员才能问。", "That question is for members only.", "Cette question est réservée aux membres.")]],
  sold=T("恭喜您。卡套另外收费。", "Congratulations. The card sleeve is extra.", "Félicitations. L’étui est en supplément."), poor=T("您先存着。涨价了我通知您。", "Keep saving. I’ll tell you when the price goes up.", "Économisez. Je vous préviendrai quand le prix montera.")),
 "canteen": dict(name=T("员工食堂", "Staff Canteen", "Cantine du personnel"), who=T("河马大厨", "The Cook", "Le chef"), kind="画在店里的", at=[3392, 1590], face=1, menu=["talk", "work", "leave"], sell=[], job="canteen",
  hello=T("缺个打菜的。一人一块肉，多了抖回去。", "I need a server. One piece of meat each. Shake off the rest.", "Il me faut un serveur. Un morceau chacun. Le reste, dans la marmite."),
  talk=[["me", T("一块够吃吗？", "Is one piece enough?", "Un morceau, ça suffit ?")], ["who", T("不够。所以他们明天还得来上班。", "No. That’s why they come back to work tomorrow.", "Non. C’est pour ça qu’ils reviennent travailler demain.")]], shut=T("今天人手够了。汤不够。", "I’ve got enough hands today. Not enough soup.", "J’ai assez de bras aujourd’hui. Pas assez de soupe.")),
 "shoes": dict(name=T("擦鞋", "Shoeshine", "Cireur de chaussures"), who=T("蜗牛师傅", "Mr. Snail", "M. Escargot"), kind="蜗牛", at=[1686, 1590], face=-1, menu=["talk", "work", "leave"], sell=[], job="shoes",
  hello=T("缺个帮手。我爬得慢，客人等不及。", "I need a hand. I’m slow, and they won’t wait.", "Il me faut un coup de main. Je suis lent, et ils n’attendent pas."),
  talk=[["me", T("生意好吗？", "How’s business?", "Les affaires marchent ?")], ["who", T("好。我从左脚爬到右脚，左脚又脏了。", "Great. By the time I reach the right shoe, the left one’s dirty again.", "Très bien. Le temps que j’arrive au pied droit, le gauche est de nouveau sale.")]], shut=T("鞋油干了。明天来。", "The polish dried up. Come back tomorrow.", "Le cirage a séché. Revenez demain.")),
 "auction": dict(name=T("拍卖行", "Auction House", "Hôtel des ventes"), who=T("鹭先生", "Mr. Heron", "M. Héron"), kind="画在店里的", at=[4001, 1170], face=1, menu=["talk", "work", "leave"], sell=[], job="auction",
  hello=T("今晚缺个举牌抬价的。千万别真买下来。", "I need someone to bid the price up tonight. Whatever you do, don’t win.", "Il me faut quelqu’un pour faire monter les prix ce soir. Surtout, ne gagnez pas."),
  talk=[["me", T("那幅画是谁买的？", "Who bought that painting?", "Qui a acheté ce tableau ?")], ["who", T("一位打瞌睡的先生。他点了三次头。", "A gentleman who fell asleep. He nodded three times.", "Un monsieur qui s’est endormi. Sa tête est tombée trois fois.")]], shut=T("今晚不拍了。锤子刚被拍走。", "No auction tonight. Someone bought the hammer.", "Pas de vente ce soir. On vient de vendre le marteau."))}
GUARD = dict(see=T("哎！手里拿的什么？", "Hey! What’s that in your hand?", "Hé ! Vous avez quoi, là ?"), lost=T("刚才那个戴帽子的呢？……怎么全戴帽子。", "Where’s the one in the hat? …They’re all in hats.", "Où est passé celui au chapeau ? … Ils ont tous un chapeau."), caught=T("东西留下，我送您出去。", "Leave that here. I’ll walk you out.", "Laissez ça ici. Je vous raccompagne."), door=T("慢走。下次别偷，来花钱。", "Take care. Next time don’t steal. Spend.", "Bonne route. La prochaine fois, ne volez pas : dépensez."), desk=T("失物台", "Lost and Found", "Objets trouvés"))
MENU = dict(talk=T("对话", "Talk", "Parler"), trade=T("交易", "Trade", "Acheter"), sell=T("卖东西", "Sell", "Vendre"), steal=T("偷窃", "Steal", "Voler"), work=T("打工", "Work", "Travailler"), leave=T("走开", "Leave", "Partir"), hint=T("说话", "Talk", "Parler"))
# 牌子和柜台上的字
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from oscar_shops.chat import CHAT
for _k, _c in CHAT.items():      # 原来那道题排第一，后面是 chat.py 里的
    _q = SHOPS[_k]["steal"]; _q["chat"] = {**_c, "ask": [[_q["ask"]["q"], _q["ask"]["opts"]]] + _c["ask"]}
WORDS = dict(buy=T("买", "Buy", "Acheter"), back=T("不买了", "No thanks", "Non merci"), give=T("卖", "Sell", "Vendre"), go=T("走开", "Leave", "Partir"), swap=T("换", "Next", "Autre"), money=T("钱", "Cash", "Argent"), brought=T("带来的", "Yours", "À vous"), tag=T("标价", "Tag", "Prix"), offer=T("他给", "Offer", "Offre"),
 gone=T("卖了 {n} 元", "Sold for {n}", "Vendu {n}"), metro=T("地铁", "Metro", "Métro"), sample=T("小样", "Sample", "Essai"), card=T("会员", "Card", "Carte"), from_=T("30 起", "30+", "30+"), left=T("还能用 {n} 次", "{n} uses left", "Encore {n} fois"), hot=T("偷来的", "Stolen", "Volé"), again=T("偷回来", "Steal back", "Reprendre"))
# 保安是画里那几只犀牛；失物台在后门
# patrol：古董店、帽子店那层原来没有保安，从俱乐部门口再调一只来回走
# beats：站岗的那五只各自最远追到哪儿，都是一整条平地，照 oscar_mall/layout.py；他们不上梯子和扶梯
RULES = dict(guards=[[640, 1750], [1692, 1380], [2440, 1630], [4120, 1590], [4548, 1450]], beats=[[346, 756], [748, 3060], [1824, 2786], [2894, 4198], [4364, 4636]], patrol=[[748, 1200, 1380]], see=150, lose=3.0, blend=26, wary=180, metro=[330, 1750], lost_desk=[4060, 1590])
def md():
    o = ["# 金融街 · 店铺台词", "", "第一版，等作者改。一家一节，每句中、英、法。直接改这里的句子就行，改完我抄回数据。没标「主角」的都是店主说的。", ""]
    row = lambda k, t: o.append(f"| {k} | {t[0]} | {t[1]} | {t[2]} |")
    head = lambda: o.extend(["| 什么时候 | 中 | 英 | 法 |", "|---|---|---|---|"])
    for k, s in SHOPS.items():
        o += [f"## {s['name'][0]} · {s['who'][0]}", ""]; head(); row("开口", s["hello"]); [row("主角" if w == "me" else "回答", t) for w, t in s["talk"]]
        for n, a in (("offer", "报价"), ("sold", "成交"), ("drink", "喝完（屏幕上的字）"), ("poor", "钱不够"), ("empty", "没东西卖"), ("robe", "想卖律师袍"), ("shut", "没开工")): n in s and row(a, s[n])
        if "steal" in s:
            q = s["steal"]; row("看不见的时候", q["blind"]); row("发现少了东西", q["after"]); row("护着包", q["guard"]); row("偷的时候他问", q["ask"]["q"])
            for a, b, d in q["ask"]["opts"]: row("　主角答" + ("（会起疑）" if d < 0 else ""), a); row("　他说", b)
            for t, w in q["chat"]["ask"][1:]:
                row("偷的时候他问", t); [(row("　主角答" + ("（会起疑）" if z[2] < 0 else ""), z[0]), row("　他说", z[1])) for z in w]
            for z in q["chat"]["topics"]: row("主角先开口" + ("（会起疑）" if z[2] < 0 else ""), z[0]); row("　他说", z[1])
            for n, a in (("look", "低头看包"), ("feel", "摸到你的手"), ("free", "你挣脱了"), ("done", "摸完了")): [row(a, t) for t in q["chat"][n]]
            row("抓个正着", q["chat"]["caught"]); row("觉得轻了", q["chat"]["mutter"])
        o.append("")
    o += ["## 商场保安 · 犀牛", ""]; head(); [row(a, GUARD[n]) for n, a in (("see", "看见你偷"), ("lost", "跟丢了"), ("caught", "抓到"), ("door", "送到地铁口"), ("desk", "后门的牌子"))]
    o += ["", "## 选项框", ""]; head(); [row("提示" if n == "hint" else "选项", t) for n, t in MENU.items()]
    o += ["", "## 牌子和柜台上的字", ""]; head(); [row("", t) for t in WORDS.values()]
    o += ["", "## 东西", "", "| 东西 | 标价 | 典当行给 | 拿到手时的一句 | 英 | 法 |", "|---|---|---|---|---|---|"]
    for t in THINGS.values(): n = t.get("note", T("", "", "")); o.append(f"| {t['name'][0]} | {t.get('tag', '现钱 %d' % t['cash'] if 'cash' in t else '')} | {t.get('pawn', '')} | {n[0]} | {t['name'][1]}. {n[1]} | {t['name'][2]}. {n[2]} |")
    return "\n".join(o) + "\n"
def write():
    """data 里的 cast（店主那张图怎么裁）是 pack.py 量出来的，这里原样留着"""
    f = P / "data/oscar_mall_shops.json"; was = json.loads(f.read_text()).get("cast") if f.exists() else None; d = dict(_="tools/oscar_shops/book.py 生成，别手改", rules=RULES, menu=MENU, guard=GUARD, words=WORDS, things=THINGS, shops=SHOPS)
    if was: d["cast"] = was
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n"); (P.parent / "docs/奥斯卡商业城/店铺台词.md").write_text(md())
if __name__ == "__main__":
    for k, s in SHOPS.items():
        if "steal" in s: assert sorted(s["steal"]["things"]) == sorted(set(s["steal"]["things"])) and len(s["steal"]["things"]) == len(s["steal"]["spots"]) == 6 and all(t in THINGS for t in s["steal"]["things"]), k
        assert all(t in THINGS for t in s["sell"]), k
    write(); print("写好了", len(SHOPS), "家", len(THINGS), "样")
