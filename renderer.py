import io
import math
import random
import cairo

W, H = 800, 640
GROUND_Y = 500


# ---------- util warna & kurva ----------
def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

def mix(c1, c2, t):                       # color blending linear
    return tuple(a + (b - a) * t for a, b in zip(c1, c2))

def darker(c, f=0.78):
    return tuple(v * f for v in c)

def qpoint(p0, p1, p2, t):                # titik pada Bezier kuadratik
    u = 1 - t
    return (u*u*p0[0] + 2*u*t*p1[0] + t*t*p2[0], u*u*p0[1] + 2*u*t*p1[1] + t*t*p2[1])

def qangle(p0, p1, p2, t):                # sudut rotasi node searah garis singgung kurva
    dx = 2*(1-t)*(p1[0]-p0[0]) + 2*t*(p2[0]-p1[0])
    dy = 2*(1-t)*(p1[1]-p0[1]) + 2*t*(p2[1]-p1[1])
    return math.atan2(dx, -dy)

def quad_to_cubic(ctx, p0, p1, p2):
    ctx.curve_to(p0[0] + 2/3*(p1[0]-p0[0]), p0[1] + 2/3*(p1[1]-p0[1]),
                 p2[0] + 2/3*(p1[0]-p2[0]), p2[1] + 2/3*(p1[1]-p2[1]), p2[0], p2[1])


# ---------- Node dasar (scene graph) ----------
class Node:
    def __init__(self, name, tx=0.0, ty=0.0, rot=0.0, sx=1.0, sy=1.0):
        self.name, self.tx, self.ty, self.rot, self.sx, self.sy = name, tx, ty, rot, sx, sy
        self.children = []

    def add(self, child):
        self.children.append(child)
        return child

    def draw_self(self, ctx):
        pass

    def render(self, ctx):
        ctx.save()
        ctx.translate(self.tx, self.ty)      # Translasi
        ctx.rotate(self.rot)                 # Rotasi
        ctx.scale(self.sx, self.sy)          # Scaling
        self.draw_self(ctx)
        for c in self.children:              # anak mewarisi transformasi induk
            c.render(ctx)
        ctx.restore()

    def tree(self, prefix="", last=True, root=True):
        line = self.name if root else prefix + ("└── " if last else "├── ") + self.name
        out = [line]
        np_ = "" if root else prefix + ("    " if last else "│   ")
        for i, c in enumerate(self.children):
            out += c.tree(np_, i == len(self.children) - 1, False)
        return out

    def summary(self):
        """Ringkasan pohon: node berulang dengan nama sama digabung (x N)."""
        def walk(n, prefix, last, root):
            lines = [n.name if root else prefix + ("└── " if last else "├── ") + n.name]
            np_ = "" if root else prefix + ("    " if last else "│   ")
            groups, order = {}, []
            for c in n.children:
                if c.name not in groups:
                    groups[c.name] = []
                    order.append(c.name)
                groups[c.name].append(c)
            for i, nm in enumerate(order):
                g = groups[nm]
                sub = walk(g[0], np_, i == len(order) - 1, False)
                if len(g) > 1:
                    sub[0] += f"  (x{len(g)})"
                lines += sub
            return lines
        return walk(self, "", True, True)


# ---------- Komponen tanaman ----------
class Akar(Node):
    def __init__(self, count, length, rng):
        super().__init__("Akar")
        self.roots = []
        for i in range(count):
            a = (i - (count - 1) / 2) / max(count - 1, 1) * 1.9 + rng.uniform(-.1, .1)
            L = length * rng.uniform(.6, 1.0)
            end = (math.sin(a) * L * .75, math.cos(a) * L)
            ctrl = (math.sin(a) * L * .2 + rng.uniform(-12, 12), L * .5)
            self.roots.append((ctrl, end))

    def draw_self(self, ctx):
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for ctrl, end in self.roots:
            for w, col in ((3.2, (0.93, 0.87, 0.72)), (1.4, (0.78, 0.68, 0.5))):
                ctx.set_source_rgb(*col)
                ctx.set_line_width(w)
                ctx.move_to(0, 0)
                quad_to_cubic(ctx, (0, 0), ctrl, end)
                ctx.stroke()
            # akar rambut (garis pendek)
            for t, s in ((.45, 1), (.7, -1), (.9, 1)):
                px, py = qpoint((0, 0), ctrl, end, t)
                ctx.set_line_width(1.1)
                ctx.move_to(px, py)
                ctx.line_to(px + s * 14, py + 12)
                ctx.stroke()


class Batang(Node):
    def __init__(self, name, height, bend, width, color, **kw):
        super().__init__(name, **kw)
        self.h, self.bend, self.width, self.color = height, bend, width, color
        self.p0, self.p1, self.p2 = (0, 0), (0, -height * .5), (bend, -height)

    def point(self, t):
        return qpoint(self.p0, self.p1, self.p2, t)

    def angle(self, t):
        return qangle(self.p0, self.p1, self.p2, t)

    def draw_self(self, ctx):
        g = cairo.LinearGradient(0, 0, 0, -self.h)       # color blending
        g.add_color_stop_rgb(0, *darker(self.color, .7))
        g.add_color_stop_rgb(1, *self.color)
        ctx.set_source(g)
        ctx.set_line_width(self.width)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(0, 0)
        quad_to_cubic(ctx, self.p0, self.p1, self.p2)
        ctx.stroke()


class Daun(Node):
    def __init__(self, length, width, arch, c_base, c_tip, **kw):
        super().__init__("Daun", **kw)
        self.L, self.w, self.arch, self.cb, self.ct = length, width, arch, c_base, c_tip

    def draw_self(self, ctx):
        L, w, a = self.L, self.w, self.arch
        ctx.move_to(0, 0)
        ctx.curve_to(w, -L*.25, a*.6 + w*.6, -L*.7, a, -L)          # sisi kanan (kurva)
        ctx.curve_to(a*.6 - w*.6, -L*.7, -w, -L*.25, 0, 0)          # sisi kiri
        ctx.close_path()
        g = cairo.LinearGradient(0, 0, a, -L)
        g.add_color_stop_rgb(0, *self.cb)
        g.add_color_stop_rgb(1, *self.ct)
        ctx.set_source(g)
        ctx.fill_preserve()
        ctx.set_source_rgba(*darker(self.cb, .7), .8)
        ctx.set_line_width(1)
        ctx.stroke()
        ctx.set_source_rgba(*darker(self.cb, .75), .7)               # tulang daun
        ctx.set_line_width(1.2)
        ctx.move_to(0, 0)
        ctx.curve_to(a*.1, -L*.3, a*.5, -L*.75, a, -L)
        ctx.stroke()


class Bulir(Node):
    def __init__(self, size, color, **kw):
        super().__init__("Bulir Padi", **kw)
        self.size, self.color = size, color

    def draw_self(self, ctx):
        r = self.size
        ctx.save()
        ctx.scale(.45, 1)                       # lingkaran -> elips
        ctx.arc(0, 0, r, 0, 2 * math.pi)
        ctx.restore()
        g = cairo.RadialGradient(-r*.12, -r*.35, 1, 0, 0, r*.9)
        g.add_color_stop_rgb(0, *mix(self.color, (1, 1, 1), .35))
        g.add_color_stop_rgb(1, *self.color)
        ctx.set_source(g)
        ctx.fill_preserve()
        ctx.set_source_rgba(*darker(self.color, .6), .85)
        ctx.set_line_width(.9)
        ctx.stroke()


class Cabang(Node):
    def __init__(self, length, sag_xy, grains, gsize, ripe, c_green, c_gold, rng, **kw):
        super().__init__("Cabang Malai", **kw)
        self.p0, self.p2 = (0, 0), (sag_xy[0], -length + sag_xy[1])
        self.p1 = (self.p2[0] * .3, self.p2[1] * .55)
        self.col = mix(c_green, c_gold, ripe)
        for j in range(grains):
            t = .25 + .75 * j / max(grains - 1, 1)
            px, py = qpoint(self.p0, self.p1, self.p2, t)
            ang = qangle(self.p0, self.p1, self.p2, t)
            side = 1 if j % 2 == 0 else -1
            off = gsize * .45 * side
            gc = mix(c_green, c_gold, min(1, max(0, ripe + rng.uniform(-.08, .08))))
            self.add(Bulir(gsize, gc, tx=px + off * math.cos(ang), ty=py + off * math.sin(ang),
                           rot=ang + side * .12))

    def draw_self(self, ctx):
        ctx.set_source_rgb(*darker(self.col, .8))
        ctx.set_line_width(1.6)
        ctx.move_to(0, 0)
        quad_to_cubic(ctx, self.p0, self.p1, self.p2)
        ctx.stroke()


class Malai(Node):
    def __init__(self, cfg, base_world_rot, rng, c_green, c_gold, **kw):
        super().__init__("Malai", **kw)
        L, droop, ripe = cfg["length"], cfg["droop"], cfg["ripe"]
        self.col = mix(c_green, c_gold, ripe)
        steps, turn = 24, droop * 1.9                 # merunduk = total belokan rachis
        self.pts, ds = [(0.0, 0.0)], L / steps
        for i in range(1, steps + 1):                 # integrasi polyline sepanjang rachis
            hd = turn * (i / steps) ** 1.4
            x, y = self.pts[-1]
            self.pts.append((x + ds * math.sin(hd), y - ds * math.cos(hd)))
        n = cfg["branches"]
        gsize = 7.5 if ripe < .5 else 8.5
        for k in range(n + 1):
            t = .22 + .78 * k / n
            idx = min(steps, int(t * steps))
            hd = turn * (idx / steps) ** 1.4
            side = 0 if k == n else (1 if k % 2 == 0 else -1)
            brot = side * .62
            blen = L * (.5 - .25 * t) if side else L * .3
            world = base_world_rot + hd + brot       # sudut absolut -> arah gravitasi lokal
            sag = droop * blen * .45
            sag_xy = (sag * math.sin(world), sag * math.cos(world))
            px, py = self.pts[idx]
            self.add(Cabang(blen, sag_xy, cfg["grains"], gsize, ripe, c_green, c_gold, rng,
                            tx=px, ty=py, rot=hd + brot))

    def draw_self(self, ctx):
        ctx.set_source_rgb(*darker(self.col, .78))
        ctx.set_line_width(2.4)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(*self.pts[0])
        for p in self.pts[1:]:
            ctx.line_to(*p)
        ctx.stroke()


def build_stem_with_leaves(name, p, height, bend, rng, side_bias, n_leaves, leaf_scale, **kw):
    stem = Batang(name, height, bend, p["stem_width"] * leaf_scale, hexrgb(p["stem"]), **kw)
    cb, ct = hexrgb(p["leaf_base"]), hexrgb(p["leaf_tip"])
    for i in range(n_leaves):
        t = .1 + .62 * i / max(n_leaves - 1, 1)
        side = side_bias * (1 if i % 2 == 0 else -1)
        px, py = stem.point(t)
        L = height * p["leaf_len"] * (1.15 - .6 * t) * rng.uniform(.92, 1.05)
        rot = side * (.38 + .5 * t + rng.uniform(-.06, .06))
        stem.add(Daun(L, p["leaf_w"] * leaf_scale, side * L * .32, cb, ct, tx=px, ty=py, rot=rot))
    return stem


def build_scene(cfg, scale=1.0, center_x=None):
    """Membangun scene graph tanaman dari parameter (Procedural Modeling).

    ``scale`` diterapkan pada batang utama dan anakan sehingga daun serta malai
    mewarisi transformasi melalui hierarki Scene Graph. Renderer fase lama tetap
    memakai nilai default 1.0 dan posisi tengah kanvas yang sama.
    """
    p = cfg["params"]
    rng = random.Random(p["seed"])
    root = Node("Tanaman Padi (Root)", tx=W / 2 if center_x is None else center_x, ty=GROUND_Y)
    root.add(Akar(p["roots"], p["root_len"], rng))

    c_green, c_gold = hexrgb("#9cc24e"), hexrgb("#e2b52b")
    main = build_stem_with_leaves("Batang Utama", p, p["height"], p["bend"], rng, 1,
                                  p["leaves"], 1.0)
    main.sx = scale
    main.sy = scale
    root.add(main)
    if p["panicle"]:
        t_ang = main.angle(1.0)
        ex, ey = main.point(1.0)
        main.add(Malai(p["panicle"], t_ang, rng, c_green, c_gold, tx=ex, ty=ey, rot=t_ang))

    for i in range(p["tillers"]):                    # anakan
        side = 1 if i % 2 == 0 else -1
        rank = i // 2
        ang = side * (.22 + .2 * rank)
        h = p["height"] * p["tiller_h"] * (1 - .1 * rank)
        til = Node("Anakan", tx=side * (10 + 12 * rank), ty=2, rot=ang, sx=scale, sy=scale)
        stem = build_stem_with_leaves("Batang Anakan", p, h, side * p["bend"] * .8, rng, side, 3, .8)
        til.add(stem)
        if p["panicle"]:
            pc = dict(p["panicle"], length=p["panicle"]["length"] * .75, branches=4, grains=4)
            a2 = stem.angle(1.0)
            ex, ey = stem.point(1.0)
            stem.add(Malai(pc, ang + a2, rng, c_green, c_gold, tx=ex, ty=ey, rot=a2))
        root.add(til)
    return root


# ---------- Latar & render ----------
def draw_background(ctx):
    g = cairo.LinearGradient(0, 0, 0, GROUND_Y)
    g.add_color_stop_rgb(0, .55, .80, .95)
    g.add_color_stop_rgb(1, .93, .97, .90)
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    ctx.set_source_rgba(1, .95, .6, .9)
    ctx.arc(660, 100, 42, 0, 2 * math.pi)
    ctx.fill()
    g = cairo.LinearGradient(0, GROUND_Y, 0, H)
    g.add_color_stop_rgb(0, .45, .33, .22)
    g.add_color_stop_rgb(1, .27, .19, .12)
    ctx.set_source(g)
    ctx.rectangle(0, GROUND_Y, W, H - GROUND_Y)
    ctx.fill()


def draw_water(ctx):
    ctx.set_source_rgba(.55, .78, .9, .45)
    ctx.rectangle(0, GROUND_Y - 6, W, 14)
    ctx.fill()


def render_png(cfg):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)     # 1. canvas
    ctx = cairo.Context(surface)                                # 2. context
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    draw_background(ctx)
    root = build_scene(cfg)
    root.render(ctx)                                            # 3-6. gambar + transformasi + warna
    draw_water(ctx)
    buf = io.BytesIO()
    surface.write_to_png(buf)                                   # 7. output PNG
    return buf.getvalue(), root.summary()


# ---------- Kanvas khusus fitur "Cek Padimu" ----------
CHECK_PIXELS_PER_CM = 2.6
CHECK_PLANT_CENTER_X = 470
RULER_X = 88


def _set_font(ctx, size=13, bold=False):
    weight = cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(size)


def _draw_irrigation_fill(ctx, water_cm):
    """Gambar bidang genangan transparan sebagai bagian lingkungan scene."""
    if water_cm <= 0:
        return
    depth_px = water_cm * 7.0
    top = GROUND_Y - depth_px
    ctx.set_source_rgba(0.30, 0.66, 0.83, 0.36)
    ctx.rectangle(0, top, W, depth_px)
    ctx.fill()


def _draw_bounding_box(ctx):
    ctx.save()
    ctx.set_dash([6, 5])
    ctx.set_line_width(1.3)
    ctx.set_source_rgba(0.12, 0.38, 0.19, 0.62)
    ctx.rectangle(220, 88, 520, 470)
    ctx.stroke()
    ctx.set_dash([])
    _set_font(ctx, 11, True)
    ctx.set_source_rgba(0.12, 0.38, 0.19, 0.9)
    ctx.move_to(238, 80)
    ctx.show_text("COORDINATE SPACE / BOUNDING BOX")
    ctx.restore()


def _draw_ruler(ctx, height_cm):
    """Penggaris virtual 0–120 cm; satu cm direpresentasikan oleh 2,6 piksel."""
    top_y = GROUND_Y - 120 * CHECK_PIXELS_PER_CM
    ctx.save()
    ctx.set_line_width(2)
    ctx.set_source_rgb(0.22, 0.31, 0.22)
    ctx.move_to(RULER_X, top_y)
    ctx.line_to(RULER_X, GROUND_Y + 2)
    ctx.stroke()

    _set_font(ctx, 11)
    for cm in range(0, 121, 10):
        y = GROUND_Y - cm * CHECK_PIXELS_PER_CM
        tick = 18 if cm % 20 == 0 else 10
        ctx.set_line_width(1.2 if cm % 20 == 0 else 0.8)
        ctx.move_to(RULER_X - tick / 2, y)
        ctx.line_to(RULER_X + tick / 2, y)
        ctx.stroke()
        ctx.set_source_rgb(0.20, 0.29, 0.20)
        ctx.move_to(38, y + 4)
        ctx.show_text(str(cm))

    # Garis penunjuk tinggi aktual dari penggaris menuju ruang tanaman.
    y_height = GROUND_Y - height_cm * CHECK_PIXELS_PER_CM
    ctx.set_dash([5, 4])
    ctx.set_line_width(1.8)
    ctx.set_source_rgb(0.13, 0.45, 0.20)
    ctx.move_to(RULER_X + 13, y_height)
    ctx.line_to(285, y_height)
    ctx.stroke()
    ctx.set_dash([])

    label = f"Tinggi: {height_cm:g} cm"
    _set_font(ctx, 13, True)
    ext = ctx.text_extents(label)
    label_w = ext.width + 18
    label_x = 105
    label_y = max(25, y_height - 29)
    ctx.set_source_rgba(1, 1, 1, 0.88)
    ctx.rectangle(label_x, label_y, label_w, 22)
    ctx.fill()
    ctx.set_source_rgb(0.13, 0.39, 0.18)
    ctx.move_to(label_x + 9, label_y + 15)
    ctx.show_text(label)
    ctx.restore()


def _draw_water_annotation(ctx, water_cm, water_label):
    """Garis batas muka air atau anotasi pengeringan untuk fase matang."""
    ctx.save()
    if water_cm > 0:
        depth_px = water_cm * 7.0
        y = GROUND_Y - depth_px
        ctx.set_line_width(2.2)
        ctx.set_source_rgb(0.12, 0.48, 0.72)
        ctx.move_to(295, y)
        ctx.line_to(W - 28, y)
        ctx.stroke()
        label_y = max(18, y - 25)
        label_x = 610
        _set_font(ctx, 12, True)
        ext = ctx.text_extents(water_label)
        box_w = min(178, ext.width + 16)
        ctx.set_source_rgba(1, 1, 1, 0.88)
        ctx.rectangle(label_x, label_y, box_w, 21)
        ctx.fill()
        ctx.set_source_rgb(0.08, 0.36, 0.57)
        ctx.move_to(label_x + 8, label_y + 14)
        ctx.show_text(water_label)
    else:
        _set_font(ctx, 13, True)
        label = "LAHAN DIKERINGKAN"
        ext = ctx.text_extents(label)
        x = W - ext.width - 36
        y = GROUND_Y - 18
        ctx.set_source_rgba(1, 1, 1, 0.88)
        ctx.rectangle(x - 8, y - 16, ext.width + 16, 23)
        ctx.fill()
        ctx.set_source_rgb(0.48, 0.30, 0.13)
        ctx.move_to(x, y)
        ctx.show_text(label)
        # Garis pendek tanah kering sebagai simbol draining.
        ctx.set_line_width(1.3)
        ctx.set_source_rgb(0.48, 0.30, 0.13)
        for x0 in range(300, 710, 34):
            ctx.move_to(x0, GROUND_Y + 5)
            ctx.line_to(x0 + 12, GROUND_Y + 9)
            ctx.stroke()
    ctx.restore()


def render_check_png(cfg, height_cm, water_cm, water_label, show_bbox=False):
    """Render tanaman dinamis, penggaris cm, dan rekomendasi tinggi air.

    Scene Graph tanaman yang sama dipakai ulang. Skala seragam diterapkan pada
    node batang utama/anakan; seluruh daun dan malai mewarisi transformasinya.
    """
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surface)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)

    draw_background(ctx)
    _draw_irrigation_fill(ctx, water_cm)

    base_height = float(cfg["params"]["height"])
    target_height_px = height_cm * CHECK_PIXELS_PER_CM
    scale = target_height_px / base_height
    root = build_scene(cfg, scale=scale, center_x=CHECK_PLANT_CENTER_X)

    if show_bbox:
        _draw_bounding_box(ctx)
    root.render(ctx)
    _draw_ruler(ctx, height_cm)
    _draw_water_annotation(ctx, water_cm, water_label)

    buf = io.BytesIO()
    surface.write_to_png(buf)
    return buf.getvalue(), root.summary()
