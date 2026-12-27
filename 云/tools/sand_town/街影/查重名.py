"""着色器里局部变量、参数和全局（uniform、varying、const）撞名，Godot 编译会报错。不开 Godot 先查一遍：python3 -B 查重名.py [某个.gdshader …]   不写就查全部"""
import re,sys; from pathlib import Path
R=Path(__file__).resolve().parents[4]/'云/planets/scripts'; T=r'(?:bool|u?int|float|[iub]?vec[234]|mat[234]|sampler2D)'
def 去(s): return re.sub(r'/\*.*?\*/','',re.sub(r'//[^\n]*','',s),flags=re.S)
def 展(s): return re.sub(r'#include\s+"res://planets/scripts/([^"]+)"',lambda m:展(去((R/m[1]).read_text())),s)
def 查(s):
    s=展(去(s)); 定=re.findall(r'^(?:uniform|varying|const)\s+(?:flat\s+|smooth\s+)?(?:(?:lowp|mediump|highp)\s+)?%s\s+(\w+)'%T,s,re.M); 全=set(定); out=['全局写了两遍 '+x for x in 全 if 定.count(x)>1]; 栈=[{}]; 参={}
    for m in re.finditer(r'[{}]|\b%s\s+(\w+)\s*(?=[=;,)\[:])'%T,s):
        if m[0]=='{': 栈.append(参); 参={}; continue
        if m[0]=='}': 栈.pop(); continue
        n=m[1]
        if len(栈)==1:
            if not re.search(r'(uniform|varying|const)[^;\n]*$',s[:m.start()]): 参[n]=1; n in 全 and out.append('参数撞全局 '+n)
            continue
        if n in 全: out.append('局部撞全局 '+n)
        if n in 栈[-1]: out.append('同一层写了两遍 '+n)
        栈[-1][n]=1
    return sorted(set(out))
if __name__=='__main__':
    坏=0
    for p in ([Path(a) for a in sys.argv[1:]] or sorted(R.glob('*.gdshader'))):
        q=查(p.read_text()); 坏+=len(q)
        if q: print(p.name,q)
    print('撞名',坏,'处')
