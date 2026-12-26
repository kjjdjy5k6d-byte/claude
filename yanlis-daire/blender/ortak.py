import bpy, math, os, random
import numpy as np
from mathutils import Vector as V, Matrix as M, Euler, noise
KOK = os.path.dirname(os.path.abspath(__file__)); GECICI = os.path.join(KOK, "..", "out", "blender"); os.makedirs(GECICI, exist_ok=True)
def rgb(h, a=1): return tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i+2], 16) / 255 for i in (0, 2, 4))) + (a,)
def temizle(): bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(ad, renk="808080", puruz=.5, metal=0, gecir=0, ior=1.45, sss=0, isik=None, guc=1, parlak=.5, kumas=0):
    m = bpy.data.materials.new(ad); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; i = b.inputs
    i["Base Color"].default_value = rgb(renk); i["Roughness"].default_value = puruz; i["Metallic"].default_value = metal; i["IOR"].default_value = ior
    i["Transmission Weight"].default_value = gecir; i["Specular IOR Level"].default_value = parlak; i["Sheen Weight"].default_value = kumas
    if sss: i["Subsurface Weight"].default_value = sss; i["Subsurface Radius"].default_value = (1, .35, .2); i["Subsurface Scale"].default_value = .006
    if isik: i["Emission Color"].default_value = rgb(isik); i["Emission Strength"].default_value = guc
    return m
def dugum(m, tip, **k):
    n = m.node_tree.nodes.new(tip)
    for a, b in k.items(): setattr(n, a, b)
    return n
def ahsap(ad, a, b, olcek=(1.2, 14, 14), puruz=.35):
    m = mat(ad, a, puruz); t = m.node_tree; p = t.nodes["Principled BSDF"]
    k = dugum(m, "ShaderNodeTexCoord"); e = dugum(m, "ShaderNodeMapping"); e.inputs["Scale"].default_value = olcek
    n = dugum(m, "ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3; n.inputs["Detail"].default_value = 9; n.inputs["Distortion"].default_value = 1.2
    r = dugum(m, "ShaderNodeValToRGB"); r.color_ramp.elements[0].color = rgb(a); r.color_ramp.elements[1].color = rgb(b); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .68
    bp = dugum(m, "ShaderNodeBump"); bp.inputs["Strength"].default_value = .12; bp.inputs["Distance"].default_value = .002
    L = t.links; L.new(k.outputs["Object"], e.inputs[0]); L.new(e.outputs[0], n.inputs[0]); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], p.inputs["Base Color"]); L.new(n.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], p.inputs["Normal"])
    return m
def nesne(ad, v, f, m, yumusat=True, alt=0, uv=None):
    me = bpy.data.meshes.new(ad); me.from_pydata([tuple(x) for x in v], [], f); me.update(); o = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    if yumusat: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if uv is not None:
        l = me.uv_layers.new()
        for p in me.polygons:
            for li, vi in zip(p.loop_indices, p.vertices): l.data[li].uv = uv[vi]
    if alt: s = o.modifiers.new("alt", "SUBSURF"); s.levels = s.render_levels = alt
    return o
def kutu(b, k, m, pah=.004, don=(0, 0, 0), ad="kutu"):
    x, y, z = (c / 2 for c in b); v = [(i*x, j*y, l*z) for i in (-1, 1) for j in (-1, 1) for l in (-1, 1)]
    o = nesne(ad, v, [(0,1,3,2), (4,6,7,5), (0,4,5,1), (2,3,7,6), (0,2,6,4), (1,5,7,3)], m, False); o.location = k; o.rotation_euler = don
    if pah: q = o.modifiers.new("pah", "BEVEL"); q.width = pah; q.segments = 3
    return o
def torna(p, k, m, n=64, ad="torna", alt=0):
    v = [(r * math.cos(2*math.pi*i/n), r * math.sin(2*math.pi*i/n), z) for r, z in p for i in range(n)]
    f = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(p)-1) for i in range(n)]
    o = nesne(ad, v, f, m, alt=alt); o.location = k; return o
def egri(p, adim=8):  # Catmull-Rom
    p = [V((*q, 0)[:3]) for q in p]; p = [2*p[0]-p[1]] + p + [2*p[-1]-p[-2]]; o = []
    for i in range(1, len(p)-2):
        for s in range(adim):
            t = s/adim; a, b, c, d = p[i-1:i+3]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o + [p[-2]]
def boru(yol, yar, m, n=20, ad="boru", kivrim=0, tohum=0):
    v = []; yol = [V(q) for q in yol]; ust = V((0, 0, 1))
    for i, q in enumerate(yol):
        d = (yol[min(i+1, len(yol)-1)] - yol[max(i-1, 0)]).normalized(); s = d.cross(ust if abs(d.z) < .95 else V((0, 1, 0))).normalized(); u = s.cross(d); r = yar[i] if hasattr(yar, "__len__") else yar
        for a in range(n):
            w = 2*math.pi*a/n; yon = s*math.cos(w)+u*math.sin(w); k = 1 + kivrim * noise.noise(V((yon.x*1.5+tohum, yon.y*1.5+yon.z*1.5, i*.55)))
            v.append(q + yon*r*k)
    return nesne(ad, v, [(i*n+a, i*n+(a+1) % n, (i+1)*n+(a+1) % n, (i+1)*n+a) for i in range(len(yol)-1) for a in range(n)], m, alt=1)
def lamba(tip, k, guc, renk, boy=.1, hedef=None, ad="isik"):
    d = bpy.data.lights.new(ad, tip); d.energy = guc; d.color = rgb(renk)[:3]
    if tip == "AREA": d.size = boy
    elif tip in ("POINT", "SPOT"): d.shadow_soft_size = boy
    o = bpy.data.objects.new(ad, d); bpy.context.scene.collection.objects.link(o); o.location = k
    if hedef is not None: o.rotation_euler = (V(hedef) - V(k)).to_track_quat("-Z", "Y").to_euler()
    return o
def kamera(k, hedef, fov, f=None, odak=None):
    c = bpy.data.cameras.new("kam"); c.sensor_fit = "VERTICAL"; c.angle = math.radians(fov); c.clip_start = .01; o = bpy.data.objects.new("kam", c); bpy.context.scene.collection.objects.link(o); o.location = k
    o.rotation_euler = (V(hedef) - V(k)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.camera = o
    if f: c.dof.use_dof = True; c.dof.aperture_fstop = f; c.dof.focus_distance = odak
    return o
def ayar(w, h, ornek, hava="05070f", hguc=1):
    s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = ornek; c.use_adaptive_sampling = True; c.adaptive_threshold = .04
    c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 8; c.transmission_bounces = 8; c.transparent_max_bounces = 16; c.glossy_bounces = 3; c.diffuse_bounces = 3
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.seed = 3
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.use_persistent_data = True
    s.view_settings.view_transform = "Standard"; s.render.image_settings.file_format = "HDR"
    d = bpy.data.worlds.new("d"); s.world = d; d.use_nodes = True; d.node_tree.nodes["Background"].inputs[0].default_value = rgb(hava); d.node_tree.nodes["Background"].inputs[1].default_value = hguc
def resim_mat(ad, yol, guc=1, isikli=True, puruz=.3):
    m = mat(ad, "000000", puruz) if isikli else mat(ad, "ffffff", puruz); n = dugum(m, "ShaderNodeTexImage"); n.image = bpy.data.images.load(yol); b = m.node_tree.nodes["Principled BSDF"].inputs
    m.node_tree.links.new(n.outputs[0], b["Emission Color" if isikli else "Base Color"])
    if isikli: b["Emission Strength"].default_value = guc
    return m
def duzlem(w, h, k, m, don=(math.pi/2, 0, 0), ad="duzlem"):
    o = nesne(ad, [(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [(0, 1, 2, 3)], m, False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.location = k; o.rotation_euler = don; return o
def insan(k, yon=0, palto="1c2434"):
    """Arkadan aydınlatılan figür: kapüşonlu mont, yüz gölgede."""
    g = bpy.data.objects.new("insan", None); bpy.context.scene.collection.objects.link(g); p = mat("mont", palto, .85, kumas=.5); t = mat("kot", "12151f", .9); d = mat("ten", "c58a6a", .55, sss=.3); s = mat("sac", "120d10", .5)
    def halka(prof, m, ad):
        n = 40; v = [((rx*math.copysign(abs(math.cos(a))**.8, math.cos(a))), ry*math.copysign(abs(math.sin(a))**.8, math.sin(a))+oy, z) for rx, ry, z, oy in prof for a in (2*math.pi*i/n for i in range(n))]
        v = [V(q)*1 + V((noise.noise(V(q)*9)*.008, noise.noise(V(q)*9+V((5, 5, 5)))*.012, 0)) for q in v]
        o = nesne(ad, v, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(prof)-1) for i in range(n)], m, alt=1); o.parent = g
    halka([(.17, .115, .76, 0), (.195, .13, .80, 0), (.19, .125, .95, 0), (.185, .12, 1.1, 0), (.205, .125, 1.25, 0), (.215, .12, 1.36, .005), (.15, .10, 1.43, .01), (.09, .085, 1.475, .01), (.065, .07, 1.5, .01)], p, "govde")
    halka([(.10, .095, 1.43, .03), (.118, .11, 1.49, .035), (.10, .10, 1.54, .045), (.08, .08, 1.53, .04)], p, "kapuson")
    for x in (-1, 1):
        q = boru([(x*.10, .005, 1.385), (x*.165, .005, 1.385), (x*.212, .005, 1.335), (x*.238, .005, 1.22), (x*.25, 0, 1.08), (x*.25, -.03, .92), (x*.245, -.05, .83)], [.03, .058, .068, .062, .055, .048, .045], p, kivrim=.18, tohum=x); q.parent = g
        e = boru([(x*.255, -.05, .84), (x*.252, -.055, .77), (x*.247, -.06, .70), (x*.243, -.06, .67)], [.027, .042, .034, .012], d); e.parent = g
        q = boru([(x*.095, 0, .82), (x*.10, -.005, .5), (x*.10, .01, .25), (x*.10, .01, .05)], [.092, .078, .064, .066], t, kivrim=.16, tohum=x+4); q.parent = g
        a = kutu((.095, .27, .085), (x*.105, -.04, .045), mat("ayak", "e8e2d6", .6), .03); a.parent = g
    halka([(.052, .052, 1.44, .01), (.05, .052, 1.53, .0), (.055, .07, 1.55, -.012), (.068, .088, 1.59, -.01), (.077, .097, 1.65, 0), (.076, .098, 1.71, .004), (.055, .075, 1.765, .006), (.005, .005, 1.785, .006)], d, "kafa")
    random.seed(4)
    halka([(.079, .06, 1.60, .055), (.088, .1, 1.67, .024), (.09, .112, 1.73, .008), (.072, .094, 1.79, .006), (.006, .006, 1.815, .006)], s, "sac")
    for i in range(60):
        a = random.uniform(-2.5, 2.5) - math.pi/2; r = V((math.cos(a)*.082, math.sin(a)*.104, 1.72 + random.uniform(-.01, .045))); u = r + V((math.cos(a)*.02, math.sin(a)*.014, -random.uniform(.045, .085)))
        q = boru([r - V((r.x*.5, r.y*.5, -.045)), r, (r+u)/2+V((math.cos(a), math.sin(a), 0))*.008, u], [.008, .012, .009, .001], s, 6); q.parent = g
    g.location = k; g.rotation_euler = (0, 0, yon); return g
