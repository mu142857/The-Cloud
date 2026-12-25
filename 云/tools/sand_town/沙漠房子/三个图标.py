"""包里的三个小图标：盖过章的陶片、蓝色石头、通勤卡。一格一格手写，底边贴着图的下沿，和 art/items/ 里别的一样。
python3 -B 三个图标.py 出图的文件夹"""
import sys; from pathlib import Path; from PIL import Image
出=Path(sys.argv[1]); 出.mkdir(parents=True,exist_ok=True); 陶=Path(__file__).resolve().parents[4]/'cloud_steam/art/items/shard.png'
def 画(名,行,色):
    行=行.strip('\n').split('\n'); w=max(map(len,行)); im=Image.new('RGBA',(w,len(行)))
    for y,l in enumerate(行):
        for x,c in enumerate(l):
            if c!='.': im.putpixel((x,y),tuple(bytes.fromhex(色[c]))+(255,))
    im.save(出/(名+'.png')); return im
# 陶片：原来那串一格不动，中间那片换成一整片盖了红印的
im=Image.open(陶).convert('RGBA')
for (x,y),c in {(3,5):'c69174',(4,5):'b57f67',(5,5):'a56e5b',(3,6):'b57f67',(4,6):'b2321f',(5,6):'b2321f',(6,6):'945d50',(4,7):'8c2419',(5,7):'b2321f',(3,7):'a56e5b',(6,7):'80483f'}.items(): im.putpixel((x,y),tuple(bytes.fromhex(c))+(255,))
im.save(出/'stamped_shard.png')
# 蓝石头：有棱的一块，左上那面受光，棱线拐一下，右下沉下去
画('blue_stone','''
...aab..
.aaabbc.
aabbbccd
ebbbcccd
bccccddd
.cdddd..
''',dict(a='8fb9c4',b='5d8fa6',c='44708a',d='2f4d66',e='cfe3e0'))
# 通勤卡：帝国的灰，上头一道磨花了的黑条，左下一格褪了的红，右下角卷起来露出背面
画('commute_card','''
aaaaaaaaa
abbbbbbbc
eeeedeeee
abbbbbbbc
arrbbcbff
abbbcbfgg
.ccccffg.
''',dict(a='c9c2b8',b='a39c93',c='7a726b',d='5f5954',e='3d3937',f='efe6d3',g='b9ad9b',r='a8574a'))
