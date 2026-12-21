"""Renders the homepage hero: a small model of a lake lot, lit by one key light.

Writes to docs/assets/ (or the folder given):
  hero-lakehouse.webp  the still image, with its ground shadow, on a transparent background
  hero-boat.webp       the boat on its own, cropped, so home.js can rock it
  hero-behind.webp     the same crop with no boat
  hero-water.webp      white where open water shows, so home.js can ripple it
It also prints the crop box and camera numbers that home.js needs (HERO_GEO).

Only needed when the model changes. Setup: pip install mitsuba trimesh scipy numpy pillow
Usage: python render.py [samples] [width] [output folder]
"""
import json
import sys
from pathlib import Path
import numpy as np
import trimesh
import mitsuba as mi
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter

try:
    mi.set_variant("llvm_ad_rgb")
    mi.load_dict({"type": "sphere"})
except Exception:
    mi.set_variant("scalar_rgb")
from mitsuba import ScalarTransform4f as T

SPP = int(sys.argv[1]) if len(sys.argv) > 1 else 512
W = int(sys.argv[2]) if len(sys.argv) > 2 else 1600
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(__file__).resolve().parents[2] / "docs/assets"
H = int(W * 0.8)
rng = np.random.default_rng(7)
parts: dict[str, list] = {}
prefix = ""  # set to "boat:" while the boat is being built


def lin(hexv):
    c = np.array([int(hexv[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).tolist()


def add(mat, mesh):
    mesh = mesh.copy()
    mesh.unmerge_vertices()  # flat shading keeps the crisp architectural-model look
    parts.setdefault(prefix + mat, []).append(mesh)


def rbox(mat, x0, x1, y0, y1, z0, z1, r=0.03, rot=None, at=None):
    """Box with softly rounded edges, so they catch the key light."""
    size = np.array([x1 - x0, y1 - y0, z1 - z0])
    r = min(r, size.min() * 0.45)
    s = trimesh.creation.icosphere(subdivisions=1, radius=r).vertices
    c = np.array([[a, b, d] for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]) * (size / 2 - r)
    m = trimesh.convex.convex_hull((c[:, None] + s[None]).reshape(-1, 3))
    if rot is not None:
        m.apply_transform(rot)
    m.apply_translation(np.array([x0 + x1, y0 + y1, z0 + z1]) / 2 if at is None else at)
    add(mat, m)


def cyl(mat, x, y, z0, z1, r, n=20):
    m = trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=n)
    m.apply_translation([x, y, (z0 + z1) / 2])
    add(mat, m)


def tube(mat, a, b, r):
    add(mat, trimesh.creation.cylinder(radius=r, segment=[a, b], sections=18))


def rock(x, y, z, r):
    m = trimesh.creation.icosphere(subdivisions=1, radius=r)
    m.vertices *= rng.uniform(0.72, 1.15, (len(m.vertices), 1)) * np.array([1.15, 1, 0.75])
    m.apply_transform(trimesh.transformations.rotation_matrix(rng.uniform(0, 6), [0, 0, 1]))
    m.apply_translation([x, y, z])
    add("rock", trimesh.convex.convex_hull(m))


def tree(x, y, h):
    cyl("bark", x, y, 0, h * 0.25, 0.07, 10)
    tiers = 5
    for i in range(tiers):
        f = i / tiers
        z = h * (0.14 + 0.72 * f)
        cone = trimesh.creation.cone(radius=h * 0.25 * (1 - f * 0.8), height=h * 0.34, sections=11)
        cone.vertices[:, :2] *= rng.uniform(0.9, 1.08, (len(cone.vertices), 1))
        cone.apply_transform(trimesh.transformations.rotation_matrix(rng.uniform(0, 6), [0, 0, 1]))
        cone.apply_translation([x, y, z])
        add("tree", cone)


# ---- ground: lawn at z=0, a cut-away edge below it, water surface at z=-0.45 ----
SH = 0.7  # shoreline x
rbox("soil", -5, SH, -3.8, 3.8, -1.5, -0.14, 0.05)
rbox("lawn", -5, SH, -3.8, 3.8, -0.16, 0.0, 0.05)
rbox("sand", SH - 0.1, 5, -3.8, 3.8, -1.5, -1.18, 0.05)
n = 150
gx, gy = np.meshgrid(np.linspace(SH - 0.05, 4.99, n), np.linspace(-3.79, 3.79, n), indexing="ij")
gz = -0.45 + 0.016 * np.sin(3.1 * gx + 1.3 * gy) + 0.012 * np.sin(5.3 * gy - 1.9 * gx + 1) + 0.008 * np.sin(9 * gx + 6 * gy)
idx = np.arange(n * n).reshape(n, n)
q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
top = trimesh.Trimesh(np.stack([gx, gy, gz], -1).reshape(-1, 3), np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), process=False)
parts["water"] = [top]
rbox("waterside", SH - 0.05, 4.99, -3.79, 3.79, -1.2, -0.485, 0.01)

# ---- seawall: capped stone blocks, with rip-rap at its foot ----
for i in range(12):
    y = -3.8 + i * 7.6 / 12
    rbox("stone", SH - 0.12, SH + 0.12, y + 0.012, y + 7.6 / 12 - 0.012, -1.2, 0.02, 0.03)
rbox("cap", SH - 0.18, SH + 0.18, -3.82, 3.82, 0.02, 0.11, 0.03)
for _ in range(34):
    y = rng.choice([rng.uniform(-3.6, -1.7), rng.uniform(1.2, 3.6)])
    rock(SH + 0.22 + rng.uniform(0, 0.3), y, -0.45 + rng.uniform(-0.04, 0.05), rng.uniform(0.1, 0.19))

# ---- house: clapboard walls, cedar roof, lit windows. Gable end faces the lake (+x) ----
X0, X1, Y0, Y1, WH, PK = -3.9, -1.0, -0.5, 2.3, 1.75, 3.25
ym = (Y0 + Y1) / 2
rbox("stone", X0 - 0.06, X1 + 0.06, Y0 - 0.06, Y1 + 0.06, 0, 0.16, 0.02)
rows = 11
for i in range(rows):
    z = 0.16 + i * (WH - 0.16) / rows
    rbox("wall", X0, X1, Y0, Y1, z, z + (WH - 0.16) / rows - 0.018, 0.012)
rbox("wall", X0 + 0.02, X1 - 0.02, Y0 + 0.02, Y1 - 0.02, 0.16, WH, 0.01)
g = np.array([[x, y, z] for x in (X0 + 0.02, X1 - 0.02) for y, z in ((Y0 + 0.02, WH - 0.02), (Y1 - 0.02, WH - 0.02), (ym, PK - 0.06))])
add("wall", trimesh.convex.convex_hull(g))
ang = np.arctan2(PK - WH, ym - Y0)
sl = np.hypot(PK - WH, ym - Y0) + 0.42
for side in (-1, 1):
    R = trimesh.transformations.rotation_matrix(-side * ang, [1, 0, 0])
    along = np.array([0, side * np.cos(ang), -np.sin(ang)])
    normal = np.array([0, side * np.sin(ang), np.cos(ang)])
    ridge = np.array([(X0 + X1) / 2, ym, PK])
    courses = 12
    for c in range(courses):
        d = (c + 0.5) * sl / courses
        L = X1 - X0 + 0.56
        tilt = R @ trimesh.transformations.rotation_matrix(-side * 0.09, [1, 0, 0])
        cuts = np.linspace(-L / 2, L / 2, 17)
        if c % 2:  # stagger every other course, as shingles are laid
            cuts = np.concatenate([[-L / 2], (cuts[1:] + cuts[:-1]) / 2, [L / 2]])
        for u0, u1 in zip(cuts[:-1], cuts[1:]):
            at = ridge + along * d + normal * (0.05 + rng.uniform(0, 0.012)) + np.array([(u0 + u1) / 2, 0, 0])
            rbox(rng.choice(["cedar", "cedar", "cedar2", "cedar3"]), u0 + 0.006, u1 - 0.006,
                 -sl / courses / 2 - 0.02, sl / courses / 2 + 0.02, -0.03, 0.03, 0.01, tilt, at)
    for xe in (X0 - 0.27, X1 + 0.27):  # white rake boards
        rbox("trim", -0.035, 0.035, -sl / 2, sl / 2, -0.07, 0.07, 0.012, R, np.array([xe, ym, PK]) + along * sl / 2 - normal * 0.02)
rbox("cedar2", X0 - 0.28, X1 + 0.28, ym - 0.07, ym + 0.07, PK + 0.03, PK + 0.12, 0.03)
rbox("stone", -3.35, -2.95, ym + 0.35, ym + 0.75, 2.2, 3.75, 0.03)
rbox("cap", -3.41, -2.89, ym + 0.29, ym + 0.81, 3.75, 3.83, 0.02)


def win_front(xc, zc, w, h):  # on the -y wall
    rbox("trim", xc - w / 2 - 0.06, xc + w / 2 + 0.06, Y0 - 0.05, Y0 + 0.03, zc - h / 2 - 0.06, zc + h / 2 + 0.06, 0.012)
    rbox("glow", xc - w / 2, xc + w / 2, Y0 - 0.06, Y0, zc - h / 2, zc + h / 2, 0.005)
    rbox("trim", xc - 0.018, xc + 0.018, Y0 - 0.075, Y0, zc - h / 2, zc + h / 2, 0.005)
    rbox("trim", xc - w / 2, xc + w / 2, Y0 - 0.075, Y0, zc - 0.018, zc + 0.018, 0.005)


def win_lake(yc, zc, w, h, bars=True):  # on the +x gable
    rbox("trim", X1 - 0.03, X1 + 0.05, yc - w / 2 - 0.06, yc + w / 2 + 0.06, zc - h / 2 - 0.06, zc + h / 2 + 0.06, 0.012)
    rbox("glow", X1, X1 + 0.06, yc - w / 2, yc + w / 2, zc - h / 2, zc + h / 2, 0.005)
    if bars:
        rbox("trim", X1, X1 + 0.075, yc - 0.018, yc + 0.018, zc - h / 2, zc + h / 2, 0.005)


win_front(-3.25, 1.02, 0.55, 0.72)
win_front(-1.62, 1.02, 0.55, 0.72)
rbox("trim", -2.75, -2.13, Y0 - 0.05, Y0 + 0.03, 0.16, 1.5, 0.012)
rbox("door", -2.69, -2.19, Y0 - 0.07, Y0, 0.18, 1.44, 0.01)
rbox("stone", -2.85, -2.03, Y0 - 0.5, Y0, 0, 0.12, 0.02)
for yc in (0.28, 0.9, 1.52):
    win_lake(yc, 0.92, 0.5, 1.2, False)
win_lake(ym, 2.22, 0.5, 0.5)

# ---- lake-side deck, stepping stones and a fire ring ----
for i in range(8):
    rbox("cedar", -0.98 + i * 0.125, -0.87 + i * 0.125, -0.3, 2.1, 0.06, 0.13, 0.01)
for x, y in ((-2.35, -1.3), (-1.75, -1.55), (-1.1, -1.5), (-0.45, -1.3), (0.15, -1.05)):
    add("stone", trimesh.creation.cylinder(radius=0.21, height=0.06, sections=9,
                                           transform=trimesh.transformations.translation_matrix([x, y, 0.02])))
for a in np.linspace(0, 2 * np.pi, 9)[:-1]:
    rock(-1.5 + 0.3 * np.cos(a), -2.75 + 0.3 * np.sin(a), 0.05, 0.11)
for x, y, h in ((-4.35, 3.1, 3.7), (-3.2, 3.25, 3.1), (-4.5, -1.0, 2.7), (-4.35, -2.75, 3.2), (-3.35, -3.2, 2.1), (-0.35, 3.15, 2.5)):
    tree(x, y, h)

# ---- pier with posts, an L at the end, and a pontoon boat ----
PY = -0.9
for i in range(25):
    rbox("deck", 0.75 + i * 0.145, 0.75 + i * 0.145 + 0.128, PY - 0.32, PY + 0.32, 0.0, 0.055, 0.01)
for i in range(9):
    rbox("deck", 3.4, 4.38, PY + 0.34 + i * 0.145, PY + 0.34 + i * 0.145 + 0.128, 0.0, 0.055, 0.01)
for x in (1.4, 2.4, 3.4, 4.3):
    for y in (PY - 0.36, PY + 0.36):
        cyl("post", x, y, -1.2, 0.3, 0.045, 14)
for x in (3.42, 4.36):
    cyl("post", x, PY + 1.62, -1.2, 0.3, 0.045, 14)
prefix = "boat:"
bx0, bx1, by = 1.45, 3.3, PY - 1.35
for dy in (-0.36, 0.36):
    tube("metal", [bx0, by + dy, -0.36], [bx1, by + dy, -0.36], 0.14)
    nose = trimesh.creation.cone(radius=0.14, height=0.3, sections=18)
    nose.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
    nose.apply_translation([bx1, by + dy, -0.36])
    add("metal", nose)
rbox("trim", bx0 - 0.02, bx1 + 0.08, by - 0.52, by + 0.52, -0.21, -0.13, 0.02)
rbox("wall", bx0, bx1 - 0.1, by - 0.5, by - 0.45, -0.13, 0.13, 0.01)
rbox("wall", bx0, bx1 - 0.1, by + 0.45, by + 0.5, -0.13, 0.13, 0.01)
rbox("wall", bx1 - 0.14, bx1 - 0.09, by - 0.5, by + 0.5, -0.13, 0.13, 0.01)
rbox("cream", bx0 + 0.05, bx0 + 0.5, by - 0.42, by + 0.42, -0.13, 0.05, 0.04)
rbox("cream", bx1 - 0.5, bx1 - 0.18, by - 0.42, by - 0.1, -0.13, 0.05, 0.04)
for x in (bx0 + 0.15, bx0 + 1.1):
    for dy in (-0.45, 0.45):
        cyl("metal", x, by + dy, -0.1, 0.72, 0.016, 8)
rbox("ochre", bx0 + 0.02, bx0 + 1.24, by - 0.54, by + 0.54, 0.7, 0.76, 0.03)
prefix = ""

MATS = {
    "soil": ("#8A6A45", .9), "lawn": ("#738C70", .95), "sand": ("#CDB68E", .9), "stone": ("#A9A396", .8), "cap": ("#D5CDBC", .7),
    "rock": ("#8E8B84", .85), "wall": ("#2C4658", .6), "cedar": ("#B07434", .65), "cedar2": ("#A2692E", .65), "cedar3": ("#BB7F3E", .65), "trim": ("#F4EEE1", .5),
    "door": ("#C88A2B", .45), "tree": ("#4F6B57", .9), "bark": ("#5E4630", .9), "deck": ("#CF9A4B", .6), "post": ("#6E5232", .7),
    "metal": ("#C9CDD0", .3), "cream": ("#EFE9DC", .7), "ochre": ("#C88A2B", .7),
    "water": ("#24506A", .12), "waterside": ("#2F5A72", .35),
}


FILL = np.array([0.20, 0.225, 0.26])
EYE, AT, FOV = np.array([23, -36, 25.0]), np.array([0.13, -0.21, 0.62]), 18.2


def scene(ground=False, boat=True, masks=False):
    s = {
        "type": "scene",
        "integrator": {"type": "path", "max_depth": 2 if masks else 7},
        "sensor": {
            "type": "perspective", "fov": FOV, "fov_axis": "x",
            "to_world": T().look_at(origin=EYE.tolist(), target=AT.tolist(), up=[0, 0, 1]),
            "sampler": {"type": "independent", "sample_count": 32},
            "film": {"type": "hdrfilm", "width": W, "height": H, "pixel_format": "rgb", "rfilter": {"type": "gaussian"}},
        },
    }
    if not masks:
        # the one key light: a warm sun, high on the left
        s["key"] = {"type": "directional", "direction": [0.80, 0.42, -0.92], "irradiance": {"type": "rgb", "value": [3.0, 2.72, 2.3]}}
        # faint sky fill, so the shadow side keeps its shape; it casts no visible shadow of its own
        s["fill"] = {"type": "constant", "radiance": {"type": "rgb", "value": FILL.tolist()}}
    for name, ms in parts.items():
        is_boat, mat = name.startswith("boat:"), name.split(":")[-1]
        if is_boat and not boat:
            continue
        mesh = trimesh.util.concatenate(ms) if len(ms) > 1 else ms[0]
        f = f"/tmp/hero_{name.replace(':', '_')}.ply"
        mesh.export(f)
        node = {"type": "ply", "filename": f, "face_normals": mat != "water"}
        black = {"type": "diffuse", "reflectance": {"type": "rgb", "value": 0.0}}
        if masks:  # red = boat, green = water surface, blue = any part of the model
            node["bsdf"] = {"type": "twosided", "b": black}
            node["emitter"] = {"type": "area", "radiance": {"type": "rgb", "value": [float(is_boat), float(mat == "water"), 1.0]}}
        elif mat == "glow":
            node["bsdf"] = black
            node["emitter"] = {"type": "area", "radiance": {"type": "rgb", "value": [1.15, 0.62, 0.17]}}
        else:
            col, rough = MATS[mat]
            node["bsdf"] = {"type": "twosided", "b": {"type": "principled", "base_color": {"type": "rgb", "value": lin(col)},
                                                      "roughness": rough, "specular": 0.5, "metallic": 0.6 if mat == "metal" else 0.0}}
        s[name.replace(":", "_")] = node
    if ground:
        s["ground"] = {"type": "rectangle", "to_world": T().translate([0, 0, -1.5]).scale(200),
                       "bsdf": {"type": "diffuse", "reflectance": {"type": "rgb", "value": lin("#EFE9DC")}}}
    return mi.load_dict(s)


def render(spp=SPP, **kw):
    sc, acc, passes = scene(**kw), 0, max(1, round(spp / 32))
    for k in range(passes):  # small passes keep memory flat
        acc = acc + np.array(mi.render(sc, spp=32, seed=k))
    return acc / passes


def srgb(c):
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)


def composite(img, m, shadow):
    """Model over its own ground shadow, on transparent. Returns straight-alpha RGBA, 0 to 1."""
    model = np.clip(img - (1 - m)[..., None] * FILL, 0, None) / np.maximum(m, 1e-4)[..., None]
    col = np.clip(srgb(np.clip(model, 0, 1)), 0, 1)
    ink = np.array([0x1F, 0x30, 0x3D]) / 255
    a_sh = (1 - m) * shadow * 0.85
    alpha = m + a_sh
    return np.dstack([(col * m[..., None] + ink * a_sh[..., None]) / np.maximum(alpha, 1e-4)[..., None], alpha])


def save(name, arr, **kw):
    a = (arr * 255 + 0.5).clip(0, 255).astype(np.uint8)
    Image.fromarray(a).save(OUT / name, method=6, **kw)
    print(name, a.shape, (OUT / name).stat().st_size // 1024, "KB")


masks = np.clip(render(max(64, SPP // 4), masks=True), 0, 1)
is_boat, water, m = masks[..., 0], masks[..., 1], masks[..., 2]
m_empty = np.clip(render(max(64, SPP // 4), masks=True, boat=False), 0, 1)[..., 2]
lum = render(ground=True)[..., :3].mean(-1)
S = np.clip(lum / np.median(lum[:, : W // 40]), 0, 1)
clean = m < 0.002  # pixels that show only ground: carry their shadow under the model's edge
ii = distance_transform_edt(~clean, return_distances=False, return_indices=True)
shadow = gaussian_filter(np.clip((1 - S[tuple(ii)] - 0.04) / 0.96, 0, 1), W / 1200)
yy, xx = np.mgrid[0:H, 0:W]
shadow *= np.clip(np.minimum.reduce([xx, W - 1 - xx, yy, H - 1 - yy]) / (W * 0.04), 0, 1)

lit = render()
still = composite(lit, m, shadow)
save("hero-lakehouse.webp", still, quality=84)

pad = W // 60
by_, bx_ = np.where(is_boat > 0.02)
x0, x1, y0, y1 = bx_.min() - pad, bx_.max() + pad, by_.min() - pad, by_.max() + pad
crop = (slice(y0, y1), slice(x0, x1))
save("hero-boat.webp", np.dstack([still[..., :3], is_boat])[crop], quality=86)
# keep the boat's own shadow and reflection outside its outline, and open water inside it
grown = gaussian_filter((is_boat > 0.02).astype(float), 2) > 0.05
empty = composite(render(boat=False), m_empty, shadow)
save("hero-behind.webp", np.where(grown[..., None], empty, still)[crop], quality=86)
save("hero-water.webp", np.clip(water + is_boat, 0, 1), quality=80)

# pixel (0..1, y down) to a point on the water: ray = M @ [u, v, 1], then intersect z = -0.45
fwd = (AT - EYE) / np.linalg.norm(AT - EYE)
right = np.cross(fwd, [0, 0, 1])
right /= np.linalg.norm(right)
up = np.cross(right, fwd)
t = np.tan(np.radians(FOV / 2))
M = np.stack([2 * t * right, -2 * t * H / W * up, fwd - t * right + t * H / W * up], 1)
K = -0.45 - EYE[2]  # world xy = EYE.xy + K * ray.xy / ray.z
Hm = np.stack([EYE[0] * M[2] + K * M[0], EYE[1] * M[2] + K * M[1], M[2]])
ys, xs = np.where(m > 0.5)
print("model box", *(round(float(v), 3) for v in (xs.min() / W, xs.max() / W, ys.min() / H, ys.max() / H)))
print("HERO_GEO", json.dumps({"boat": [round(float(v), 5) for v in (x0 / W, y0 / H, (x1 - x0) / W, (y1 - y0) / H)],
                              "plane": np.round(Hm.T.ravel(), 5).tolist()}))
