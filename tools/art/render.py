# SteerRow の立体の絵を Blender で描き出す。共通の部品は同じフォルダの blendkit.py。
# 使い方: blender --background --factory-startup --python tools/art/render.py -- <出力フォルダ> [game|promo|all|<名前>]
# このあと python tools/art/pack.py <出力フォルダ> が assets/art/ に置く。色は ui/kit.gd の定数をそのまま読む。
# どれも真上から見た絵(画像の上 = 車の前)。光は画像の左上から。
#   car.png     自分の車(画面で 28×14 px の三角に収まる車体。絵は画面の 36 px 四方を 4 倍の 144 px で)
#   deep.png    道の下の遠い夜の街(512 px 四方。縦横に繰り返す)
#   promo-hero.png / promo-icon.png  README の見出しとアイコンの題材(背景は透明)
import math
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
import bpy  # noqa: E402
import blendkit as K  # noqa: E402

OUT = K.ARGS[0] if K.ARGS else "."
WHAT = K.ARGS[1] if len(K.ARGS) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_kit = open(os.path.join(ROOT, "ui", "kit.gd"), encoding="utf-8").read()
C = {m.group(1): "#" + m.group(2) for m in re.finditer(r'^const (C_\w+) := Color\("([0-9A-Fa-f]{6})"\)', _kit, re.M)}
TOP_LIGHT = (-35, -25, 0)  # 真上から見た絵の、画像の左上からの光(sun_light の向き)


def link(o):
    bpy.context.collection.objects.link(o)
    return o


def slab(name, pts, z0, z1, mat, bevel=0.05, angle=35):
    """真上から見た多角形 pts(x, y。単位)を、高さ z0〜z1 へ押し出した板。"""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z0)) for x, y in pts]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, 0, z1 - z0), verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me))
    o.data.materials.append(mat)
    if bevel:
        K.soften(o, bevel, 3, angle)
    return o


def top_cam(sc, width, res, center=(0.0, 0.0)):
    """真上から見下ろす平行投影(画像の上 = +Y)。"""
    return K.ortho_cam(sc, width, res, (center[0], 0.0), tilt=90.0, dist=20.0) if center == (0.0, 0.0) else _top_cam_at(sc, width, res, center)


def _top_cam_at(sc, width, res, center):
    o = K.ortho_cam(sc, width, res, (center[0], 0.0), tilt=90.0, dist=20.0)
    o.location.y = center[1]
    return o


# ---- 車(1 単位 = 画面の 10 px。前が +Y。三角 28×14 px = 長さ 2.8・幅 1.4 に収める) ----
def car(body_hex=None):
    body = K.material("body", body_hex or C["C_CAR"], rough=0.22, coat=0.8)
    dark = K.material("dark", "#141820", rough=0.35, metallic=0.4)
    glass = K.material("glass", "#10203a", rough=0.05, coat=1.0)
    tire = K.material("tire", "#0b0d10", rough=0.6)
    slab("body", [(0, 1.4), (0.58, -1.2), (0.3, -1.4), (-0.3, -1.4), (-0.58, -1.2)], 0.12, 0.42, body, bevel=0.12, angle=25)
    K.ball("canopy", 0.22, (0, -0.15, 0.42), (1.0, 1.9, 0.9), glass, seg=24)
    K.ball("nose", 0.12, (0, 1.15, 0.36), (1.0, 1.6, 0.6), K.material("stripe", C["C_TEXT"], rough=0.3, coat=0.5), seg=16)
    K.rbox("wing", 1.3, 0.12, 0.22, 0.05, (0, -1.3, 0.55), dark, seg=2)  # rbox は (幅 X, 高さ Z, 奥行き Y)
    for s in (-1, 1):
        K.rbox(f"post{s}", 0.08, 0.12, 0.2, 0.02, (s * 0.35, -1.25, 0.45), dark, seg=1)
        K.cyl(f"rw{s}", 0.2, 0.26, (s * 0.58, -0.85, 0.2), (0, 90, 0), tire, bevel=0.04)
        K.cyl(f"fw{s}", 0.16, 0.2, (s * 0.38, 0.55, 0.16), (0, 90, 0), tire, bevel=0.03)


def render_car():
    sc = K.reset(96)
    K.world(sc, "#5a6478", "#0e1116", 0.8)
    K.sun_light(3.0, TOP_LIGHT)
    K.area("rim", (2.5, 3.0, 3.0), (-40, 30, 0), (2.0, 2.0), 60, C["C_AMBER"])
    car()
    top_cam(sc, 3.6, (144, 144))
    return sc


# ---- 道の下の遠い夜の街(512 px 四方 = 51.2 単位。区画は 4×4 で、道は区画の境 = 絵の端にあるので繰り返してもつながる) ----
def deep():
    rnd = random.Random(3)
    sc = K.reset(48)
    sc.render.film_transparent = False
    K.world(sc, "#3a4560", "#0b0e14", 0.6)
    K.sun_light(1.6, TOP_LIGHT, "#c8d4ff")
    T = 51.2
    K.rbox("ground", T * 3, 0.4, T * 3, 0.0, (T / 2, T / 2, -0.2), K.material("street", "#151a22", rough=0.9), seg=1)
    roofs = [K.material(f"roof{i}", c, rough=0.6) for i, c in enumerate(("#2a3240", "#323b4b", "#262d3a", "#3a4354"))]
    lamp_a = K.material("lampa", C["C_AMBER"], emit=4.0)
    lamp_c = K.material("lampc", C["C_CAR"], emit=4.0)
    blk = T / 4
    for bx in range(4):
        for by in range(4):
            x0, y0 = bx * blk + 1.2, by * blk + 1.2
            span = blk - 2.4
            n = rnd.choice((1, 2, 2, 3))
            cuts = sorted(rnd.uniform(0.3, 0.7) for _ in range(n - 1))
            edges = [0.0] + cuts + [1.0]
            for k in range(n):
                w = span * (edges[k + 1] - edges[k]) - 0.4
                hgt = rnd.uniform(0.6, 2.4)
                K.rbox(f"b{bx}{by}{k}", w, hgt, span * rnd.uniform(0.6, 0.95), 0.15,
                       (x0 + span * edges[k] + w / 2 + 0.2, y0 + span / 2, hgt / 2), rnd.choice(roofs), seg=2)
                for _ in range(rnd.randint(1, 3)):  # 屋上の灯り
                    K.ball(f"l{bx}{by}{k}{_}", 0.12, (x0 + span * edges[k] + rnd.uniform(0.5, max(w, 0.6)), y0 + rnd.uniform(1, span - 1), hgt + 0.05),
                           mat=lamp_a if rnd.random() < 0.7 else lamp_c, seg=8)
            for s in range(3):  # 街灯(区画の縁の歩道)
                K.ball(f"s{bx}{by}{s}", 0.16, (bx * blk + 0.6, by * blk + (s + 0.5) * blk / 3, 0.1), mat=lamp_a, seg=8)
    top_cam(sc, T, (512, 512), (T / 2, T / 2))
    return sc


# ---- README の見出しとアイコンの題材: 縁石の付いたカーブの道と車 ----
def promo():
    for kind in ("hero", "icon"):
        sc = K.hero_scene(kind, accent=C["C_AMBER"])
        asphalt = K.material("asphalt", "#2a313c", rough=0.85)
        K.bump(asphalt, scale=60.0, strength=0.25)
        curb_r = K.material("curbr", C["C_CURB"], rough=0.5, coat=0.3)
        curb_w = K.material("curbw", C["C_CURB_2"], rough=0.5, coat=0.3)
        R0, R1 = 3.2, 5.0  # 道の内と外の半径(中心は右奥)
        cx, cy = 4.4, 2.6
        a0, a1 = math.radians(150), math.radians(275)
        steps = 40
        bm = bmesh.new()
        ring = []
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            ring.append((bm.verts.new((cx + R0 * math.cos(a), cy + R0 * math.sin(a), 0.02)), bm.verts.new((cx + R1 * math.cos(a), cy + R1 * math.sin(a), 0.02))))
        for (a, b), (c, d) in zip(ring, ring[1:]):
            bm.faces.new((a, b, d, c))
        me = bpy.data.meshes.new("road")
        bm.to_mesh(me)
        bm.free()
        o = link(bpy.data.objects.new("road", me))
        o.data.materials.append(asphalt)
        for i in range(steps):
            a = a0 + (a1 - a0) * (i + 0.5) / steps
            for r in (R0 - 0.15, R1 + 0.15):
                cb = K.rbox(f"c{i}{r}", 0.3, 0.12, (a1 - a0) / steps * r * 0.96, 0.04, (cx + r * math.cos(a), cy + r * math.sin(a), 0.06),
                            curb_r if i % 2 == 0 else curb_w, seg=2)
                cb.rotation_euler = (0, 0, a)
        pre = set(bpy.data.objects)
        car()
        piv = link(bpy.data.objects.new("car", None))
        for ob in set(bpy.data.objects) - pre - {piv}:
            if ob.parent is None:
                ob.parent = piv
        a = math.radians(215)
        rm = (R0 + R1) / 2
        piv.location = (cx + rm * math.cos(a), cy + rm * math.sin(a), 0.02)
        piv.rotation_euler = (0, 0, a - math.radians(180) + math.radians(8))  # 道に沿って左回り(前 = 接線の向き)
        piv.scale = (0.9, 0.9, 0.9)
        shift = (piv.location.x, piv.location.y) if kind == "icon" else (0.9, 0.6)  # アイコンは車を真ん中に、見出しは字の右に
        for ob in bpy.data.objects:
            if ob.parent is None and ob.type not in ("LIGHT", "CAMERA") and ob.name not in ("catcher", "cam_target"):
                ob.location.x -= shift[0]
                ob.location.y -= shift[1]
        K.render(sc, f"{OUT}/promo-{kind}.png")


if WHAT in ("game", "all", "car"):
    K.render(render_car(), f"{OUT}/car.png")
if WHAT in ("game", "all", "deep"):
    K.render(deep(), f"{OUT}/deep.png")
if WHAT in ("promo", "all"):
    promo()
