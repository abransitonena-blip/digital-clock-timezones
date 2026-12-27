"""Imágenes del cable AP Híbrido, su puerto y el tablero con puerta, desde los GLB de accesorios/hibrido.py.
    /tmp/claude-0/bpyenv/bin/python blender/render_tablero.py [--solo corte,conector,despiece,puerto,abierto,cerrado,detalle,ampliado,sensores] [--muestras 48] [--res 1400x1050]
Son renders de diseño: nada está fabricado."""
import math, os, sys
import bpy
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_blender as R

GLB = os.path.join(R.RAIZ, "web", "modelos3d"); SAL = os.path.join(R.AQUI, "renders", "tablero"); os.makedirs(SAL, exist_ok=True)
o = dict(zip(sys.argv[1::2], sys.argv[2::2])); SOLO = [x for x in o.get("--solo", "").split(",") if x]


def cargar(n, mov=(0, 0, 0), giro=0.0):
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, n + ".glb")); bpy.context.view_layer.update(); nuevos = [x for x in bpy.data.objects if x not in antes]
    T = Matrix.Translation(Vector(mov)) @ Matrix.Rotation(math.radians(giro), 4, "Z")
    for x in nuevos:
        if x.parent is None: x.matrix_world = T @ x.matrix_world
    bpy.context.view_layer.update(); return [x for x in nuevos if x.type == "MESH"]


def biselar(objs, ancho=0.0004):
    for x in objs:
        if len(x.data.polygons) < 3000: b = x.modifiers.new("b", "BEVEL"); b.width = ancho; b.segments = 2; b.limit_method = "ANGLE"; b.angle_limit = math.radians(50)


def foto(nombre, objs, azim, elev, dist, muro=False, centro=None, radio=None, foco=60):
    bpy.context.view_layer.update(); mn, mx = R.caja_limites(objs); c = Vector(centro) if centro else (mn + mx) / 2; r = radio or max(mx - mn) / 2
    b = bpy.context.scene.world.node_tree.nodes["Background"]; b.inputs[0].default_value = (.80, .78, .75, 1); b.inputs[1].default_value = .8 if muro else .5
    if muro: bpy.ops.mesh.primitive_plane_add(size=r * 40, location=(c.x, .001, c.z), rotation=(math.pi / 2, 0, 0))
    else: bpy.ops.mesh.primitive_plane_add(size=r * 60, location=(c.x, c.y, mn.z - .0002))
    bpy.context.active_object.data.materials.append(R.material("fondo", (.62, .60, .57), .85, 0))
    for pos, e, tam in (((-1.7, -2.2, 2.4), 52, 1.8), ((2.4, -2.0, .8), 20, 2.4), ((.2, -.6, 2.8), 14, 1.6)):
        d = bpy.data.lights.new("l", "AREA"); d.energy = e * r * r; d.size = tam * r; l = bpy.data.objects.new("l", d); bpy.context.collection.objects.link(l); l.location = c + Vector(pos) * r
        t = l.constraints.new("TRACK_TO"); t.target = R.vacio(c); t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    R.camara(c, r, azim, elev, dist, foco=foco); bpy.context.scene.render.filepath = os.path.join(SAL, nombre + ".jpg"); bpy.ops.render.render(write_still=True); print("foto:", nombre, flush=True)


def escena():
    R.limpiar(o.get("--res", "1400x1050"), int(o.get("--muestras", 48)), "CYCLES")
    if "--hilos" in o: bpy.context.scene.render.threads_mode = "FIXED"; bpy.context.scene.render.threads = int(o["--hilos"])


def acostar(objs, giro):                                         # el cable de pie se acuesta sobre la mesa
    T = Matrix.Rotation(math.radians(giro), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "Y")
    for x in objs: x.parent = None; x.matrix_world = T @ x.matrix_world


def corte(): m = cargar("AP_HIBRIDO_CORTE"); foto("corte", m, -38, 24, 6.0)
def conector(): m = cargar("AP_HIBRIDO_CONECTOR"); acostar(m, 42); biselar(m, .0003); foto("conector", m, -22, 26, 5.0)
def despiece(): m = cargar("AP_HIBRIDO_DESPIECE"); biselar(m, .0003); foto("despiece", m, -58, 20, 6.0)
def puerto(): m = cargar("AP_PUERTO"); biselar(m, .0003); foto("puerto", m, -36, 22, 6.0)
def abierto(): m = cargar("AP_TABLERO") + cargar("AP_TABLERO_PUERTA", (0, -.25, 0), -112); biselar(m, .0005); foto("abierto", m, 12, 9, 3.6, True, centro=(.24, -.14, .30), radio=.45)
def cerrado(): m = cargar("AP_TABLERO") + cargar("AP_TABLERO_PUERTA", (.001, -.2355, .001)); biselar(m, .0005); foto("cerrado", m, 26, 10, 3.6, True, centro=(.33, -.12, .30), radio=.46)
def detalle(): m = cargar("AP_TABLERO"); biselar(m, .0004); foto("detalle", m, 34, 14, 3.3, True, centro=(.57, -.12, .15), radio=.17)

def ampliado(): m = cargar("AP_TABLERO_GRANDE"); biselar(m, .0005); foto("ampliado", m, 14, 6, 4.1, True, centro=(.31, -.10, .50), radio=.56)
def sensores(): m = cargar("AP_TABLERO_GRANDE"); biselar(m, .0004); foto("sensores", m, -18, 20, 3.6, True, centro=(.29, -.06, .27), radio=.27)

def cartel():
    """Imagen cuadrada de la campaña; escribe en cartel.json dónde cae cada parte (0 a 1, desde arriba a la izquierda) para poner los letreros."""
    import json
    from bpy_extras.object_utils import world_to_camera_view as W
    m = cargar("AP_TABLERO") + cargar("AP_TABLERO_PUERTA", (0, -.25, 0), -100); biselar(m, .0005); foto("cartel", m, 6, 6, 4.6, True, centro=(.34, -.14, .30), radio=.42)
    P = {"fuente": (.32, .50, .150), "cerebro": (.10, .335, .066), "fuerza": (.42, .335, .098), "contactores": (.07, .147, .115), "bornas": (.30, .147, .066), "puerto": (.63, .108, .125), "gabinete": (.45, .012, .235), "cable": (.706, .05, .13)}; sc = bpy.context.scene
    json.dump({k: [round(q.x, 4), round(1 - q.y, 4)] for k, (x, y, z) in P.items() for q in [W(sc, sc.camera, Vector((x, -z, y)))]}, open(os.path.join(SAL, "cartel.json"), "w"), indent=1)


for f in (cartel, corte, conector, despiece, puerto, abierto, cerrado, detalle, ampliado, sensores):
    if not SOLO or f.__name__ in SOLO: escena(); f()
