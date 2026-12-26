"""3D → 像素帧的小工具（《死亡细胞》那条路）：用 Blender（pip 的 bpy）把简单的 3D 模型渲染成很小的颜色图 + 法线图。

单位：1 = 成图里的 1 格。人物自己的坐标：x 朝前、y 朝左（背着镜头）、z 朝上，脚底在原点。
零件都是「椭圆截面的管子」（lathe）：给两头的点和一串 (位置 0..1, 前后半径, 左右半径)。
渲染：Cycles 只发光不打光，1 次采样、不抗锯齿，先按 SS 倍渲染，再每格按多数颜色投票缩回去（细线不容易一帧有一帧没有）。
法线图：镜头空间，x 右、y 上、z 朝镜头，(n+1)/2 存 RGB；和颜色图逐格对齐。
"""
import math
import numpy as np
import bpy
import bmesh
from mathutils import Matrix, Vector
from PIL import Image

SS = 4


def srgb2lin(c):
    c = np.asarray(c, float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


class Stage:
    def __init__(self, w=80, h=68, anchor=(36, 63), yaw=25.0, elev=10.0):
        self.w, self.h, self.anchor = w, h, anchor
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = self.sc = bpy.context.scene
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.samples = 1
        sc.cycles.use_adaptive_sampling = False
        sc.cycles.use_denoising = False
        sc.cycles.pixel_filter_type = "BOX"
        sc.cycles.filter_width = 0.01
        sc.cycles.max_bounces = 0
        sc.render.film_transparent = True
        sc.render.resolution_x, sc.render.resolution_y = w * SS, h * SS
        sc.render.resolution_percentage = 100
        sc.render.dither_intensity = 0
        sc.render.image_settings.file_format = "PNG"
        sc.render.image_settings.color_mode = "RGBA"
        sc.render.image_settings.compression = 0
        sc.view_settings.look = "None"
        sc.render.threads_mode = "FIXED"
        sc.render.threads = 4
        cam = bpy.data.cameras.new("cam")
        cam.type = "ORTHO"
        cam.ortho_scale = max(w, h)
        cam.clip_start, cam.clip_end = 1, 1000
        ob = bpy.data.objects.new("cam", cam)
        sc.collection.objects.link(ob)
        sc.camera = ob
        e = math.radians(elev)
        right = Vector((1, 0, 0))
        up = Vector((0, math.sin(e), math.cos(e)))
        fwd = Vector((0, math.cos(e), -math.sin(e)))
        cx, cy = w / 2 - anchor[0], anchor[1] - h / 2
        pos = right * cx + up * cy - fwd * 300
        ob.matrix_world = Matrix((
            (right.x, up.x, -fwd.x, pos.x),
            (right.y, up.y, -fwd.y, pos.y),
            (right.z, up.z, -fwd.z, pos.z),
            (0, 0, 0, 1)))
        self.cam_r, self.cam_u, self.cam_pos = right, up, pos
        self.root = Matrix.Rotation(math.radians(-yaw), 4, "Z")
        self.mats = {}
        self.objs = []
        # 法线材质
        m = bpy.data.materials.new("N")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        g = nt.nodes.new("ShaderNodeNewGeometry")
        vt = nt.nodes.new("ShaderNodeVectorTransform")
        vt.vector_type, vt.convert_from, vt.convert_to = "NORMAL", "WORLD", "CAMERA"
        mp = nt.nodes.new("ShaderNodeVectorMath"); mp.operation = "MULTIPLY_ADD"
        mp.inputs[1].default_value = (0.5, 0.5, -0.5)   # Blender 的镜头空间 z 朝里，翻成朝镜头
        mp.inputs[2].default_value = (0.5, 0.5, 0.5)
        em = nt.nodes.new("ShaderNodeEmission")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(g.outputs["Normal"], vt.inputs[0])
        nt.links.new(vt.outputs[0], mp.inputs[0])
        nt.links.new(mp.outputs[0], em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs["Surface"])
        self.nmat = m
        self.palette = {}

    def mat(self, name, rgb, back=None):
        """纯色发光材质；back = 从里面看到这块面时的颜色"""
        self.palette[name] = tuple(rgb)
        if back is not None:
            self.palette[name + "_in"] = tuple(back)
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        em = nt.nodes.new("ShaderNodeEmission")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        if back is None:
            em.inputs["Color"].default_value = (*srgb2lin(rgb), 1)
        else:
            g = nt.nodes.new("ShaderNodeNewGeometry")
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
            mx.inputs["A"].default_value = (*srgb2lin(rgb), 1)
            mx.inputs["B"].default_value = (*srgb2lin(back), 1)
            nt.links.new(g.outputs["Backfacing"], mx.inputs["Factor"])
            nt.links.new(mx.outputs["Result"], em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs["Surface"])
        self.mats[name] = m
        return m

    # ------------------------------------------------------------ 零件
    def clear(self):
        for o in self.objs:
            me = o.data
            bpy.data.objects.remove(o)
            bpy.data.meshes.remove(me)
        self.objs = []

    def _add(self, verts, faces, mat, smooth=True):
        me = bpy.data.meshes.new("m")
        me.from_pydata([tuple(v) for v in verts], [], faces)
        me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons))
        me.materials.append(self.mats[mat])
        me.update()
        o = bpy.data.objects.new("o", me)
        o.matrix_world = self.root
        self.sc.collection.objects.link(o)
        self.objs.append(o)
        return o

    def rings(self, rs, mat, cap0=True, cap1=True, n=24, smooth=True):
        """rs: 一串 (中心 xyz, u 轴向量*半径, v 轴向量*半径)，依次连成管子"""
        V, F = [], []
        ang = np.linspace(0, 2 * np.pi, n, endpoint=False)
        for c, u, v in rs:
            c, u, v = np.asarray(c, float), np.asarray(u, float), np.asarray(v, float)
            V.extend(c + np.cos(a) * u + np.sin(a) * v for a in ang)
        for i in range(len(rs) - 1):
            for j in range(n):
                a, b = i * n + j, i * n + (j + 1) % n
                F.append((a, b, b + n, a + n))
        if cap0:
            F.append(tuple(range(n - 1, -1, -1)))
        if cap1:
            k = (len(rs) - 1) * n
            F.append(tuple(range(k, k + n)))
        return self._add(V, F, mat, smooth)

    def tube(self, a, b, prof, mat, fwd=(1, 0, 0), **kw):
        """a→b 的管子。prof: [(t, 前后半径, 左右半径), …]；fwd = 截面的「前」朝哪"""
        a, b = np.asarray(a, float), np.asarray(b, float)
        w = (b - a); L = np.linalg.norm(w); w = w / L
        f = np.asarray(fwd, float); u = f - w * f.dot(w)
        if np.linalg.norm(u) < 1e-4:
            u = np.array([0, 0, 1.0]) - w * w[2]
        u /= np.linalg.norm(u)
        v = np.cross(w, u)
        return self.rings([(a + (b - a) * t, u * rx, v * ry) for t, rx, ry in prof], mat, **kw)

    def ball(self, c, r, mat, axes=None, n=20, m=9):
        """椭球。r = (前后, 左右, 上下)；axes = 三根轴的方向（默认人物坐标）"""
        c = np.asarray(c, float)
        ax = np.eye(3) if axes is None else np.asarray(axes, float)
        rs = []
        for i in range(1, m):
            t = math.pi * i / m
            rs.append((c - ax[2] * r[2] * math.cos(t), ax[0] * r[0] * math.sin(t), ax[1] * r[1] * math.sin(t)))
        return self.rings(rs, mat, n=n)

    # ------------------------------------------------------------ 出图
    def project(self, p):
        """人物坐标里的一点 → 成图里的格子 (x, y)（浮点）"""
        q = self.root @ Vector(p)
        d = q - self.cam_pos
        return self.w / 2 + d.dot(self.cam_r), self.h / 2 - d.dot(self.cam_u)

    def _render(self, path):
        self.sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        return np.array(Image.open(path).convert("RGBA"))

    def shoot(self, tmp="/tmp/p3d"):
        import os
        os.makedirs(tmp, exist_ok=True)
        vl = self.sc.view_layers[0]
        vl.material_override = None
        self.sc.view_settings.view_transform = "Standard"
        col = self._render(tmp + "/c.png")
        vl.material_override = self.nmat
        self.sc.view_settings.view_transform = "Raw"
        nrm = self._render(tmp + "/n.png")
        vl.material_override = None
        return self.reduce(col, nrm)

    def reduce(self, col, nrm):
        """SS×SS 一块投票：不透明的不到一半就空着，否则取出现最多的颜色；法线取这种颜色那些点的平均"""
        h, w = self.h, self.w
        pal = np.array(list(self.palette.values()), int)
        c = col.reshape(h, SS, w, SS, 4).transpose(0, 2, 1, 3, 4).reshape(h, w, SS * SS, 4).astype(int)
        nn = nrm.reshape(h, SS, w, SS, 4).transpose(0, 2, 1, 3, 4).reshape(h, w, SS * SS, 4).astype(float)
        idx = np.abs(c[..., None, :3] - pal[None, None, None]).sum(-1).argmin(-1)       # 最近的色板色
        idx[c[..., 3] < 128] = -1
        outc = np.zeros((h, w, 4), np.uint8)
        outn = np.zeros((h, w, 4), np.uint8)
        ids = np.full((h, w), -1, int)
        for y in range(h):
            for x in range(w):
                k = idx[y, x]
                op = k[k >= 0]
                if len(op) * 2 < SS * SS:
                    continue
                win = np.bincount(op).argmax()
                ids[y, x] = win
                outc[y, x] = (*pal[win], 255)
                v = nn[y, x][k == win][:, :3].mean(0) / 255 * 2 - 1
                v /= max(np.linalg.norm(v), 1e-5)
                outn[y, x] = (*np.clip(np.round((v + 1) * 127.5), 0, 255), 255)
        return outc, outn, ids
