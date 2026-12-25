"""把 hero_body.gd 这种写法简单的 GDScript 翻成 Python 跑，只为不开 Godot 查逻辑"""
import re, math, random, sys
class V2:
    __slots__=("x","y")
    def __init__(s,x=0.,y=0.): s.x=float(x); s.y=float(y)
    def __add__(a,b): return V2(a.x+b.x,a.y+b.y)
    def __sub__(a,b): return V2(a.x-b.x,a.y-b.y)
    def __mul__(a,k): return V2(a.x*k.x,a.y*k.y) if isinstance(k,V2) else V2(a.x*k,a.y*k)
    __rmul__=__mul__
    def __truediv__(a,k): return V2(a.x/k,a.y/k)
    def __neg__(a): return V2(-a.x,-a.y)
    def __eq__(a,b): return a.x==b.x and a.y==b.y
    def __repr__(s): return f"({s.x:.2f},{s.y:.2f})"
    def wx(s,v): return V2(v,s.y)
    def wy(s,v): return V2(s.x,v)
    def length(s): return math.hypot(s.x,s.y)
    def distance_to(s,b): return math.hypot(s.x-b.x,s.y-b.y)
    def normalized(s): d=s.length(); return s/d if d else V2()
    def dot(s,b): return s.x*b.x+s.y*b.y
    def lerp(a,b,k): return V2(a.x+(b.x-a.x)*k,a.y+(b.y-a.y)*k)
    def bezier_interpolate(a,b,c,d,t): u=1-t; return a*u**3+b*(3*u*u*t)+c*(3*u*t*t)+d*t**3
    def cubic_interpolate(a,b,pre,post,t): f=lambda a,b,p,q: .5*(2*a+(b-p)*t+(2*p-5*a+4*b-q)*t*t+(3*a-p-3*b+q)*t**3); return V2(f(a.x,b.x,pre.x,post.x),f(a.y,b.y,pre.y,post.y))
class V4:
    def __init__(s,x=0,y=0,z=0,w=0): s.x,s.y,s.z,s.w=x,y,z,w
import copy
class L(list):
    def append_array(s,o): s.extend(o)
    fillv=0.
    def append(s,v): list.append(s,copy.copy(v) if isinstance(v,V2) else v)
    def size(s): return len(s)
    def resize(s,n):
        while len(s)<n: list.append(s,copy.copy(s.fillv))
        del s[n:]
    def fill(s,v):
        for i in range(len(s)): s[i]=copy.copy(v)
    def duplicate(s): o=type(s)(); [list.append(o,copy.copy(v)) for v in s]; return o
    def remove_at(s,i): del s[i]
    def clear(s): del s[:]
    def __getitem__(s,i): v=list.__getitem__(s,i); return copy.copy(v) if isinstance(v,V2) else v
class L2(L): fillv=V2()
def V2T(x=0.,y=0.): return V2(x,y)
class R:
    seed=0
    def __init__(s): s.r=random.Random(7)
    def randf_range(s,a,b): return s.r.uniform(a,b)
    def randi_range(s,a,b): return s.r.randint(a,b)
def rt(v): return math.floor(abs(v)+.5)*(1. if v>=0 else -1.)
G=dict(move_toward=lambda a,b,d:b if abs(b-a)<=d else a+(d if b>a else -d),fposmod=lambda a,b:a%b,Vector2=V2,Vector4=V4,PackedVector2Array=lambda a=(): L2(a),PackedFloat32Array=lambda a=(): L(a),PackedByteArray=lambda a=(): L(a),PackedVector4Array=lambda a=(): L(a),RandomNumberGenerator=R,INF=math.inf,TAU=math.tau,PI=math.pi,
 lerpf=lambda a,b,k:a+(b-a)*k,clampf=lambda v,a,b:max(a,min(b,v)),clampi=lambda v,a,b:max(a,min(b,v)),signf=lambda v:float((v>0)-(v<0)),roundf=rt,floorf=math.floor,floori=lambda v:math.floor(v),absf=abs,maxf=max,minf=min,maxi=max,mini=min,sin=math.sin,cos=math.cos,exp=math.exp,pow=pow,sqrt=math.sqrt,fmod=math.fmod,smoothstep=lambda a,b,v:(lambda t:t*t*(3-2*t))(max(0,min(1,(v-a)/(b-a)))))
V2.INF=V2(math.inf,math.inf); V2.ZERO=V2()
def conv(src):
    src=src.replace("\\\n"," "); lines=[]
    raw=src.split("\n"); out=[]; members=set(); depth=0
    # 去注释、并括号里的续行
    buf=""
    for ln in raw:
        q=ln; k=None; s=False
        for i,ch in enumerate(q):
            if ch=='"': s=not s
            if ch=="#" and not s: k=i; break
        q=q[:k] if k is not None else q
        q=q.rstrip()
        if not q.strip(): continue
        buf=(buf+" "+q.strip()) if buf else q
        if sum(buf.count(c) for c in "([{")>sum(buf.count(c) for c in ")]}"): continue
        lines.append(buf); buf=""
    for q in lines:
        m=re.match(r"(?:static )?(?:var|const|func) (\w+)",q)
        if m: members.add(m.group(1))
    names=re.compile(r"(?<![\w.\"])("+"|".join(sorted(members,key=len,reverse=True))+r")\b")
    incls=False; res=["class Body:"]; body=[]; init=[]; static=set(re.findall(r"^static func (\w+)",src,re.M))
    py=lambda e: re.sub(r"\bnull\b","None",re.sub(r"\btrue\b","True",re.sub(r"\bfalse\b","False",e)))
    classes=[]; cur=None; fn=None; local=set()
    for q in lines:
        if q.startswith("extends"): continue
        if q.startswith("enum"):
            for i,n in enumerate(re.findall(r"\w+",q[4:])): G[n]=i
            continue
        m=re.match(r"class (\w+):",q)
        if m: cur=[m.group(1),[]]; classes.append(cur); continue
        ind=len(q)-len(q.lstrip("\t")); s=q.strip()
        if ind==0: cur=None
        def decl(s):
            s=re.sub(r"^(var|const) (\w+)\s*:=\s*",r"\2 = ",s); s=re.sub(r"^(var|const) (\w+)\s*:\s*[\w\[\], ]+?\s*=\s*",r"\2 = ",s); s=re.sub(r"^(var|const) (\w+)\s*=",r"\2 =",s); return s
        if cur is not None: cur[1].append(py(decl(s))); continue
        if ind==0 and re.match(r"(var|const) ",s): init.append(py(decl(s))); fn=None; continue
        m=re.match(r"(static )?func (\w+)\((.*)\)(?: -> .*)?:\s*(.*)$",s)
        if ind==0 and m:
            ar=[]; local=set()
            for a in re.split(r",(?![^\[]*\])",m.group(3)):
                if not a.strip(): continue
                n=re.match(r"\s*(\w+)\s*(?::\s*[\w\[\]]+)?\s*(?::?=\s*(.*))?$",a); ar.append(n.group(1)+("="+py(n.group(2)) if n.group(2) else "")); local.add(n.group(1))
            body.append(f"    def {m.group(2)}(self{''.join(', '+a for a in ar)}):"); 
            continue
        # 函数里
        for n in re.findall(r"(?:var|for) (\w+)",s): local.add(n)
        s=re.sub(r"\bfor (\w+)(?:: \w+)? in (\w+):",lambda m:f"for {m.group(1)} in RNG({m.group(2)}):",s)
        s=re.sub(r"\bfor (\w+)(?:: \w+)? in ([^:]+?):(?=\s|$)",lambda m:f"for {m.group(1)} in RNG({m.group(2)}):" if "RNG(" not in m.group(0) else m.group(0),s)
        s=re.sub(r"\bvar (\w+)\s*:=\s*",r"\1 = ",s); s=re.sub(r"\bvar (\w+)\s*:\s*[\w\[\]]+\s*=\s*",r"\1 = ",s)
        s=re.sub(r"((?:[\w]+\.)*\w+)\.(x|y) (\+|-|\*)?= (.*)$",lambda m:f"{m.group(1)} = {m.group(1)}.w{m.group(2)}("+(f"{m.group(1)}.{m.group(2)} {m.group(3)} ({m.group(4)})" if m.group(3) else m.group(4))+")",s)
        s=py(s); s=names.sub(lambda m:m.group(1) if m.group(1) in local else "self."+m.group(1),s)
        # 一行里 for 套 for / 单行
        mm=re.match(r"(for .*?:) (for .*?:) (.*)$",s)
        if mm: body.append("    "+"    "*ind+mm.group(1)); body.append("    "+"    "*(ind+1)+mm.group(2)); body.append("    "+"    "*(ind+2)+mm.group(3)); continue
        mm=re.match(r"(for .*?:) (if .*)$",s)
        if mm: body.append("    "+"    "*ind+mm.group(1)); body.append("    "+"    "*(ind+1)+mm.group(2)); continue
        body.append("    "+"    "*ind+s)
    o=[]
    for n,b in classes: o.append(f"class {n}:\n    def __init__(self):\n"+"".join("        self."+x+"\n" for x in b)); 
    o.append("class Body:\n    def __init__(self):\n"+"".join("        self."+names.sub(lambda m:"self."+m.group(1) if x.split(" =")[0]!=m.group(1) else m.group(1),x)+"\n" for x in init)+"        self._init()\n")
    code="\n".join(o)+"\n"+"\n".join(body)
    return re.sub(r'([\w.]+)\.size\(\)',r'len(\1)',re.sub(r'\.new\(\)','()',code))
def RNG(v): return range(v) if isinstance(v,int) else v
G["RNG"]=RNG
def load(f):
    code=conv(re.sub(r"\bfrom\b","from_",open(f).read()))
    g=dict(G); g["__name__"]="gd"
    exec(compile(code,"body_gen.txt","exec"),g)
    for c in ("Leg","Hand"): pass
    return g
