"""contact sheet of exported GLBs: blender -b -P sheet.py -- out.png name:azimuth:elevation:distance[:x,y,z] ...   (azimuth: compass side the camera stands on, 180 = south)"""
import bpy, sys, os, math, tempfile, numpy as np
from mathutils import Vector
R = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../..'); a = sys.argv[sys.argv.index('--') + 1:]; W, H = 760, 520; C = 3 if len(a) > 5 else 2; ims = []; last = None
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x, sc.render.resolution_y = W, H; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_shadows = True; sh.show_backface_culling = True; sc.display.light_direction = (.5, .3, .8); sc.display.render_aa = '8'
sc.view_settings.view_transform = 'Standard'; sc.world = sc.world or bpy.data.worlds.new('w'); sc.world.color = (.45, .6, .8)
for q in a[1:]:
    p = q.split(':'); n = p[0]
    if n != last:
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        bpy.ops.import_scene.gltf(filepath=f'{R}/assets/landmarks/{n}.glb'); last = n
        for o in bpy.data.objects:
            if o.name.endswith('colonly') != ('col' in p[-1]): o.hide_render = True
        cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 32; cam.data.clip_end = 3000
    az, el, d = (float(x) for x in p[1:4]); t = Vector([float(x) for x in p[4].split(',')]) if len(p) > 4 and ',' in p[4] else Vector((0, 0, 8)); A, E = math.radians(az), math.radians(el)
    cam.location = t + Vector((math.sin(A) * math.cos(E), math.cos(A) * math.cos(E), math.sin(E))) * d; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(tempfile.gettempdir(), '_lm.png'); bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(os.path.join(tempfile.gettempdir(), '_lm.png'), check_existing=False); b = np.empty(W * H * 4, 'f4'); i.pixels.foreach_get(b); ims.append(b.reshape(H, W, 4)); bpy.data.images.remove(i)
while len(ims) % C: ims.append(np.ones((H, W, 4), 'f4'))
S = np.concatenate([np.concatenate(ims[i:i + C], 1) for i in range(0, len(ims), C)][::-1], 0); o = bpy.data.images.new('s', S.shape[1], S.shape[0]); o.pixels.foreach_set(S.ravel()); o.filepath_raw = f'{R}/data/raw/{a[0]}'; o.file_format = 'PNG'; o.save(); os.remove(os.path.join(tempfile.gettempdir(), '_lm.png'))
