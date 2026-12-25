"""Fotos de catálogo para la tienda: todas con el mismo fondo claro, la misma luz y el producto en su caja, cerrado y abierto.

    python3 blender/render_tienda.py [--solo in16,home] [--muestras 48]     ->  web/img/tienda/<id>.jpg y <id>_abierto.jpg
Son renders del diseño (la web lo dice); la etiqueta de la tapa es una idea de acabado."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import render_blender as R

RAIZ = R.RAIZ; SAL = os.path.join(RAIZ, "web", "img", "tienda"); STL = os.path.join(RAIZ, "accesorios", "stl"); GLB = os.path.join(RAIZ, "web", "modelos3d")
GRAFITO, NARANJA, CREMA, BLANCO = (0.030, 0.032, 0.038), (0.74, 0.125, 0.008), (0.86, 0.80, 0.70), (0.9, 0.9, 0.88)


def estudio(muestras, res="1200x900"):
    sc = R.limpiar(res, muestras, "CYCLES"); sc.view_settings.view_transform = "Standard"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.93, 0.87, 0.79, 1); bg.inputs[1].default_value = 0.62
    sc.render.image_settings.quality = 88


def pintar(o, rgb, rug=0.42):
    R.pintar(o, "x"); o.data.materials.clear(); o.data.materials.append(R.material("m", rgb, rug, 0.0))


def letrero(texto, x, y, z, alto, rgb=(0.96, 0.93, 0.88)):
    c = bpy.data.curves.new("t", "FONT"); c.body = texto; c.size = alto; c.extrude = 0.00015
    o = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(o); o.location = (x, y, z); o.data.materials.append(R.material("tinta", rgb, 0.5, 0.0)); return o


def foto(objs, nombre, azim=-28, elev=33, dist=4.1, dz=0.0):
    bpy.context.view_layer.update(); mn, mx = R.caja_limites(objs); c = (mn + mx) / 2 + Vector((0, 0, dz)); r = max(mx - mn) / 2
    bpy.ops.mesh.primitive_plane_add(size=r * 60, location=(c.x, c.y, mn.z - 0.0001)); bpy.context.active_object.data.materials.append(R.material("piso", (0.90, 0.84, 0.76), 0.8, 0.0))
    for pos, e, tam, col in (((-1.6, -1.3, 2.4), 46, 2.2, (1, 0.97, 0.92)), ((2.0, -1.4, 1.4), 14, 2.6, (0.95, 0.97, 1)), ((0.3, 2.2, 1.8), 16, 2.0, (1, 0.93, 0.85))):
        d = bpy.data.lights.new("l", "AREA"); d.energy = e * r * r; d.size = tam * r; d.color = col; o = bpy.data.objects.new("l", d); bpy.context.collection.objects.link(o); o.location = c + Vector(pos) * r
        t = o.constraints.new("TRACK_TO"); t.target = R.vacio(c); t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    R.camara(c, r, azim, elev, dist, foco=58); bpy.context.scene.render.filepath = os.path.join(SAL, nombre + ".jpg"); bpy.ops.render.render(write_still=True); print("foto:", nombre, flush=True)


def aluminio(o): o.data.materials.clear(); o.data.materials.append(R.material("alu", (0.72, 0.73, 0.75), 0.33, 1.0))


def montar(titulo, placa, caja, tapa, abierto, mov=(0, 0)):
    letras = R.importar_stl(os.path.join(RAIZ, "accesorios", "letras", {"caja_rack": "rack16", "caja_rack_disipador": "rack16", "caja_plc": "plcb"}.get(caja, caja[5:]) + ".stl"))
    letras.data.materials.clear(); letras.data.materials.append(R.material("letras", (0.93, 0.92, 0.88), 0.5, 0.0))
    c = R.importar_stl(os.path.join(STL, caja + ".stl")); pintar(c, GRAFITO); t = R.importar_stl(os.path.join(STL, tapa + ".stl")); pintar(t, NARANJA)
    objs = R.importar_glb(os.path.join(GLB, placa + ".glb")); m = [x for x in objs if x.type == "MESH"]; mn, mx = R.caja_limites(m); a, b = R.caja_limites([c])
    d = Vector(((a.x + b.x - mn.x - mx.x) / 2, (a.y + b.y - mn.y - mx.y) / 2, 0.009 - mn.z))
    for x in objs:
        if x.parent is None: x.location += d
    z = b.z + (0.034 if abierto else 0.0); t.location.z = z; ancho = b.x - a.x; X = a.x + ancho * .09
    ts = [letrero("AP", X, 0.060, z + 0.0024, 0.026), letrero("ELECTRIC", X, 0.050, z + 0.0024, 0.0066), letrero(titulo, X, 0.012, z + 0.0024, 0.0125)]
    if tapa == "tapa_rack_ventilada":                                      # las ranuras ocupan la mitad de arriba: marca y modelo en una línea
        for o, (lx, ly, al) in zip(ts, ((X, 0.026, 0.018), (X, 0.018, 0.0046), (X + 0.036, 0.0205, 0.0150))): o.location.x, o.location.y, o.data.size = lx, ly, al
    for x in [c, t, letras, *ts] + [o for o in objs if o.parent is None]: x.location += Vector((*mov, 0))
    return [c, t, letras] + m


def home(abierto, mov=(0, 0)):
    objs = R.importar_glb(os.path.join(GLB, "AP_HOME_DOS_PIEZAS.glb"))
    m = [x for x in objs if x.type == "MESH"]; bpy.context.view_layer.update()
    if not abierto:
        for x in m:
            if x.name.split(".")[0].endswith("tapa"): x.matrix_world.translation.z -= 0.026
    for x in m:
        n = x.name.split(".")[0]
        if n in ("cerebro_caja", "cerebro_tapa", "mini_caja", "mini_tapa"): x.data.materials.clear(); x.data.materials.append(R.material(n, CREMA if "cerebro" in n else (NARANJA if "tapa" in n else GRAFITO), 0.42, 0.0))
    if not abierto:
        bpy.context.view_layer.update(); L = lambda n: R.caja_limites([x for x in m if x.name.split(".")[0] == n])
        a, b = L("cerebro_tapa"); t1 = letrero("AP", a.x + .006, a.y + .008, b.z, 0.011, (0.25, 0.16, 0.08)); a, b = L("mini_tapa"); t2 = letrero("AP", a.x + .006, a.y + .012, b.z, 0.011); objs = objs + [t1, t2]
    for x in objs:
        if x.parent is None: x.location += Vector((*mov, 0))
    return m


def disipador():
    """Despiece de la Rack 16 rev B con su base de aluminio (medidas de accesorios.disipador)."""
    m = montar("RACK 16", "AP_RACK16", "caja_rack_disipador", "tapa_rack_ventilada", True); W, H = 0.176, 0.100
    def caja(x0, x1, y0, y1, z0, z1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); o = bpy.context.active_object; o.scale = (x1 - x0, y1 - y0, z1 - z0); return o
    p = caja(-0.0032, W + 0.0032, -0.0032, H + 0.0032, -0.092, -0.089); aluminio(p)
    b = caja(0.032, 0.169, 0.0635, 0.077, -0.074, -0.06765); aluminio(b)
    a = caja(0.032, 0.169, 0.0635, 0.077, -0.0530, -0.0500); pintar(a, (0.10, 0.33, 0.55), 0.7)
    return m + [p, b, a]


def bloque(x0, x1, y0, y1, z0, z1):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); o = bpy.context.active_object; o.scale = (x1 - x0, y1 - y0, z1 - z0); return o


def pantalla(x0, x1, y0, y1, z, imagen):
    """Cara de la pantalla encendida con una imagen que dibujó el programa (firmware/APRack/pantalla.h con datos simulados)."""
    m = bpy.data.materials.new("pantalla"); m.use_nodes = True; n = m.node_tree; t = n.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(RAIZ, "web", "img", "pantallas", imagen + ".png")); e = n.nodes.new("ShaderNodeEmission"); e.inputs[1].default_value = 0.92
    n.links.new(t.outputs[0], e.inputs[0]); n.links.new(e.outputs[0], n.nodes["Material Output"].inputs[0])
    me = bpy.data.meshes.new("p"); me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
    for l, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = c
    o = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(o); me.materials.append(m); return o


def plc2(cual, abierto, mov=(0, 0), imagen="general", despiece=0.0):
    """PLC Cerebro y PLC Fuerza. Marco: el de la caja (accesorios.py), en metros."""
    placa = "AP_PLC_" + cual.upper(); ant = set(bpy.data.objects); imp = lambda f: R.importar_stl(os.path.join(RAIZ, "accesorios", f))
    c = imp("stl/caja_plc_%s.stl" % cual); pintar(c, GRAFITO); t = imp("stl/tapa_plc_%s.stl" % cual); pintar(t, NARANJA); l = imp("letras/plc_%s.stl" % cual); l.data.materials.clear(); l.data.materials.append(R.material("letras", (0.93, 0.92, 0.88), 0.5, 0.0))
    objs = R.importar_glb(os.path.join(GLB, placa + ".glb")); m = [x for x in objs if x.type == "MESH"]; W = 0.200 if cual == "cerebro" else 0.176; alto = 0.0336 if cual == "cerebro" else 0.0406
    for x in objs:
        if x.parent is None: x.location += Vector((-0.100, 0.200, 0.009))
    z = alto + (0.045 if abierto else 0.0); t.location.z = z; zt = z + 0.0024
    if cual == "cerebro":
        zp = 0.0106 + 0.0166 + (0.012 if abierto else 0.0); b = bloque(0.0475, 0.1335, 0.0265, 0.0765, zp - 0.0056, zp - 0.0040); pintar(b, (0.02, 0.10, 0.22), 0.5); v = bloque(0.0555, 0.1235, 0.0270, 0.0760, zp - 0.0040, zp); pintar(v, (0.012, 0.012, 0.014), 0.2)
        pantalla(0.0607, 0.1183, 0.0299, 0.0731, zp + 0.0002, imagen); letrero("AP", 0.006, 0.064, zt, 0.020); letrero("ELECTRIC", 0.006, 0.056, zt, 0.0055); letrero("CEREBRO", 0.006, 0.028, zt, 0.0088)
    else:
        letrero("AP", 0.012, 0.021, zt, 0.018); letrero("ELECTRIC", 0.012, 0.013, zt, 0.0046); letrero("FUERZA", 0.050, 0.0165, zt, 0.0150); d = despiece
        for x0, x1, y0, y1, z0, z1, dz in [(0.002, 0.172, 0.0466, 0.07835, 0.0, 0.00794, -0.95 * d), (0.012, 0.164, 0.008, 0.092, -0.004, 0.0, -2.1 * d)] + [(0.012 + i * 0.008, 0.0136 + i * 0.008, 0.008, 0.092, -0.020, -0.0039, -2.1 * d) for i in range(19)]:
            aluminio(bloque(x0, x1, y0, y1, z0 + dz, z1 + dz))
        if d: a = bloque(0.002, 0.172, 0.0466, 0.07835, 0.009 - 0.0011 - 0.60 * d, 0.009 - 0.60 * d); pintar(a, (0.10, 0.33, 0.55), 0.7)
        for izq in (True, False):
            p = imp("stl/pata_plc_fuerza.stl"); pintar(p, GRAFITO); p.location += Vector((-0.0032 if izq else W + 0.0032, 0, -0.024 - 1.15 * d))
            if not izq: p.scale.x = -p.scale.x
    nuevos = [x for x in bpy.data.objects if x not in ant]
    for x in nuevos:
        if x.parent is None: x.location += Vector((*mov, 0)[:3])
    return [x for x in nuevos if x.type == "MESH"]


def piezas():
    x = y = 0.0; alto = 0.0; sal = []
    for i, n in enumerate(("clip_riel_3cables", "peine_cables_8", "cubierta_bornera_3p", "clip_cable_8mm", "tope_riel_din", "soporte_sensor_m12", "base_brida", "clip_din_atornillable", "etiquetero_riel")):
        o = R.importar_stl(os.path.join(STL, n + ".stl")); pintar(o, (NARANJA, GRAFITO, CREMA)[i % 3]); a, b = R.caja_limites([o])
        if i % 3 == 0: x = 0.0; y += alto + 0.030; alto = 0.0
        o.location += Vector((x - a.x, y - a.y, -a.z)); x += b.x - a.x + 0.018; alto = max(alto, b.y - a.y); sal.append(o); bpy.context.view_layer.update()
    return sal


MOD = [("plc-c24", "PLC C24", "AP_PLC_C24B", "caja_plc", "tapa_caja_plc"), ("rack-16", "RACK 16", "AP_RACK16", "caja_rack", "tapa_caja_rack")] + [(i, "RACK " + n, "AP_" + ("RACKAO4" if n == "AO4" else n), "caja_" + n.lower(), "tapa_rack_ventilada" if n == "RL4" else "tapa_caja_rack") for i, n in (("in16", "IN16"), ("ai8", "AI8"), ("led8", "LED8"), ("rl4", "RL4"), ("ao4", "AO4"))]

if __name__ == "__main__":
    a = sys.argv[1:]; op = lambda k, d: a[a.index(k) + 1] if k in a else d
    solo = [x for x in op("--solo", "").split(",") if x]; mu = int(op("--muestras", "48")); os.makedirs(SAL, exist_ok=True); q = lambda n: not solo or n in solo
    for m in MOD:
        if q(m[0]):
            for ab in (False, True): estudio(mu); foto(montar(*m[1:], ab), m[0] + ("_abierto" if ab else ""), dist=4.35)
    if q("atras"):
        for m, n in ((MOD[5], "rl4_atras"), (MOD[1], "rack-16_atras")): estudio(mu); foto(montar(*m[1:], False), n, azim=-28 + 180, elev=24, dist=4.0)
    if q("disipador"): estudio(mu); foto(disipador(), "rack-16_disipador", azim=-28, elev=19, dist=5.4)
    if q("cerebro"):
        for n, a, k in (("plc-cerebro", (False,), {}), ("plc-cerebro_abierto", (True,), {}), ("plc-cerebro_atras", (False,), {"azim": 152, "elev": 24})): estudio(mu); foto(plc2("cerebro", *a), n, dist=4.35, **(k or {"elev": 44}))
    if q("fuerza"):
        estudio(mu); foto(plc2("fuerza", False), "plc-fuerza", dist=4.6); estudio(mu); foto(plc2("fuerza", False), "plc-fuerza_atras", azim=152, elev=23, dist=4.5)
        estudio(mu); foto(plc2("fuerza", True), "plc-fuerza_abierto", dist=4.8); estudio(mu); foto(plc2("fuerza", True, despiece=0.050), "plc-fuerza_disipador", azim=-28, elev=21, dist=6.6)
    if q("portada2"):
        estudio(mu, "1800x1100"); foto(plc2("cerebro", False, (0, 0, -0.024)) + plc2("fuerza", False, (0.225, 0.02), despiece=0.0), "portada_plc", azim=-14, elev=30, dist=4.25)
    if q("home"):
        for ab in (False, True): estudio(mu); foto(home(ab), "home" + ("_abierto" if ab else ""), dist=4.6)
    if q("piezas"): estudio(mu); foto(piezas(), "piezas", azim=-20, elev=42, dist=4.6)
    if q("portada"):
        estudio(mu, "1800x1100"); foto(montar(*MOD[0][1:], False, (0, 0.13)) + montar(*MOD[5][1:], False, (0.225, 0.13)) + home(False, (0.12, 0.0)), "portada", azim=-20, elev=27, dist=3.95)
