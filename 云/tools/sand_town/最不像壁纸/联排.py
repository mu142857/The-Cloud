"""最差十屏拼一张：每屏中午、傍晚各一张，下面是各自的去色缩小，再写答不上来的是哪几问。python3 联排.py 拍图夹 出.png"""
import sys; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
F = lambda n: ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', n)
十 = [('街14', '下街，泥场和通铺之间', '三问都答不上：牛、窑口、青布、灰板、粉房子一样抢；山墙贴在背后；没有一件大的'),
     ('渠下16', '暗渠，斜井西边', '三问都答不上：一整面空墙，没东西，也没深浅'),
     ('街40', '集市西头', '第一眼没处看：全是矮摊子，前头也没压东西；没有值得停的'),
     ('渠上16', '下暗渠的大斜井', '第一眼只有太阳；坑沿一条平线把画面切成两半，没有一件立着的'),
     ('街15', '下街，通铺', '第一眼在粉房子和椅子上的焦叔之间摇；墙贴着背后'),
     ('渠下06', '暗渠，网底下', '网最大，可是黑的；底下没有一处亮'),
     ('洞12', '老窑底下，塌拱', '塌拱正盖住她；右边一半是空的'),
     ('渠下10', '暗渠，三个旧拱', '整屏一个深浅；第一眼是水花，不是她也不是拱'),
     ('河08', '河滩，桥墩边', '右边一半是一整面桥墩，没东西'),
     ('崖02', '崖顶，晾布', '上头一大片空天；布收在左边，右边散')]
if __name__ == '__main__':
    P = Path(sys.argv[1]); W = Image.new('RGB', (2 * 980 + 10, 5 * 440), (24, 22, 20)); d = ImageDraw.Draw(W)
    for i, (n, 哪, 话) in enumerate(十):
        x, y = i % 2 * 985, i // 2 * 440; d.text((x + 4, y + 3), f'{i + 1}　{n}　{哪}', font=F(18), fill=(255, 226, 150)); d.text((x + 4, y + 28), 话, font=F(15), fill=(230, 224, 214))
        for j, 尾 in enumerate(('_午', '')): a = Image.open(P / f'{n}{尾}.png').convert('RGB'); W.paste(a, (x + j * 485, y + 52)); W.paste(a.convert('L').resize((120, 68), Image.BOX).convert('RGB'), (x + j * 485, y + 326))
    W.save(sys.argv[2])
