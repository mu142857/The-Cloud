# bash 看屏.sh 出图.png "章鱼x 屋里id或- 章鱼y" …：几屏一起拼，两张一排
PY="/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python"; O=$1; shift; D=$(mktemp -d); n=0
for q in "$@"; do "$PY" -B 细_拼.py $D/$(printf %02d $n).png $q & n=$((n+1)); done; wait
"$PY" - $O $D <<'P'
import sys,glob; from PIL import Image
F=[f for f in sorted(glob.glob(sys.argv[2]+'/*.png')) if '倍' not in f]; W=Image.new('RGB',(1930,546*((len(F)+1)//2)))
for i,f in enumerate(F): W.paste(Image.open(f).resize((960,540),0),(i%2*970,i//2*546))
W.save(sys.argv[1])
P
