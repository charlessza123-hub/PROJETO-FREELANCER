"""Refinamento do retrato Vértice v03.2, Blender 4.3.2, partindo da v03.1."""

import bpy as b, bmesh, numpy as np, os, math, hashlib
from mathutils import Vector
from pathlib import Path

root = Path(__file__).resolve().parent
dst = root / os.getenv("SAIDA", "personagem_v03_2.blend")
assert not dst.exists() and b.context.scene.name == "VERTICE_F02_Revisao"
s = b.context.scene
s.name = "VERTICE_F02_Luz_natural"
O = b.data.objects
head = O["Cabeca"]
ctrl = O["CTRL_Cabeca"]
co = b.data.collections["04_Cabeca"]
rng = np.random.default_rng(5181)


def attach(obj):
    co.objects.link(obj)
    obj.parent = ctrl
    obj.matrix_parent_inverse = ctrl.matrix_world.inverted()


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)


def get(obj):
    return np.array([v.co[:] for v in obj.data.vertices])


def put(o, v):
    o.data.vertices.foreach_set("co", v.astype("f").ravel())
    o.data.update()


def px(a):
    return (a - [0, -0.012, 1.82])[:, [0, 2, 1]] * [1, -1, -1] / 0.000231 + [606, 13, 0]


def world(p):
    return (p - [606, 13, 0])[:, [0, 2, 1]] * [1, -1, -1] * 0.000231 + [0, -0.012, 1.82]


def clamp(a):
    return np.clip(a, 0, 1)


def smooth(a):
    a = clamp(a)
    return a * a * (3 - 2 * a)


def weight(x, c, w):
    return np.exp(-(((x - c) / w) ** 2))


def shape(v):
    x, y, d = px(v).T
    side = np.tanh((x - 606) / 80)
    brow = weight(y, 456, 38) * weight(abs(x - 606), 143, 89) * smooth((d - 340) / 60)
    lip = weight(y, 830, 55) * weight(abs(x - 606), 107, 63) * smooth((d - 370) / 90)
    v[:, 2] += 0.00115 * side * brow + 0.00094 * side * lip
    v[:, 1] += (
        0.00072
        * weight(abs(x - 606), 104 + side * 7, 19)
        * weight(y, 766, 56)
        * smooth((d - 452) / 57)
    )
    # Suavizar a ponta dos lóbulos.
    v[:, 2] += (
        0.002 * weight(y, 768, 27) * smooth((abs(x - 606) - 300) / 46) * smooth((180 - d) / 77)
    )
    return v


put(head, shape(get(head)))
# Atenuar a abertura sem deslocar os globos oculares.
p = px(get(head))
for cx in [750.5, 464.5]:
    x, y, d = p.copy().T
    w = weight(x, cx, 39) * smooth((d - 390) / 35)
    p[:, 1] += w * (4.25 * weight(y, 509, 20) - 1.72 * weight(y, 549, 16))
    p[:, 2] += w * 1.74 * weight(y, 510, 26)
put(head, world(p))
# Prolongar a malha contínua do pescoço em anéis de quads até os trapézios internos.
bm = bmesh.new()
bm.from_mesh(head.data)
bottom = min(v.co.z for v in bm.verts)
cap = [f for f in bm.faces if all(v.co.z < bottom + 0.0001 for v in f.verts)]
assert len(cap) > 60
verts = set(v for f in cap for v in f.verts)
old = {v: v.co.copy() for v in verts}
for v in verts:
    p = old[v]
    a = p.x / 0.051
    v.co.x = p.x * 1.19
    v.co.y = p.y * 1.1
    v.co.z = 1.529 - 0.002 * a * a
for mult, depth, z, drop in [
    (1.5, 1.16, 1.516, 0.007),
    (2.1, 1.26, 1.508, 0.021),
    (2.68, 1.32, 1.489, 0.032),
    (2.8, 1.35, 1.452, 0.014),
]:
    res = bmesh.ops.extrude_face_region(
        bm,
        geom=cap
        + list({e for f in cap for e in f.edges})
        + list({v for f in cap for v in f.verts}),
    )
    cap = [f for f in res["geom"] if isinstance(f, bmesh.types.BMFace)]
    vs = {v for f in cap for v in f.verts}
    mx = max(v.co.x for v in vs)
    my = max(v.co.y for v in vs)
    for v in vs:
        a = v.co.x / mx
        v.co.x = a * 0.051 * mult
        v.co.y = v.co.y / my * 0.052 * depth
        v.co.z = z - drop * a * a
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bm.to_mesh(head.data)
bm.free()
for f in head.data.polygons:
    f.use_smooth = True
# Campos regionais em unidades do retrato frontal.
me = head.data
x, y, d = px(get(head)).T
ax = abs(x - 606)
front = smooth((d - 275) / 110)


def mask(name, val):
    a = me.attributes.new(name, "FLOAT", "POINT")
    a.data.foreach_set("value", clamp(val).astype("f"))


cheek = weight(ax, 192, 93) * weight(y, 637, 110)
nose = weight(ax, 0, 75) * weight(y, 684, 80)
fore = weight(ax, 0, 219) * weight(y, 360, 88)
eye = weight(ax, 144, 84) * weight(y, 525, 52)
chin = weight(ax, 0, 130) * weight(y, 941, 77)
mouth = weight(ax, 0, 102) * weight(y, 837, 36)
ear = smooth((ax - 320) / 31) * weight(y, 643, 165) * smooth((190 - d) / 72)
mask("Rubor", front * (0.49 * cheek + 0.6 * nose + 0.33 * chin + 0.52 * mouth) + 0.62 * ear)
mask("Orbita", eye * front)
mask(
    "Sebum",
    front
    * (0.85 * fore + 0.9 * nose + 0.6 * weight(ax, 0, 52) * weight(y, 552, 142) + 0.48 * mouth),
)
mask("Fino", ear + front * (0.68 * eye + 0.71 * nose + 0.56 * mouth))
mask("Pescoco", smooth((y - 1060) / 125))
mask("Boca", front * mouth)


def start(m, clear=True):
    global nt
    m.use_nodes = True
    nt = m.node_tree
    if clear:
        nt.nodes.clear()


def node(typ, x, y, **values):
    n = nt.nodes.new("ShaderNode" + typ)
    n.location = (x, y)
    for k, v in values.items():
        n.inputs[k].default_value = v
    return n


def wire(a, n, key):
    if isinstance(a, b.types.NodeSocket):
        nt.links.new(a, n.inputs[key])
    else:
        n.inputs[key].default_value = a


def mat(name, col, rough=0.52, spec=0.28):
    m = b.data.materials.get(name) or b.data.materials.new(name)
    start(m)
    m.diffuse_color = (*col, 1)
    bs = node("BsdfPrincipled", 900, 450)
    out = node("OutputMaterial", 1270, 450)
    wire(bs.outputs[0], out, 0)
    for k, v in [("Base Color", (*col, 1)), ("Roughness", rough), ("Specular IOR Level", spec)]:
        wire(v, bs, k)
    return m, bs, out


def att(name, x, y):
    a = node("Attribute", x, y)
    a.attribute_name = name
    return a.outputs["Fac"]


def mathnode(op, a, c, x, y):
    t = node("Math", x, y)
    t.operation = op
    wire(a, t, 0)
    wire(c, t, 1)
    return t.outputs[0]


def noise(v, scale, detail, x, y):
    n = node("TexNoise", x, y, Scale=scale, Detail=detail)
    wire(v, n, 0)
    return n.outputs[0]


def ramp(f, stops, x, y):
    n = node("ValToRGB", x, y)
    wire(f, n, 0)
    for i, (pos, col) in enumerate(stops):
        el = n.color_ramp.elements[i] if i < 2 else n.color_ramp.elements.new(pos)
        el.position = pos
        el.color = (*col, 1)
    return n.outputs[0]


def mix(a, c, f, x, y, mode="MIX"):
    m = node("MixRGB", x, y)
    m.blend_type = mode
    wire(a, m, 1)
    wire(c, m, 2)
    wire(f, m, 0)
    return m.outputs[0]


def bump(f, h, k, x, y, prev=None):
    n = node("Bump", x, y, Distance=h, Strength=k)
    wire(f, n, "Height")
    if prev is not None:
        wire(prev, n, "Normal")
    return n.outputs[0]


# Estimar e atenuar a iluminação de baixa frequência do atlas já incorporado.
# A divisão de luminância local é limitada para preservar marcas, barba e sobrancelhas.
im = b.data.images["pigmento.png"]
W, H = im.size
buf = np.empty(W * H * 4, dtype="f")
im.pixels.foreach_get(buf)
buf = buf.reshape(H, W, 4)
rgb = buf[:, :, :3]
lum = rgb @ np.float32([0.26, 0.62, 0.12])


def box(a, r):
    for axis in (0, 1):
        a = np.pad(a, ((r + 1, r), (0, 0)) if axis == 0 else ((0, 0), (r + 1, r)), mode="edge")
        cs = a.cumsum(axis=axis, dtype="d")
        a = (
            cs[2 * r + 1 :] - cs[: -2 * r - 1]
            if axis == 0
            else cs[:, 2 * r + 1 :] - cs[:, : -2 * r - 1]
        ) / (2 * r + 1)
    return a


w = smooth((lum - 0.07) / 0.15)
lo = box(box(lum * w, 14), 12) / np.maximum(0.002, box(box(w, 14), 12))
gain = np.clip(0.418 / np.maximum(lo, 0.01), 0.64, 1.55)
rgb *= ((1 - w * 0.86) + w * 0.86 * gain)[:, :, None]
rgb[:] = np.minimum(rgb, [0.792, 0.603, 0.516])
im.pixels.foreach_set(buf.ravel())
im.update()
im.filepath_raw = str(root / "albedo_estudo.png")
im.file_format = "PNG"
im.save()
al = b.data.images.load(str(root / "albedo_estudo.png"), check_existing=False)
al.pack()
al.filepath = "//albedo_estudo.png"
skin, bs, out = mat("Pele", (0.31, 0.137, 0.078), 0.48, 0.31)
bs.subsurface_method = "RANDOM_WALK_SKIN"
for k, v in [
    ("Subsurface Radius", (1.0, 0.39, 0.21)),
    ("Subsurface Scale", 0.0018),
    ("Subsurface IOR", 1.4),
    ("IOR", 1.44),
]:
    wire(v, bs, k)
wire(mathnode("MULTIPLY_ADD", att("Fino", -80, -730), 0.34, 190, -680), bs, "Subsurface Weight")
bs.inputs["Subsurface Weight"].links[0].from_node.inputs[2].default_value = 0.29
coord = node("TexCoord", -2140, 160).outputs["Object"]
tex = node("TexImage", -2060, 1160)
tex.image = al
tex.label = "Pigmento • luz atenuada"
pig = mix(tex.outputs[0], (0.252, 0.118, 0.076, 1), att("Pescoco", -1970, 780), -1670, 1080)
pig = mix(pig, (1.1, 0.855, 0.80, 1), att("Rubor", -1730, 750), -1430, 1050, "MULTIPLY")
pig = mix(pig, (0.78, 0.77, 0.81, 1), att("Orbita", -1480, 730), -1190, 1000, "MULTIPLY")
pig = mix(pig, (0.015, 0.007, 0.005, 1), att("Raiz", -1210, 690), -920, 950)
gr = noise(coord, 128, 4, -1860, 210)
patch = ramp(gr, [(0.25, (0.8, 0.75, 0.7)), (0.73, (1.12, 1.13, 1.13))], -1480, 300)
pig = mix(pig, patch, 0.54, -630, 930, "MULTIPLY")
spot = noise(coord, 680, 2, -1460, -50)
pig = mix(
    pig,
    ramp(spot, [(0.23, (0.45, 0.32, 0.21)), (0.34, (1, 1, 1))], -1070, 400),
    0.48,
    -280,
    890,
    "MULTIPLY",
)
wire(pig, bs, 0)
rough = mathnode("ADD", mathnode("MULTIPLY", gr, 0.26, -790, 156), 0.424, -540, 165)
wire(
    mathnode(
        "SUBTRACT",
        rough,
        mathnode("MULTIPLY", att("Sebum", -800, -126), 0.195, -545, -99),
        -260,
        210,
    ),
    bs,
    "Roughness",
)
pore = noise(coord, 2050, 2, -1390, -509)
fine = noise(coord, 4650, 1.8, -1400, -904)
mapn = node("Mapping", -1790, -920)
wire(coord, mapn, 0)
wire((0.27, 0.81, 1.75), mapn, "Scale")
crease = noise(mapn.outputs[0], 495, 3, -1380, -1280)
relief = mathnode(
    "ADD",
    mathnode("MULTIPLY", pore, 0.7, -1100, -541),
    mathnode("MULTIPLY", crease, 0.3, -1090, -1047),
    -827,
    -514,
)
wire(bump(fine, 0.000032, 0.35, 514, -190, bump(relief, 0.000093, 0.39, 254, -210)), bs, "Normal")
dis = node("Displacement", 550, -665, Scale=0.000068)
wire(relief, dis, "Height")
wire(dis.outputs[0], out, "Displacement")
skin.displacement_method = "BOTH"
s.cycles.feature_set = "EXPERIMENTAL"
head.cycles.use_adaptive_subdivision = True
head.cycles.dicing_rate = 1.1
s.cycles.dicing_rate = 1.4
s.cycles.max_subdivisions = 5
nt.nodes.active = tex
# Remover reflexos pintados. A córnea é a interface refrativa, com passagem de sombra.
mat("Pupila", (0.001, 0.0007, 0.0005), 0.55, 0.05)
mat("Anel", (0.012, 0.005, 0.0025), 0.48, 0.14)
m, bs, out = mat("Mel", (0.11, 0.041, 0.009), 0.54, 0.08)
uv = node("TexCoord", -1510, 260).outputs["Generated"]
sub = node("VectorMath", -1240, 300)
sub.operation = "SUBTRACT"
wire(uv, sub, 0)
wire((0.5, 0.5, 0.5), sub, 1)
scale = node("VectorMath", -1010, 300)
scale.operation = "MULTIPLY"
wire(sub.outputs[0], scale, 0)
wire((1, 0, 1), scale, 1)
norm = node("VectorMath", -790, 300)
norm.operation = "NORMALIZE"
wire(scale.outputs[0], norm, 0)
fib = mathnode(
    "ADD",
    mathnode("MULTIPLY", noise(norm.outputs[0], 23, 3, -550, 600), 0.75, -270, 600),
    mathnode("MULTIPLY", noise(uv, 39, 3, -550, 150), 0.25, -270, 180),
    0,
    480,
)
wire(
    ramp(
        fib,
        [
            (0.28, (0.019, 0.007, 0.001)),
            (0.68, (0.153, 0.075, 0.023)),
            (0.49, (0.056, 0.023, 0.007)),
        ],
        284,
        620,
    ),
    bs,
    0,
)
m, bs, out = mat("Esclera", (0.43, 0.355, 0.29), 0.38, 0.18)
uv = node("TexCoord", -1380, 180).outputs["Generated"]
warped = mix(
    uv, node("TexNoise", -1120, 0, Scale=11, Detail=3).outputs[1], 0.115, -780, 200, "ADD"
)
vein = node("TexVoronoi", -550, 390, Scale=12)
vein.feature = "DISTANCE_TO_EDGE"
wire(warped, vein, 0)
edge = ramp(vein.outputs[0], [(0, (0.63, 0.29, 0.24)), (0.024, (1, 1, 1))], -260, 520)
wire(mix((0.277, 0.246, 0.231, 1), edge, att("Vasos", -270, 150), 180, 490, "MULTIPLY"), bs, 0)
glass, bs, out = mat("Córnea • 1.376", (1, 1, 1), 0.012, 0.5)
wire(1.376, bs, "IOR")
wire(1.0, bs, "Transmission Weight")
trans = node("BsdfTransparent", 940, 800)
lp = node("LightPath", 600, 1150)
sw = node("MixShader", 1250, 810)
wire(lp.outputs["Is Shadow Ray"], sw, 0)
wire(bs.outputs[0], sw, 1)
wire(trans.outputs[0], sw, 2)
wire(sw.outputs[0], out, 0)
out.location = (1550, 600)
wet, bs, _ = mat("Menisco lacrimal", (0.39, 0.122, 0.085), 0.081, 0.47)
wire(0.39, bs, "Transmission Weight")
wire(1.336, bs, "IOR")
wire(0.5, bs, "Coat Weight")


def strands(name, pts, radii, mat):
    n, k, _ = pts.shape
    hair = b.data.hair_curves.new(name)
    o = O.new(name, hair)
    attach(o)
    hair.materials.append(mat)
    hair.add_curves([k] * n)
    hair.position_data.foreach_set("vector", pts.astype("f").ravel())
    hair.attributes.new("radius", "FLOAT", "POINT").data.foreach_set(
        "value", np.broadcast_to(radii, (n, k)).astype("f").ravel()
    )
    return o


for side, cx in [("L", 750.5), ("R", 464.5)]:
    eye = O["Olho." + side]
    c = world(np.array([[cx, 529, 387]]))[0]
    v = get(eye)
    axis = unit(v - c)
    shell = eye.copy()
    shell.data = eye.data.copy()
    shell.name = "Cornea." + side
    attach(shell)
    shell.data.materials.clear()
    shell.data.materials.append(glass)
    for t in shell.data.polygons:
        t.material_index = 0
    put(shell, c + axis * 0.013428)
    # A íris fica ligeiramente abaixo da superfície, em forma de disco.
    dot = axis @ unit(np.array([-0.028 if side == "L" else 0.028, -1, -0.044]))
    v[:, 1] += 0.00128 * smooth((dot - 0.852) / 0.15)
    put(eye, v)
    eye.data.attributes.new("Vasos", "FLOAT", "POINT").data.foreach_set(
        "value", smooth((0.861 - dot) / 0.128).astype("f")
    )
    # Amostragem do bordo da pálpebra inferior na superfície subdividida.
    b.context.view_layer.update()
    allp = px(get(head.evaluated_get(b.context.evaluated_depsgraph_get())))
    xx, yy, dd = allp.T
    line = []
    for off in np.linspace(-38, 38, 33):
        near = allp[(abs(xx - cx - off) < 4.8) & (yy > 534) & (yy < 564) & (dd > 396)]
        a = near[near[:, 1] < near[:, 1].min() + 1.7]
        line.append([cx + off, np.min(a[:, 1]) - 0.28, np.max(a[:, 2]) + 0.45])
    line = np.array(line)
    for i in range(5):
        line[1:-1] = (line[2:] + line[:-2] + line[1:-1] * 2) * 0.25
    strands(
        "Linha_dagua." + side,
        world(line)[None],
        0.000197 * np.sin(np.linspace(0.11, 3.03, len(line))) ** 0.45,
        wet,
    )
# Carúnculas nasais. O suporte de quads acompanha cada canto interno.
m, bs, _ = mat("Carúncula", (0.225, 0.065, 0.047), 0.235, 0.36)
wire(0.17, bs, "Coat Weight")
wire(0.14, bs, "Subsurface Weight")
wire(0.00063, bs, "Subsurface Scale")
for side, cx, sg in [("L", 750.5, 1), ("R", 464.5, -1)]:
    shell = O["Cornea." + side]
    c = world(np.array([[cx, 529, 387]]))[0]
    duct = shell.copy()
    duct.data = shell.data.copy()
    duct.name = "Caruncula." + side
    attach(duct)
    duct.data.materials.clear()
    duct.data.materials.append(m)
    offsets = unit(get(shell) - c) * [0.00239, 0.00204, 0.00287]
    put(duct, world(np.array([[cx - 43 * sg, 531, 442]]))[0] + offsets)

for side, sg in [("L", 1), ("R", -1)]:
    o = b.data.objects["Caruncula." + side]
    p = np.asarray([v.co[:] for v in o.data.vertices])
    center = (p.max(0) + p.min(0)) * 0.5
    a = p - center
    p = center + a * [0.70, 0.76, 0.82] + [-0.00118 * sg, 0.00097, -0.00026]
    p[:, 0] -= sg * (a[:, 2] ** 2) * 140
    o.data.vertices.foreach_set("co", p.astype("f").ravel())
    o.data.update()
m = b.data.materials["Carúncula"]
bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bs.inputs[0].default_value = (0.179, 0.083, 0.063, 1)
bs.inputs["Roughness"].default_value = 0.4
bs.inputs["Coat Weight"].default_value = 0.045
# Ambiente para iluminação e reflexos. O fundo em degradê fica visível apenas pela câmera.
hdr = root / "studio_small_08_1k.hdr"
assert hashlib.md5(hdr.read_bytes()).hexdigest() == "de3ba64222895aca876b1d1c2e0cf81a"
start(s.world)
env = node("TexEnvironment", -840, 600)
env.image = b.data.images.load(str(hdr))
env.image.pack()
env.image.filepath = "//" + hdr.name
bg = node("Background", -310, 630, Strength=0.53)
wire(env.outputs[0], bg, 0)
scr = node("TexCoord", -1120, 50)
dist = node("VectorMath", -851, 32)
dist.operation = "DISTANCE"
wire(scr.outputs["Window"], dist, 0)
wire((0.29, 0.5, 0), dist, 1)
grad = ramp(
    dist.outputs[1], [(0.1, (0.24, 0.305, 0.334)), (0.79, (0.025, 0.037, 0.049))], -560, 189
)
back = node("Background", -208, 180, Strength=0.83)
wire(grad, back, 0)
light = node("LightPath", -170, 1090)
sw = node("MixShader", 230, 440)
wire(light.outputs["Is Camera Ray"], sw, 0)
wire(bg.outputs[0], sw, 1)
wire(back.outputs[0], sw, 2)
out = node("OutputWorld", 500, 470)
wire(sw.outputs[0], out, 0)
for o in list(s.objects):
    if o.type == "LIGHT":
        O.remove(o, do_unlink=True)


def area(name, pos, watts, size, col, width):
    l = b.data.lights.new(name, "AREA")
    l.shape = "RECTANGLE"
    l.size = size
    l.size_y = width
    l.energy = watts
    l.color = col
    o = O.new(name, l)
    b.data.collections["09_Luzes"].objects.link(o)
    o.location = pos
    o.rotation_euler = (
        (Vector((0, -0.056, 1.684)) - o.location).to_track_quat("-Z", "Y").to_euler()
    )


area("Principal • 110 × 135 cm", (-0.72, -0.89, 2.28), 41, 1.10, (1, 0.92, 0.825), 1.35)
area("Contorno • 32 × 87 cm", (0.47, 0.44, 2.04), 15, 0.32, (0.73, 0.866, 1), 0.87)
area("Reflexo • difusor", (-0.24, -0.78, 1.91), 2.2, 0.125, (1, 0.97, 0.91), 0.098)
o = b.data.objects["Reflexo • difusor"]
o.location = (-0.194, -0.627, 1.808)
o.rotation_euler = (Vector((0, -0.113, 1.7)) - o.location).to_track_quat("-Z", "Y").to_euler()
o.data.energy = 24
o.data.size = 0.112
o.data.size_y = 0.095
o.visible_diffuse = False
o.visible_transmission = False
o.visible_volume_scatter = False
o.data.spread = 2.6
receivers = b.data.collections.new("Reflexos • córneas")
for side in ("L", "R"):
    receivers.objects.link(b.data.objects["Cornea." + side])
o.light_linking.receiver_collection = receivers
s.render.engine = "CYCLES"
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.view_settings.exposure = -0.86
s.cycles.samples = 96
s.cycles.max_bounces = 7
s.cycles.transmission_bounces = 5
s.cycles.transparent_max_bounces = 8
s.cycles.sample_clamp_indirect = 4
s.cycles.use_denoising = False
cam = s.camera
cam.data.type = "PERSP"
cam.data.lens = 95
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 4
cam.data.dof.aperture_blades = 9
cam.data.clip_start = 0.01
focus = O.new("Foco • olhos", None)
attach(focus)
focus.empty_display_size = 0.004
focus.location = (0, -0.114, 1.701)
cam.data.dof.focus_object = focus
cam.location = (0, -1.021, 1.715)
cam.rotation_euler = (
    (Vector((0, -0.065, 1.647)) - cam.location).to_track_quat("-Z", "Y").to_euler()
)
s.render.resolution_x = 1080
s.render.resolution_y = 1296
s.render.resolution_percentage = 100
# Cores locais da roupa sob o retrato.
for key, col in [
    ("Malha", (0.047, 0.046, 0.051)),
    ("Fita", (0.026, 0.027, 0.031)),
    ("Colete", (0.029, 0.028, 0.035)),
    ("Junta", (0.015, 0.016, 0.019)),
    ("Faixa", (0.56, 0.116, 0.017)),
]:
    m, bs, _ = mat("MAT_BLK_" + key, col, 0.665, 0.25)
    uv = node("TexCoord", -530, -140)
    wire(
        bump(noise(uv.outputs["Object"], 1270, 2, -245, 20), 0.00033, 0.55, 200, 40), bs, "Normal"
    )


# Fios com pigmento, variação independente e transparência no último trecho.
def hairmat(name, mela, rough, gray=False, brow=False):
    m = b.data.materials.new(name)
    m.diffuse_color = (0.036, 0.022, 0.014, 1)
    start(m)
    bs = node("BsdfHairPrincipled", 200, 240)
    bs.parametrization = "MELANIN"
    for k, v in [
        ("Melanin", mela),
        ("Melanin Redness", 0.27),
        ("Roughness", rough),
        ("Radial Roughness", rough + 0.07),
        ("Random Color", 0.19),
        ("Random Roughness", 0.23),
        ("IOR", 1.55),
    ]:
        wire(v, bs, k)
    info = node("HairInfo", -403, 573)
    wire(info.outputs["Random"], bs, "Random")
    out = node("OutputMaterial", 887, 497)
    if brow:
        trans = node("BsdfTransparent", 225, 698)
        sw = node("MixShader", 550, 536)
        wire(bs.outputs[0], sw, 1)
        wire(trans.outputs[0], sw, 2)
        f = node("MapRange", -5, 834)
        wire(info.outputs["Intercept"], f, 0)
        wire(0.64, f, 1)
        wire(1.0, f, 2)
        wire(f.outputs[0], sw, 0)
        wire(sw.outputs[0], out, 0)
    else:
        wire(bs.outputs[0], out, 0)
    return m


hair = hairmat("Cachos • castanho", 0.93, 0.415)
barba = hairmat("Barba • fibra", 0.79, 0.51)
brow = hairmat("Sobrancelhas • pontas", 0.78, 0.45, brow=True)
silver = hairmat("Grisalhos", 0.29, 0.49)
silverbrow = hairmat("Grisalhos • pontas", 0.17, 0.47, brow=True)
for o in list(co.objects):
    if o.type != "CURVES" or o.name.startswith("Linha_"):
        continue
    h = o.data
    nm = o.name
    count = len(h.curves)
    pts = np.empty(len(h.position_data) * 3, "f")
    h.position_data.foreach_get("vector", pts)
    pts = pts.reshape(count, -1, 3)
    r = np.empty(len(h.position_data), "f")
    h.attributes["radius"].data.foreach_get("value", r)
    r = r.reshape(count, -1)
    h.materials[0] = hair
    gr = "grisalho" in nm
    if nm.startswith(("Barba_", "Sobrancelhas_")):
        pts = shape(pts.reshape(-1, 3)).reshape(count, -1, 3)
        x0, y0, d0 = px(pts[:, 0]).T
        if nm.startswith("Barba_"):
            h.materials[0] = silver if gr else barba
            sparse = smooth((abs(x0 - 606) - 154) / 90) * smooth((924 - y0) / 149)
            # Dispersar as raízes mais próximas e densificar a região mentoniana.
            r *= ((1 - 0.32 * sparse) * 1.03)[:, None]
            sel = np.where((y0 > 910) & (d0 > 283) & (abs(x0 - 606) < 164))[0]
            if len(sel):
                addp = pts[sel].copy()
                addp += rng.normal(0, 0.00032, (len(sel), 1, 3))
                addp[:, 0, 1] += 0.00032
                addp[:, 1:, 2] -= np.linspace(0.00013, 0.00078, 3)[None]
                strands(
                    "Mento_" + nm,
                    addp,
                    r[sel] * rng.uniform(0.68, 0.96, (len(sel), 1)),
                    h.materials[0],
                )
        else:
            h.materials[0] = silverbrow if gr else brow
            r *= 0.86
            pts[:, :, 2] += rng.uniform(-0.00039, 0.00039, (count, 1)) * np.linspace(
                0, 1, pts.shape[1]
            )
    else:
        r *= 0.69 if nm == "Cachos" else 0.81
        if nm == "Acabamento_têmporas":
            x0, y0, d0 = px(pts[:, 0]).T
            take = np.where((y0 > 218) & (y0 < 350) & (d0 > 315))[0]
            take = rng.choice(take, min(len(take), 360), replace=False)
            t = np.linspace(0, 1, pts.shape[1])[None, :, None]
            startp = pts[take, :1]
            fly = (
                startp
                + (pts[take] - startp) * [1.5, 1.35, 0.68]
                + t**2
                * rng.uniform([-0.008, -0.009, -0.008], [0.008, -0.002, 0.0002], (len(take), 1, 3))
            )
            strands("Fios soltos • testa", fly, r[take] * 0.56, hair)
    h.position_data.foreach_set("vector", pts.astype("f").ravel())
    h.attributes["radius"].data.foreach_set("value", r.astype("f").ravel())
# Gola vazada com duas dobras externas e abertura em V sob o queixo.
# Segunda camada curta para suavizar a passagem entre bigode, queixo e bochechas.
for o in [o for o in co.objects if o.name.startswith("Barba_Barba")]:
    h = o.data
    cnt = len(h.curves)
    p = np.empty((cnt, 4, 3), "f")
    h.position_data.foreach_get("vector", p.ravel())
    xr, yr, dr = px(p[:, 0]).T
    pr = 0.21 + 0.49 * weight(yr, 859, 120) * smooth((dr - 136) / 165)
    take = np.where(rng.random(cnt) < pr)[0]
    pp = p[take].copy()
    pp += rng.uniform(
        [-0.00047, -0.00034, -0.00052], [0.00047, 0.00034, 0.00052], (len(take), 1, 3)
    )
    pp[:, 0, 1] += 0.00032
    pp[:, :, 2] -= np.linspace(0, 0.00084, 4)
    strands(
        "Barba • transição",
        pp,
        rng.uniform(0.000042, 0.000079, (len(take), 1)) * [1, 0.96, 0.72, 0.08],
        barba,
    )
# Cílios superiores na borda externa da pálpebra.
for side, cx, sign in [("L", 750.5, 1), ("R", 464.5, -1)]:
    allp = px(get(head.evaluated_get(b.context.evaluated_depsgraph_get())))
    xx, yy, dd = allp.T
    roots = []
    for k in np.linspace(-37, 40, 114):
        near = allp[(abs(xx - cx - sign * k) < 3) & (yy < 527) & (yy > 482) & (dd > 397)]
        a = near[near[:, 1] > near[:, 1].max() - 3]
        roots.append([cx + sign * k, np.max(a[:, 1]) - 2.7, np.max(a[:, 2]) - 1.31])
    a = np.asarray(roots)
    for i in range(6):
        a[1:-1] = (a[:-2] + a[2:] + 2 * a[1:-1]) * 0.25
    n = len(a)
    t = np.linspace(0, 1, 6)[None, :, None]
    e = rng.uniform(11, 23, (n, 1, 1))
    k = (a[:, 0] - cx) / 42
    offset = np.c_[0.29 * k + 0.19 * sign, rng.normal(0.26, 0.12, n), rng.uniform(0.62, 1, n)][
        :, None
    ]
    pts = a[:, None] + rng.normal(0, 0.72, (n, 1, 3)) + e * (t * offset + t * t * [0, -0.45, 0])
    strands(
        "Cilios." + side,
        world(pts.reshape(-1, 3)).reshape(n, 6, 3),
        rng.uniform(0.000025, 0.000046, (n, 1)) * (1 - 0.97 * t[0, :, 0] ** 2),
        barba,
    )
coll = O["BLK_Gola"]
cloth = coll.users_collection[0]
old = coll.data


def geo(name, v, f, m, sub=1, o=None):
    me = b.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    if o is None:
        o = O.new(name, me)
        cloth.objects.link(o)
        if sub:
            mod = o.modifiers.new("Acabamento", "SUBSURF")
            mod.levels = sub
            mod.render_levels = sub
    else:
        o.data = me
    me.materials.append(m)
    for f in me.polygons:
        f.use_smooth = True
    return o


v = []
f = []
n = 112


def collarpt(a, rx, ry, z):
    cut = math.exp(-((math.sin(a) / 0.37) ** 2)) * max(math.cos(a), 0)
    front = max(0, math.cos(a))
    ripple = (0.0013 * math.sin(7 * a + z * 250) + 0.00095 * math.sin(15 * a - z * 186)) * (
        1 - cut
    )
    return (
        (rx + ripple) * math.sin(a),
        0.002 - (ry + ripple) * math.cos(a) - 0.006 * cut,
        z - 0.015 * front - 0.012 * cut + 0.0013 * math.sin(3 * a),
    )


profile = [
    (0.073, 0.074, 1.531),
    (0.076, 0.077, 1.556),
    (0.075, 0.076, 1.572),
    (0.077, 0.078, 1.575),
    (0.081, 0.080, 1.573),
    (0.082, 0.081, 1.571),
    (0.082, 0.081, 1.569),
    (0.081, 0.080, 1.567),
    (0.082, 0.081, 1.564),
    (0.082, 0.08, 1.554),
    (0.084, 0.082, 1.55),
    (0.086, 0.085, 1.546),
    (0.085, 0.084, 1.543),
    (0.083, 0.082, 1.54),
    (0.086, 0.084, 1.536),
    (0.095, 0.088, 1.531),
    (0.108, 0.092, 1.517),
    (0.111, 0.092, 1.51),
    (0.095, 0.081, 1.508),
    (0.078, 0.077, 1.516),
]
for j, r in enumerate(profile):
    for i in range(n):
        v.append(collarpt(i * 2 * math.pi / n, *r))
        ii = (i + 1) % n
        jj = (j + 1) % len(profile)
        f.append((j * n + i, j * n + ii, jj * n + ii, jj * n + i))
geo("Gola • malha dobrada", v, f, b.data.materials["MAT_BLK_Malha"], o=coll)
t = O["BLK_Camisa"]
p = get(t)
p[:, 2] -= smooth((p[:, 2] - 1.48) / 0.076) * (0.021 + 0.014 * smooth(-p[:, 1] / 0.053))
put(t, p)


# Abertura central e acabamento das fitas do zíper.
def box(name, x, y, z, dx, dy, dz, m):
    vs = []
    fs = []
    for a in [-1, 1]:
        for j, k in [(-1, -1), (-1, 1), (1, 1), (1, -1)]:
            vs.append((x + j * dx, y + k * dy, z + a * dz))
    fs = [(0, 1, 2, 3), (4, 5, 6, 7)] + [
        (i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)
    ]
    g = geo(name, vs, fs, m, 0)
    mod = g.modifiers.new("Arredondar", "BEVEL")
    mod.width = min(dx, dy, dz) * 0.47
    mod.segments = 3
    return g


t = O["BLK_Puxador"]
p = get(t)
p -= p.mean(0)
p *= np.array([0.68, 0.62, 0.71])
p += [0.001, -0.102, 1.509]
put(t, p)
rubber = b.data.materials["MAT_BLK_Junta"]
teeth = mat("Zíper • grafite", (0.112, 0.105, 0.094), 0.39, 0.39)[0]
for i in [-1, 1]:
    box("Viés", i * 0.0054, -0.093, 1.512, 0.0039, 0.003, 0.034, rubber)
    for k in range(16):
        box(
            "Dente",
            i * 0.00135,
            -0.096,
            1.502 + k * 0.0027 + i * 0.00054,
            0.0011,
            0.00145,
            0.00087,
            teeth,
        )
box("Cursor", 0, -0.098, 1.528, 0.0057, 0.003, 0.006, rubber)
s.render.filepath = "//renders/"
s["fase"] = "02 | Revisão de retrato 03.2"
s["Ambiente"] = (
    "Studio Small 08 | Sergej Majboroda, Poly Haven | CC0 | https://polyhaven.com/a/studio_small_08"
)
s["Origem"] = "Vértice 03.1 | MakeHuman hm08 e morfologia CC0 | Imagem 1 sintética"
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_depth = "16"
b.data.texts["LEIA_ME.txt"].from_string("""VÉRTICE   /   v03.2   /   FASE 02
Use F12 em Cycles para ver o retrato. A vista sólida serve para examinar a malha.
95 mm • f/4 • foco nos olhos • AgX • Studio Small 08 (Sergej Majboroda, Poly Haven, CC0).
O HDRI e a pigmentação de estudo estão incorporados. Para closes, mantenha o modo Experimental do Cycles e a subdivisão adaptativa.
Para examinar a lateral, orbite a vista. CTRL_Cabeca desloca rigidamente o conjunto para inspeção e inclui a base do pescoço. As poses seguem pendentes de rig.
A gola foi refeita para o retrato. O restante da roupa é um estudo e o corpo ainda não tem acabamento 4K.
Base humana MakeHuman CC0. A lista ARKIT_52 é de planejamento para a Fase 5.
""")
b.data.orphans_purge(do_recursive=True)
b.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
