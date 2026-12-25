"""离屏（CGL，没有窗口）编译 air.gdshader / air_far.gdshader，画一屏，和 air_look.py 的 numpy 结果逐像素比。"""
import ctypes as C, re, sys, json
from pathlib import Path
import numpy as np
R=Path("/Users/jiamulin/Desktop/程序programs/小游戏/The Cloud/cloud_steam"); sys.path.insert(0,str(R/"tools"))
argv=sys.argv[1:]; sys.argv=["x"]
import air_look as L
from PIL import Image
g=C.CDLL("/System/Library/Frameworks/OpenGL.framework/OpenGL")
pix=C.c_void_p(); n=C.c_int(); ctx=C.c_void_p()
at=(C.c_int*8)(99,0x3200,8,24,0,0,0,0)   # 3.2 core
assert g.CGLChoosePixelFormat(at,C.byref(pix),C.byref(n))==0 and pix.value
assert g.CGLCreateContext(pix,None,C.byref(ctx))==0; g.CGLSetCurrentContext(ctx)
g.glGetString.restype=C.c_char_p; print(g.glGetString(0x1F01).decode(), g.glGetString(0x8B8C).decode())
f=C.c_float
def comp(kind,src):
    s=g.glCreateShader(kind); b=src.encode(); p=C.c_char_p(b); g.glShaderSource(s,1,C.byref(p),None); g.glCompileShader(s)
    ok=C.c_int(); g.glGetShaderiv(s,0x8B81,C.byref(ok))
    if not ok.value:
        log=C.create_string_buffer(8000); g.glGetShaderInfoLog(s,8000,None,log); print(log.value.decode()); print("\n".join(f"{i+1}: {l}" for i,l in enumerate(src.split("\n")))); sys.exit(1)
    return s
def program(name):
    inc=(R/"scripts/air.gdshaderinc").read_text(); s=(R/f"scripts/{name}").read_text()
    s=s.replace('#include "res://scripts/air.gdshaderinc"',inc)
    s=re.sub(r"shader_type.*?;|render_mode.*?;","",s); s=re.sub(r"\s*:\s*filter_nearest","",s)
    body=s[s.index("void vertex()"):]; k=body.index("}")+1; s=s.replace(body[:k],"")
    s=s.replace("varying vec2 at;","in vec2 at;").replace("varying vec4 tone;","const vec4 tone=vec4(1.0);").replace("void fragment()","void main()")
    s=re.sub(r"\bCOLOR\b","COL",s)
    s=s.replace("void main() {","void main() {\n\tCOL = texture(TEXTURE, UV);",1)
    fs="#version 150\nout vec4 COL; in vec2 UV; uniform sampler2D TEXTURE; uniform vec2 TPS;\n#define TEXTURE_PIXEL_SIZE TPS\n"+s
    vs="#version 150\nin vec2 pos; out vec2 UV; out vec2 at; uniform vec2 cam; void main(){ UV=pos; at=pos*vec2(480.0,270.0)+cam; gl_Position=vec4(pos*2.0-1.0,0.0,1.0);}"
    p=g.glCreateProgram(); g.glAttachShader(p,comp(0x8B31,vs)); g.glAttachShader(p,comp(0x8B30,fs)); g.glBindAttribLocation(p,0,b"pos"); g.glLinkProgram(p)
    ok=C.c_int(); g.glGetProgramiv(p,0x8B82,C.byref(ok)); assert ok.value; return p
def tex(a,fl=False):
    a=np.asarray(a); a=a[...,None] if a.ndim==2 else a
    if a.shape[2]==1: a=np.dstack([a]*3)
    if a.shape[2]==3: a=np.dstack([a,np.full(a.shape[:2],255)])
    a=np.ascontiguousarray(a.astype(np.uint8)); t=C.c_uint(); g.glGenTextures(1,C.byref(t)); g.glBindTexture(0x0DE1,t)
    g.glTexParameteri(0x0DE1,0x2801,0x2600); g.glTexParameteri(0x0DE1,0x2800,0x2600); g.glPixelStorei(0x0CF5,1)
    g.glTexImage2D(0x0DE1,0,0x8058,a.shape[1],a.shape[0],0,0x1908,0x1401,a.ctypes.data_as(C.c_void_p)); return t
vao=C.c_uint(); g.glGenVertexArrays(1,C.byref(vao)); g.glBindVertexArray(vao); vb=C.c_uint(); g.glGenBuffers(1,C.byref(vb)); g.glBindBuffer(0x8892,vb)
q=np.array([0,0,1,0,0,1,1,1],np.float32); g.glBufferData(0x8892,C.c_ssize_t(32),q.ctypes.data_as(C.c_void_p),0x88E4); g.glEnableVertexAttribArray(0); g.glVertexAttribPointer(0,2,0x1406,0,0,None)
fb=C.c_uint(); g.glGenFramebuffers(1,C.byref(fb)); g.glBindFramebuffer(0x8D40,fb); dst=tex(np.zeros((270,480,4))); g.glFramebufferTexture2D(0x8D40,0x8CE0,0x0DE1,dst,0); g.glViewport(0,0,480,270)
def draw(p,rgb,cam,tx,un):
    g.glUseProgram(p); loc=lambda n:g.glGetUniformLocation(p,n.encode())
    tx=dict(tx,TEXTURE=tex(rgb))
    for i,(k,t) in enumerate(tx.items()): g.glActiveTexture(0x84C0+i); g.glBindTexture(0x0DE1,t); g.glUniform1i(loc(k),i)
    for k,v in dict(un,cam=cam,TPS=(1/480,1/270)).items():
        if isinstance(v,bool) or k in("grounds",): g.glUniform1i(loc(k),int(v)); continue
        v=np.atleast_1d(np.array(v,np.float32)); c=v.shape[-1] if v.ndim>1 else len(v); cnt=v.shape[0] if v.ndim>1 else 1
        v=np.ascontiguousarray(v); getattr(g,f"glUniform{c}fv")(loc(k),cnt,v.ctypes.data_as(C.c_void_p))
    g.glClear(0x4000); g.glDrawArrays(5,0,4); e=g.glGetError(); assert e==0,e
    o=np.zeros((270,480,4),np.uint8); g.glReadPixels(0,0,480,270,0x1908,0x1401,o.ctypes.data_as(C.c_void_p)); return o[...,:3].astype(int)
A=L.A; W=program("air.gdshader"); F=program("air_far.gdshader")
T={k:tex(v) for k,v in dict(cloud_tex=L.CLOUD,skyline_tex=L.SKYLINE,spots_tex=L.SPOTS,dust_tex=L.DUST).items()}; LT={b:tex(v) for b,v in L.LIGHT.items()}
def common(P,t):
    c=A["云影"]; beat=np.floor(t/A["一格"]+1e-6)
    return dict(home=(0,0),lap=0,slope=P["斜"],cloud_grow=P["云"],cloud_run=t*c["快"],cloud_rim=c["边"],cloud_reach=(*c["哪里"][0],c["收边"]),low=P["底"],low_line=(P["日线"],P["日线起伏"]),beat=beat,dark=P["暗"])
worst=0
for shot,t in (("树下",28.05),("坡一",62.05),("坡三",74.05),("坡五",6.05),("窑顶",40.05)):
    (cx,cy),pl=L.parts_of(shot); y,x=np.mgrid[0:270,0:480].astype(float)
    for part in L.PARTS:
        P=A["时段"][part]; i=L.PARTS.index(part)
        for kind,a,name,v in pl:
            if kind not in("world","body","far"): continue
            rgb=a[...,:3]; m=a[...,3]>128
            if kind=="far":
                lx=x+np.floor(cx*v[0]+.5); ly=y+199+np.floor((cy-199)*v[1]+.5); dx=L.shimmer(name,part,x,ly,t); src=np.clip(x+dx,0,479).astype(int); ref=L.far(rgb[y.astype(int),src],part,name,lx,ly,t); fl=A["远层"][name]
                un=dict(common(P,t),scroll=(lx[0,0],ly[0,0]),low_from=fl["底从"],shimmer_at=fl.get("热",0),far_mul=P["远"],air_color=np.array(P["气色"])/255,air=np.array(fl["气"])*P["气"],span=fl["高"],dust=fl["尘"]*P["尘"],dust_run=t*fl["流"],shadow=fl["影"],shimmer=float(fl.get("抖",0)*P["抖"]))
                o=draw(F,rgb,(cx,cy),{k:T[k] for k in("cloud_tex","skyline_tex","dust_tex")},un)
            else:
                w=kind=="world"; ref=L.world(rgb,part,x+cx,y+cy,t,w,1.0 if w else A["云影"]["人"]); B=list(A["图"].items())
                un=dict(common(P,t),frame=(i,i),turn=1.0,lit=P["亮"],leaf=P["荫"],below=P["地下色"],room=P["屋里"],cloud_deep=P["云深"],spots=P["斑"],beam_add=np.array(P["束色"])/255*.062*P["束"],lamps=P["灯"],lamp=P["灯色"],window=np.array(P["窗"])/255,ground=np.array(A["地下"]),grounds=len(A["地下"]),soft=1.0 if w else A["云影"]["人"],own=w,front=False,inside=0.0,haze=(0,0,0,0),box=B[0][1]["框"],box2=B[1][1]["框"])
                o=draw(W,rgb,(cx,cy),dict({k:T[k] for k in("cloud_tex","skyline_tex","spots_tex")},light_tex=LT[B[0][0]],light_tex2=LT[B[1][0]]),un)
            d=np.abs(o-np.clip(ref,0,255)).max(-1); d=d[m] if m.any() else np.zeros(1); off=(d>2).mean()*100; worst=max(worst,off)
            if off>0.02: print(f"{shot} {part} {kind} {name}: {off:.3f}% 像素差超过 2，最大 {d.max():.0f}")
print("最差的一层有 %.3f%% 的像素差超过 2 级"%worst)
