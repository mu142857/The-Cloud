# bash 看细.sh <出图文件夹>：三栋出图，再各拼一张放大图（上：外面，下：屋里）
PY="/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python"; "$PY" -B 出细.py "$@" && "$PY" - "$@" <<'P'
import sys,os; from PIL import Image; S=sys.argv[1]
for i in sys.argv[2:] or [d for d in os.listdir(S) if os.path.isdir(f'{S}/{d}')]:
    w,h=Image.open(f'{S}/{i}/屋身.png').size; k=max(2,min(4,1000//w)); W=Image.new('RGB',(w*k,h*k*2+8),(196,140,110))
    for n,ls in enumerate((('屋身','室内','前墙','前景'),('屋身','室内','漏光'))):
        im=Image.new('RGBA',(w,h),(196,140,110,255)); [im.alpha_composite(Image.open(f'{S}/{i}/{l}.png')) for l in ls if os.path.exists(f'{S}/{i}/{l}.png')]; W.paste(im.resize((w*k,h*k),0).convert('RGB'),(0,n*(h*k+8)))
    W.save(f'{S}/{i}.png')
P
