"""边偷边聊的话，三家各一套。格式照 data/steal_talk_sand.json，一句 [中, 英, 法]。book.py 把它写进 oscar_mall_shops.json 的 steal.chat。
ask：他问的，每题三个答案 (你说, 他回, 走神条加几成[, 他先去摸哪样])。负的会让他起疑，伸手进来。topics：没题问了，你先开口。
选项一行放得下（150 点以内），他的话最多四行。look 低头看包、feel 摸到你的手、free 你挣脱了、done 摸完了、caught 抓个正着（回到街上说）、mutter 觉得包轻了。"""
T = lambda *a: list(a)
CHAT = {
 "antique": dict(
  ask=[
   [T("贴着罐口听。听见什么了？", "Listen to the jar. What do you hear?", "Écoutez la jarre. Alors ?"), [
    (T("钱响。", "Money.", "De l’argent."), T("行家。", "An expert.", "Un connaisseur."), .4),
    (T("什么也没有。", "Nothing.", "Rien."), T("那就是真品。假的漏风。", "Then it’s real. Fakes whistle.", "Alors elle est vraie. Les fausses sifflent."), .3),
    (T("你箱子里有声音。", "Your crate’s noisy.", "Votre caisse bouge."), T("我箱子里？", "My crate?", "Ma caisse ?"), -.35)]],
   [T("这道裂是哪一年的？", "What year is this crack?", "De quand date cette fissure ?"), [
    (T("昨天的。", "Yesterday.", "D’hier."), T("昨天也是历史。", "Yesterday is history too.", "Hier aussi, c’est de l’histoire."), .4),
    (T("搬货那年。", "The year they moved it.", "Du déménagement."), T("那年真乱。上礼拜。", "Wild times. Last week.", "Quelle époque. La semaine dernière."), .35),
    (T("账本上有。", "Check your records.", "Voyez vos papiers."), T("对，在箱子里。", "Right. In the crate.", "Oui. Dans la caisse."), -.3)]],
   [T("碗底写了个「三」，什么意思？", "It says “3” under the bowl. Meaning?", "Il y a un « 3 » sous le bol. Pourquoi ?"), [
    (T("三千。", "3,000.", "Trois mille."), T("我就知道。", "I knew it.", "Je le savais."), .4),
    (T("食堂三号窗口。", "Canteen window 3.", "Cantine, guichet 3."), T("食堂也有历史。", "Canteens have history.", "Une cantine aussi a une histoire."), .35),
    (T("三个人用过。", "Three people used it.", "Il a servi à trois."), T("名人？", "Famous people?", "Des gens connus ?"), .3)]]],
  topics=[
   (T("这罐子真漂亮。", "Lovely jar.", "Belle jarre."), T("别夸。一夸又得涨价。", "Don’t. I’ll have to raise the price.", "Taisez-vous. Le prix va monter."), .35),
   (T("旁边那个多少钱？", "How much is that one?", "Et celle d’à côté ?"), T("那是垃圾桶。也是老的。", "That’s the bin. Also old.", "C’est la poubelle. Ancienne aussi."), .4),
   (T("有假的吗？", "Any fakes?", "Vous avez des faux ?"), T("有过。都卖完了。", "I did. All sold.", "J’en avais. Tous vendus."), .4),
   (T("我家也有一个。", "I have one at home.", "J’ai la même."), T("那您住在博物馆里。", "Then you live in a museum.", "Alors vous vivez dans un musée."), .35),
   (T("您干这行多久了？", "How long in this trade?", "Depuis longtemps ici ?"), T("比这些古董久。", "Longer than these antiques.", "Depuis plus longtemps que ces antiquités."), .35),
   (T("放大镜借我看看？", "Can I try the lens?", "Prêtez-moi la loupe ?"), T("给了你，我就看见你了。", "Then I’d be able to see you.", "Sans elle, c’est vous que je verrais."), -.25)],
  look=[T("草怎么在动？", "Why is the straw moving?", "Pourquoi la paille bouge ?"), T("我数数货。", "Let me count my stock.", "Je compte mes pièces.")],
  feel=[T("这件是软的。", "This one’s soft.", "Celle-ci est molle."), T("我进过活的？", "Did I buy a live one?", "J’ai acheté du vivant ?")],
  done=[T("都在。", "All there.", "Tout y est.")], free=[T("古董跑了！", "An antique got away!", "Une pièce s’est sauvée !")],
  caught=T("这只手不是我的货。东西放下。", "This hand isn’t my stock. Put it back.", "Cette main n’est pas à vendre. Reposez ça."), mutter=T("箱子轻了？", "Is it lighter?", "Plus légère, non ?")),
 "hats": dict(
  ask=[
   [T("我量到哪儿了？", "Where am I now?", "J’en suis où ?"), [
    (T("量到角了。", "The antlers.", "Aux bois."), T("角也算头。另收钱。", "Antlers count as head. That’s extra.", "Les bois comptent. C’est en plus."), .4),
    (T("量到墙了。", "The wall.", "Au mur."), T("难怪这么平。", "No wonder it’s flat.", "Je me disais, c’est plat."), .4),
    (T("量到我手了。", "My hand.", "À ma main."), T("您的手怎么在这儿？", "What’s your hand doing there?", "Que fait votre main ici ?"), -.35)]],
   [T("客人怎么不说话？", "Why is he so quiet?", "Pourquoi ne dit-il rien ?"), [
    (T("他在忍。", "He’s enduring.", "Il supporte."), T("忍一忍就戴进去了。", "A bit more and it’ll fit.", "Encore un effort et ça rentre."), .4),
    (T("他在看你。", "He’s looking at you.", "Il vous regarde."), T("我看不见他。这不公平。", "I can’t see him. Unfair.", "Moi, je ne le vois pas. C’est injuste."), .35),
    (T("他看见我了。", "He saw me.", "Il m’a vu."), T("看见您干什么了？", "Saw you do what?", "Vu faire quoi ?"), -.3)]],
   [T("我的帽子歪了吗？", "Is my hat crooked?", "Mon chapeau est de travers ?"), [
    (T("歪了。", "Yes.", "Oui."), T("那就对了。歪的贵。", "Good. Crooked costs more.", "Tant mieux. C’est plus cher."), .4),
    (T("正的。", "No.", "Non."), T("糟糕，得掰歪。", "Oh no. I’ll have to bend it.", "Zut. Il faut le tordre."), .35),
    (T("掉了。", "It fell off.", "Il est tombé."), T("掉了怎么还是黑的？", "Then why is it still dark?", "Alors pourquoi il fait noir ?"), .3)]]],
  topics=[
   (T("天黑了。", "It’s night.", "Il fait nuit."), T("哦，难怪。", "Oh. That explains it.", "Ah. Tout s’explique."), .4),
   (T("这顶多少钱？", "How much is this one?", "Combien, celui-ci ?"), T("帽子便宜。脑袋贵。", "The hat’s cheap. The head isn’t.", "Le chapeau, rien. La tête, si."), .35),
   (T("有小一点的吗？", "Got a smaller one?", "Plus petit ?"), T("有小一点的头吗？", "Got a smaller head?", "Vous avez une tête plus petite ?"), .4),
   (T("他的角怎么办？", "What about the antlers?", "Et ses bois ?"), T("锯帽子。不锯客人。", "Saw the hat. Never the client.", "On scie le chapeau. Jamais le client."), .35),
   (T("你踩着什么呢？", "What’s under your feet?", "Vous êtes sur quoi ?"), T("别人订的帽子。", "Hats other people ordered.", "Les chapeaux des autres."), .4),
   (T("我帮你扶着帽子？", "Shall I lift your hat?", "Je tiens le chapeau ?"), T("好。您另一只手呢？", "Yes. Where’s your other hand?", "Oui. Et votre autre main ?"), -.3)],
  look=[T("谁在翻纸？", "Who’s rustling paper?", "Qui froisse du papier ?"), T("我找把剪子。", "I need my scissors.", "Je cherche mes ciseaux.")],
  feel=[T("这顶没有帽檐。", "This hat has no brim.", "Ce chapeau n’a pas de bord."), T("怎么是热的？", "Why is it warm?", "Pourquoi c’est chaud ?")],
  done=[T("算了，用牙咬。", "Never mind. I’ll use my beak.", "Tant pis, avec le bec.")], free=[T("帽子会跑！", "The hat ran off!", "Le chapeau s’enfuit !")],
  caught=T("这个尺寸我认得，是手。放回去。", "I know this size. It’s a hand. Put it back.", "Je connais cette taille. C’est une main. Reposez."), mutter=T("盒子怎么空了一格？", "One box is empty?", "Une case vide ?")),
 "club": dict(
  ask=[
   [T("红的是涨，还是跌？", "Is red up or down?", "Le rouge, ça monte ou ça descend ?"), [
    (T("涨。", "Up.", "Ça monte."), T("那我全买！", "Then I’m buying everything!", "Alors j’achète tout !"), .4),
    (T("跌。", "Down.", "Ça descend."), T("便宜了！我全买！", "A bargain! I’m buying everything!", "C’est donné ! J’achète tout !"), .4),
    (T("灯坏了。", "It’s broken.", "C’est en panne."), T("灯涨了没有？", "Are lamps up?", "Et les lampes, ça monte ?"), .35)]],
   [T("我该不该卖？", "Should I sell?", "Je vends ?"), [
    (T("该。", "Yes.", "Oui."), T("那我再等等。", "Then I’ll wait a bit.", "Alors j’attends un peu."), .4),
    (T("再等等。", "Wait.", "Attendez."), T("我等了九年了。", "I’ve waited nine years.", "J’attends depuis neuf ans."), .35),
    (T("你还剩多少钱？", "How much is left?", "Il vous reste combien ?"), T("问得好，我数数。", "Good question. Let me count.", "Bonne question. Je compte."), -.35, "small_change")]],
   [T("刚才跳了多少？", "How much did it jump?", "Ça a bougé de combien ?"), [
    (T("三块。", "Three.", "De trois."), T("我赚了三块！我请客！", "I made three! Drinks on me!", "J’ai gagné trois ! C’est ma tournée !"), .4),
    (T("那是只虫子。", "That was a bug.", "C’était un insecte."), T("连虫子都看好它。", "Even bugs believe in it.", "Même les insectes y croient."), .4),
    (T("没跳。", "It didn’t.", "Ça n’a pas bougé."), T("那是我的心跳。", "Then that was my heart.", "Alors c’était mon cœur."), .35)]]],
  topics=[
   (T("脖子酸吗？", "Sore neck?", "Mal au cou ?"), T("跌的时候才酸。", "Only when it drops.", "Seulement quand ça baisse."), .35),
   (T("你是会员？", "Are you a member?", "Vous êtes membre ?"), T("以前是。现在站门口。", "I was. Now I stand outside.", "Je l’étais. Maintenant, je reste dehors."), .4),
   (T("今天赚了吗？", "A good day?", "Bonne journée ?"), T("还没亏完。", "I haven’t lost it all yet.", "Je n’ai pas encore tout perdu."), .4),
   (T("那是什么公司？", "What company is that?", "C’est quoi, cette société ?"), T("不知道。名字短，买得快。", "No idea. Short name, quick to buy.", "Aucune idée. Nom court, vite acheté."), .4),
   (T("怎么不进去坐？", "Why not sit inside?", "Pourquoi rester dehors ?"), T("里面看不见牌子。", "You can’t see the board from in there.", "De là-bas, on ne voit pas le tableau."), .35),
   (T("你掉东西了。", "You dropped something.", "Vous avez perdu ça."), T("掉了？掉了多少？", "Dropped? By how much?", "Ça baisse ? De combien ?"), -.3)],
  look=[T("我的单子呢？", "Where’s my slip?", "Où est mon ordre ?"), T("我摸摸还剩多少。", "Let me feel what’s left.", "Je tâte ce qu’il reste.")],
  feel=[T("我还有这么多？", "I still have this much?", "Il me reste tout ça ?"), T("这钱怎么会动？", "Why is my money moving?", "Mon argent bouge ?")],
  done=[T("还在。不多，还在。", "Still there. Not much, but there.", "C’est là. Peu, mais là.")], free=[T("又跌了！", "It dropped again!", "Encore une chute !")],
  caught=T("我今天总算抓住了一样。还给我。", "Finally caught something today. Give it back.", "J’ai enfin attrapé quelque chose. Rendez-moi ça."), mutter=T("口袋漏风？", "Is there a draft?", "Un courant d’air ?")),
}
