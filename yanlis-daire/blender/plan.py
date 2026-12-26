"""Anime planı: yağmurlu cam önünde fotoğrafı kaldırma, 8 sn, 24 fps.
Kullanım: plan.py <genişlik> <örnek> <çıktı klasörü> <kare,kare | baş-son-adım>"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ortak import *
W, ORN, CIK, KARE = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
os.makedirs(CIK, exist_ok=True); random.seed(5); temizle(); ayar(W, W*16//9, ORN, "0b1428", .5)
yum = lambda t, a, b: (lambda k: k*k*k*(k*(6*k-15)+10))(min(1, max(0, (t-a)/(b-a))))
S = bpy.context.scene
# --- Mekân
masa = ahsap("masa", "3b1f12", "7d4826", (1.0, 16, 16), .22); cerc = ahsap("cerceve", "4b3120", "76502f", (12, 12, 1.2), .4); dv = mat("duvar", "3a4a55", .85)
kutu((1.8, .8, .04), (0, .02, .73), masa, .006)
kutu((.9, .1, 3), (-.93, .5, 1.5), dv, 0); kutu((.9, .1, 3), (.93, .5, 1.5), dv, 0); kutu((1.2, .1, .85), (0, .5, .43), dv, 0)
kutu((1.12, .16, .035), (0, .44, .875), cerc, .006)
for x in (-.47, .47): kutu((.055, .07, 1.5), (x, .5, 1.62), cerc)
kutu((.028, .05, 1.5), (.13, .5, 1.62), cerc); kutu((.95, .05, .028), (0, .5, 1.52), cerc); kutu((.95, .07, .05), (0, .5, .91), cerc)
duzlem(7, 7, (0, 5, 2.4), resim_mat("sehir", os.path.join(GECICI, "sehir.hdr"), .8))
# perde
def perde(x0, x1, y=.42):
    n, h = 90, 14; m = mat("perde", "8c9bb8", .9, kumas=.3); m.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0
    v = [(x0+(x1-x0)*i/n + .01*math.sin(j*.5+i*.2), y + .022*math.sin(i*.62+.25*math.sin(j*.4)) + .008*math.sin(i*1.7+j*.2), .92+1.6*j/h) for j in range(h+1) for i in range(n+1)]
    nesne("perde", v, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(h) for i in range(n)], m, alt=1)
perde(-.62, -.34)
# --- Yağmur damlaları
cam = mat("damla", "ffffff", .0, gecir=1, ior=1.33); kure = []
def damla(x, z, r, uz=1):
    n, h = 14, 7; v = []; f = []
    for j in range(h+1):
        a = math.pi/2*j/h
        for i in range(n):
            b = 2*math.pi*i/n; yy = math.sin(b); v.append((x+r*math.cos(a)*math.cos(b)*(1-.25*max(0, yy)*(uz > 1)), .478-r*.55*math.sin(a), z+r*math.cos(a)*yy*(uz if yy > 0 else 1)))
    f = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(h) for i in range(n)]; return v, f
v, f = [], []
for i in range(620):
    r = .0012 + .0052*random.random()**3.2; a, b = damla(random.uniform(-.44, .44), random.uniform(.94, 1.85), r, random.uniform(1, 1.5)); k = len(v); v += a; f += [tuple(q+k for q in c) for c in b]
nesne("damlalar", v, f, cam)
kayan = []
for i in range(13):
    a, b = damla(0, 0, random.uniform(.0036, .0062), 2.6); o = nesne("kayan", a, b, cam); kayan.append((o, random.uniform(-.42, .42), random.uniform(0, 1), random.uniform(.05, .16)))
# --- Çay bardağı
P = egri([(.0215, .004), (.0235, .012), (.0265, .03), (.0225, .05), (.0215, .058), (.026, .078), (.0292, .096)], 6); BX = V((-.062, .10, .757))
dis = [(.001, 0), (.018, 0), (.021, .002)] + [(q.x, q.y) for q in P]; ic = [(q.x-.0016, max(q.y, .008)) for q in reversed(P)] + [(.001, .0075)]
torna(dis+ic, BX, mat("cam", "ffffff", .0, gecir=1, ior=1.45), 72)
dolu = [(q.x-.0019, max(q.y, .0085)) for q in P if q.y < .083]; cay = mat("cay", "c23c0c", .0, gecir=1, ior=1.33); torna([(.001, .008)]+dolu+[(dolu[-1][0]-.001, .083), (.001, .083)], BX, cay, 72)
torna([(.001, -.004), (.03, -.005), (.05, .001), (.056, .006), (.0565, .0075), (.05, .003), (.03, -.002), (.001, -.0015)], BX, mat("tabak", "eef0f5", .12), 80); bpy.context.scene.collection.objects[-1].location = BX + V((0, 0, .001))
celik = mat("celik", "d8dde6", .18, 1); boru([BX+V((.034, -.036, .012)), BX+V((.05, -.015, .012)), BX+V((.072, .02, .016))], [.0016, .0014, .0022], celik, 10)
# --- Masadaki ayrıntılar
for i, (c, b) in enumerate([("7c3b34", (.15, .21, .026)), ("d9c9a3", (.14, .2, .02)), ("2d5061", (.145, .2, .03))]): kutu(b, (.265, .2, .764+[0, .0235, .049][i]), mat(f"kitap{i}", c, .6), .002, (0, 0, [.2, .05, .32][i]))
kutu((.09, .008, .16), (.255, .24, .835), mat("tel", "10131c", .15), .004, (1.45, 0, .4))
kul = kutu((.035, .003, .024), (.02, .02, .752), celik, .001, (0, 0, .5)); boru(egri([(.035, .025, .754), (.055, .045, .753), (.085, .04, .753), (.09, .02, .754)], 6), .0011, mat("pirinc", "d9a546", .25, 1), 8)
# saksı ve yapraklar
torna([(.001, 0), (.036, 0), (.046, .075), (.05, .078), (.05, .088), (.043, .088), (.04, .075), (.001, .075)], (.335, .44, .893), mat("saksi", "b0603c", .75))
yp = mat("yaprak", "2f7a4a", .4, sss=.2)
for i in range(26):
    a = random.uniform(0, 6.28); e = random.uniform(.05, .15); h = random.uniform(.0, .16); k0 = V((.335, .44, .965)); k1 = k0+V((math.cos(a)*e*.6, math.sin(a)*e*.3-.01, h+.05)); k2 = k0+V((math.cos(a)*e, math.sin(a)*e*.45-.02, h+.01))
    boru([k0, k1, k2], .0012, yp, 6); g = random.uniform(.016, .028); yon = (k2-k1).normalized(); s = yon.cross(V((0, -.5, 1))).normalized(); u = s.cross(yon)
    pr = [(0, 0), (.25, .75), (.6, 1), (1.1, .8), (1.7, .3), (2.1, 0)]; vv = [k2+yon*q*g+s*w*g*x+u*(abs(x)*w*.25-q*q*.12)*g for q, w in pr for x in (-1, 0, 1)]
    nesne("yaprak", vv, [(j*3+i, j*3+i+1, j*3+i+4, j*3+i+3) for j in range(5) for i in range(2)], yp, alt=1)
# lamba (kadrajın solunda, cam küre)
kure_m = mat("fanus", "ffd9a0", .4, isik="ffa550", guc=5.5); torna([(.001, .0)]+[(.062*math.sin(a), .062-.062*math.cos(a)) for a in np.linspace(.15, 3.05, 26)]+[(.001, .124)], (-.175, .27, .80), kure_m); torna([(.001, 0), (.045, 0), (.045, .008), (.012, .014), (.012, .045), (.03, .055)], (-.175, .27, .75), mat("ayak", "b98a45", .3, 1))
sicak = lamba("POINT", (-.15, .13, .95), 2.4, "ffb26a", .05); lamba("AREA", (.05, .75, 1.7), 5, "5f8cff", .9, (0, 0, .9)); lamba("AREA", (.55, -.75, 1.75), 3.4, "ffd9c2", .6, (0, -.2, 1)); 
# --- Buhar
bm = bpy.data.materials.new("buhar"); bm.use_nodes = True; nt = bm.node_tree; nt.nodes.clear(); N = nt.nodes.new; Lk = nt.links.new
cik = N("ShaderNodeOutputMaterial"); kar = N("ShaderNodeMixShader"); say = N("ShaderNodeBsdfTransparent"); em = N("ShaderNodeEmission"); em.inputs[0].default_value = rgb("ffd2a6"); em.inputs[1].default_value = .55
uv = N("ShaderNodeTexCoord"); esl = N("ShaderNodeMapping"); esl.inputs["Scale"].default_value = (2.4, 1.5, 1); gur = N("ShaderNodeTexNoise"); gur.noise_dimensions = "4D"; gur.inputs["Scale"].default_value = 1.5; gur.inputs["Detail"].default_value = 3; gur.inputs["Distortion"].default_value = 1.1
rmp = N("ShaderNodeValToRGB"); rmp.color_ramp.elements[0].position = .47; rmp.color_ramp.elements[1].position = .78; ayr = N("ShaderNodeSeparateXYZ")
def mt(op, a, b): n = N("ShaderNodeMath"); n.operation = op; [Lk(q, n.inputs[i]) if hasattr(q, "links") else setattr(n.inputs[i], "default_value", q) for i, q in enumerate((a, b))]; return n.outputs[0]
Lk(uv.outputs["UV"], esl.inputs[0]); Lk(esl.outputs[0], gur.inputs["Vector"]); Lk(gur.outputs[0], rmp.inputs[0]); Lk(uv.outputs["UV"], ayr.inputs[0])
x, y = ayr.outputs[0], ayr.outputs[1]; fx = mt("SUBTRACT", 1, mt("POWER", mt("ABSOLUTE", mt("MULTIPLY", mt("SUBTRACT", x, .5), 2), 0), 1.6)); fy = mt("MULTIPLY", mt("MINIMUM", mt("MULTIPLY", y, 6), 1), mt("SUBTRACT", 1, y))
Lk(mt("MULTIPLY", mt("MULTIPLY", rmp.outputs[0], fx), mt("MULTIPLY", fy, .75)), kar.inputs[0]); Lk(say.outputs[0], kar.inputs[1]); Lk(em.outputs[0], kar.inputs[2]); Lk(kar.outputs[0], cik.inputs[0])
duzlem(.085, .26, BX+V((0, 0, .215)), bm)
# --- Camdaki yansıma: arkanda duran biri (ortak figürün silueti, ayrı renderdan)
yans = duzlem(.27, .54, (-.10, .465, 1.23), None); ym = bpy.data.materials.new("yans"); ym.use_nodes = True; nt = ym.node_tree; nt.nodes.clear(); N = nt.nodes.new; Lk = nt.links.new
o1 = N("ShaderNodeOutputMaterial"); ad = N("ShaderNodeAddShader"); say = N("ShaderNodeBsdfTransparent"); yem = N("ShaderNodeEmission"); im = N("ShaderNodeTexImage"); im.image = bpy.data.images.load(os.path.join(GECICI, "yansima_yumusak.hdr")); im.extension = "CLIP"
Lk(im.outputs[0], yem.inputs[0]); Lk(say.outputs[0], ad.inputs[0]); Lk(yem.outputs[0], ad.inputs[1]); Lk(ad.outputs[0], o1.inputs[0]); yans.data.materials.append(ym); say.inputs[0].default_value = (1, 1, 1, 1)
# --- Fotoğraf + el (tek grup; "tut" = fotoğrafın merkezi, x sağ, z yukarı, -y bize)
tut = bpy.data.objects.new("tut", None); S.collection.objects.link(tut); FW, FH = .096, .117
kagit = kutu((FW, .0007, FH), (0, 0, 0), mat("kagit", "f3efe6", .45), .0002); kagit.parent = tut
ft = duzlem(.085, .085*810/720, (0, -.0005, .005), resim_mat("foto", os.path.join(GECICI, "foto_islenmis.png"), 1.15, True, .2)); ft.parent = tut
bpy.ops.import_scene.gltf(filepath=os.path.join(KOK, "varlik", "el_sag.glb")); arm = next(o for o in S.objects if o.type == "ARMATURE"); el = next(o for o in S.objects if o.name.startswith("r_hand"))
for o in [o for o in S.objects if o.name.startswith("Icosphere")]: bpy.data.objects.remove(o)
ten = mat("ten", "d9a68c", .48, sss=.10); tn = ten.node_tree; no = dugum(ten, "ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 260; bp = dugum(ten, "ShaderNodeBump"); bp.inputs["Strength"].default_value = .08; bp.inputs["Distance"].default_value = .0006; tn.links.new(no.outputs[0], bp.inputs["Height"]); tn.links.new(bp.outputs[0], tn.nodes["Principled BSDF"].inputs["Normal"])
el.data.materials.clear(); el.data.materials.append(ten); el.modifiers.new("alt", "SUBSURF").render_levels = 2
B = arm.data.bones; bas = {b.name: b.head_local.copy() for b in B}
def bukul(zincir, acilar):  # kemikler düz sıralı; zinciri elle ilerlet
    m = M.Identity(4)
    for ad, (eksen, a) in zip(zincir, acilar):
        h = bas[ad]; m = m @ (M.Translation(h) @ M.Rotation(a, 4, V(eksen)) @ M.Translation(-h)); yield ad, m.copy()
poz = {}
for p, k, yel in (("index", .16, -.05), ("middle", .18, .08), ("ring", .22, .19), ("pinky", .28, .22)):
    z = [f"{p}-finger-{q}" for q in ("phalanx-proximal", "phalanx-intermediate", "phalanx-distal", "tip")]; poz.update(bukul(z, [((yel, k, 0), math.hypot(yel, k)), ((0, 1, 0), k*1.0), ((0, 1, 0), k*.6), ((0, 1, 0), 0)]))
poz.update(bukul(["thumb-metacarpal", "thumb-phalanx-proximal", "thumb-phalanx-distal", "thumb-tip"], [((0, 1, 0), .42), ((.4, 1, 0), .12), ((.8, .6, 0), .30), ((0, 1, 0), 0)]))
for b in arm.pose.bones:
    b.matrix = poz.get(b.name, M.Identity(4)) @ B[b.name].matrix_local
# model eksenleri: parmak -z, başparmak +y, avuç -x
F = V((-.06, .20, .97)).normalized(); A = V((-.12, -1, .05)); A = (A - F*A.dot(F)).normalized(); Bs = F.cross(A); R = M((( -A.x, Bs.x, -F.x), (-A.y, Bs.y, -F.y), (-A.z, Bs.z, -F.z))).to_4x4()
OL = 1.0; bpy.context.view_layer.update(); pb = arm.pose.bones; yer = lambda ad: R @ (pb[ad].matrix.translation*OL)
kay = V((FW/2-.012, -.007, -.022)) - yer("thumb-tip"); arm.rotation_mode = "QUATERNION"
elg = bpy.data.objects.new("elg", None); S.collection.objects.link(elg); elg.parent = tut
kok = arm
while kok.parent: kok = kok.parent
kok.parent = elg; elg.matrix_local = M.Translation(kay) @ R; kok.matrix_basis = M.Identity(4) if kok != arm else kok.matrix_basis
bl = kay + yer("wrist"); print("BILEK", bl, "INDEX", kay+yer("index-finger-tip"), "ORTA", kay+yer("middle-finger-tip"), "BAS", kay+yer("thumb-tip"))
u0, u1 = kay+yer("thumb-phalanx-distal"), kay+yer("thumb-tip"); yb = (u1-u0).normalized(); yn = V((-.12, -1, .1)); yn = (yn-yb*yn.dot(yb)).normalized(); ys = yb.cross(yn)
tv = [(math.sin(a)*math.cos(b), math.sin(a)*math.sin(b), math.cos(a)) for a in np.linspace(.01, 3.13, 13) for b in np.linspace(0, 2*math.pi, 20, endpoint=False)]
tr = nesne("tirnak", [u0.lerp(u1, .72)+yn*.0068+yb*(p[0]*.0062)+ys*(p[1]*.0047)+yn*(p[2]*.0016-p[1]**2*.0012) for p in tv], [(j*20+i, j*20+(i+1) % 20, (j+1)*20+(i+1) % 20, (j+1)*20+i) for j in range(12) for i in range(20)], mat("tirnak", "e8b9a6", .18)); tr.parent = tut
kum = mat("kazak", "31486e", .95, kumas=.7); w = dugum(kum, "ShaderNodeTexWave"); w.inputs["Scale"].default_value = 55; w.inputs["Distortion"].default_value = 1.5; tc = dugum(kum, "ShaderNodeTexCoord"); bp = dugum(kum, "ShaderNodeBump"); bp.inputs["Strength"].default_value = .5; bp.inputs["Distance"].default_value = .002
kum.node_tree.links.new(tc.outputs["Object"], w.inputs[0]); kum.node_tree.links.new(w.outputs[0], bp.inputs["Height"]); kum.node_tree.links.new(bp.outputs[0], kum.node_tree.nodes["Principled BSDF"].inputs["Normal"])
d = -F; kol = boru([bl+d*.004+d*.0, bl+d*.012, bl+d*.03, bl+d*.05+V((.002, 0, -.004)), bl+d*.09+V((.004, 0, -.012)), bl+d*.15+V((.004, 0, -.03)), bl+d*.24+V((0, 0, -.06)), bl+d*.36+V((0, 0, -.1))], [.030, .0345, .035, .037, .042, .046, .052, .058], kum, 36, kivrim=.13, tohum=2); kol.parent = tut
# --- Kamera ve kareler
FPS = 24; kam = kamera((0, -.52, 1.2), (0, .4, 1.06), 52, 1.1, .9)
bas0, son, adim = (map(int, KARE.split("-")) if "-" in KARE else (0, 0, 0)); liste = list(range(bas0, son, adim)) if "-" in KARE else [int(q) for q in KARE.split(",")]
for fr in liste:
    yol = os.path.join(CIK, f"{fr:04d}.hdr")
    if os.path.exists(yol): continue
    t = fr/FPS; gir = yum(t, .9, 2.5); in_ = yum(t, 5.1, 6.3)
    kp = V((.004*math.sin(t*.9), -.52 + .035*yum(t, 0, 5), 1.2 + .004*math.sin(t*1.7))); kh = V((-.01+.008*math.sin(t*.6), .4, 1.075 + .05*in_ + .006*math.sin(t*1.1)))
    kam.location = kp; kam.rotation_euler = (kh-kp).to_track_quat("-Z", "Y").to_euler(); bpy.context.view_layer.update()
    # fotoğraf kameraya bağlı durur
    hedef = V((.012, .0, -.285)); asagi = V((.09, -.30, -.27)); indi = V((.045, -.125, -.275)); yr = asagi.lerp(hedef, gir).lerp(indi, in_) + V((.0012*math.sin(t*2.1), .0015*math.sin(t*1.6+1), 0))
    q = M.Translation(kam.matrix_world @ yr) @ (kam.matrix_world.to_3x3().to_4x4() @ M.Rotation(-math.pi/2, 4, "X")) @ Euler((-.12 - .9*(1-gir) - .35*in_, -.05+.5*(1-gir)+.02*math.sin(t*1.3), .10-.3*(1-gir))).to_matrix().to_4x4(); tut.matrix_world = q
    of = (kam.matrix_world.inverted() @ V((0, .47, 1.3))).z*-1; yakin = -yr.z; kam.data.dof.focus_distance = of + (yakin-of)*(yum(t, 1.5, 2.6)*(1-yum(t, 5.3, 6.2)))
    kam.data.dof.aperture_fstop = 2.0
    for o, x, faz, hz in kayan:
        z = (faz - t*hz - .02*math.sin(t*3+faz*20)) % 1; o.location = (x+.004*math.sin(z*30+faz*9), 0, .93+z*.95)
    esl.inputs["Location"].default_value = (0, -t*.42, 0); gur.inputs["W"].default_value = t*.22
    yem.inputs[1].default_value = .75*yum(t, 5.9, 6.6)*(1 if not 6.35 < t < 6.42 else .3); sicak.data.energy = 2.6*(1-.45*(5.75 < t < 5.83 or 5.92 < t < 6.0)); 
    S.cycles.seed = fr; S.render.filepath = yol; bpy.ops.render.render(write_still=True); print("KARE", fr, flush=True)
