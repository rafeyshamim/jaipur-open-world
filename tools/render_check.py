"""Renders the contact sheet from check_people.gd dumps:
blender -b --python-exit-code 1 --python tools/render_check.py -- <dump_dir> <out.png> [close]"""
import bpy, json, math, struct, sys, os
from mathutils import Vector
from mathutils.kdtree import KDTree
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dump, out = sys.argv[sys.argv.index("--") + 1:][:2]
close = "close" in sys.argv
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
shots = json.load(open(dump + "/shots.json"))
cols = 6 if close else 8
for i, (who, clip, t) in enumerate(shots):
    if close and i > 5: break
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath="%s/assets/people/%s.glb" % (ROOT, who))
    new = [o for o in bpy.data.objects if o not in before]
    mesh = next(o for o in new if o.type == "MESH" and o.vertex_groups)
    raw = open("%s/shot%02d.bin" % (dump, i), "rb").read()
    a = struct.unpack("<%df" % (len(raw) // 4), raw)
    pairs = [(Vector((a[k], -a[k + 2], a[k + 1])), Vector((a[k + 3], -a[k + 5], a[k + 4]))) for k in range(0, len(a), 6)]
    kd = KDTree(len(pairs))
    for n, (r, _) in enumerate(pairs): kd.insert(r, n)
    kd.balance()
    mw = mesh.matrix_world.copy()
    moved = [pairs[kd.find(mw @ v.co)[1]][1] for v in mesh.data.vertices]
    mesh.parent = None
    mesh.modifiers.clear()
    mesh.matrix_world.identity()
    for v, co in zip(mesh.data.vertices, moved): v.co = co
    for o in new:
        if o != mesh: bpy.data.objects.remove(o)
    # people face +Y in Blender: turn them towards the camera (at -Y), side-on for walk and sit
    side = clip in ("Walk", "Sitting_Idle", "Driving")
    mesh.rotation_mode = "XYZ"
    mesh.rotation_euler.z = math.radians(110 if side else 180)
    col, row = i % cols, i // cols
    mesh.location = (col * (1.0 if close else 1.05), 0, -row * 2.15)
rows = 1 if close else (len(shots) + cols - 1) // cols
if close:
    w, h, centre = 6.0, 0.75, Vector((2.5, 0, 1.47))
else:
    w, h, centre = cols * 1.05, rows * 2.15, Vector(((cols - 1) * 1.05 / 2, 0, 0.95 - (rows - 1) * 2.15 / 2))
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = max(w, h)
cam.location = centre + Vector((0, -20, 0)); cam.rotation_euler = (math.pi / 2, 0, 0)
for rot, e in (((50, 0, -30), 2.6), ((60, 0, 60), .9)):
    l = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sc.collection.objects.link(l)
    l.rotation_euler = [math.radians(v) for v in rot]; l.data.energy = e
world = bpy.data.worlds.new("w"); sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.35, .4, .45, 1); bg.inputs[1].default_value = .9
sc.view_settings.view_transform = "Standard"
sc.render.engine = "BLENDER_EEVEE"
px = 1800
sc.render.resolution_x, sc.render.resolution_y = px, int(px * h / w)
sc.render.filepath = os.path.abspath(out)
bpy.ops.render.render(write_still=True)
