"""One picture with three views of a GLB: front, slanting, close. Light from one side, so that depth shows. Needs Blender 4.2 or newer.

  blender -b --factory-startup -P shot.py -- part.glb part_look.jpg [height in pixels, 560]

A pale figure of 1.75 m stands beside things higher than a metre, for the size."""
import math, os, sys, tempfile
import bpy, numpy as np
from mathutils import Vector

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if len(A) < 2 or not os.path.isfile(A[0]): print('blender -b --factory-startup -P shot.py -- part.glb out.jpg'); sys.exit(1)
H = int(A[2]) if len(A) > 2 else 560
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(A[0])); S = bpy.context.scene; bpy.context.view_layer.update()
for m in bpy.data.materials: m.use_backface_culling = True                              # like an engine: a face that looks the wrong way is a hole
P = [o.matrix_world @ Vector(c) for o in S.objects if o.type == 'MESH' for c in o.bound_box]
if not P: print('nothing in this file'); sys.exit(1)
lo, hi = (Vector([f(p[i] for p in P) for i in range(3)]) for f in (min, max)); mid, size = (lo + hi) / 2, hi - lo


def mat(name, c): m = bpy.data.materials.new(name); m.use_nodes = True; n = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); n.inputs['Base Color'].default_value = (*c, 1); n.inputs['Roughness'].default_value = .9; return m


bpy.ops.mesh.primitive_plane_add(size=200, location=(mid.x, mid.y, lo.z - .002)); bpy.context.object.data.materials.append(mat('ground', (.18, .18, .18)))
if size.z > 1: bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(lo.x - .45, lo.y - .3, lo.z + .875)); o = bpy.context.object; o.scale = (.22, .14, .875); o.data.materials.append(mat('figure', (.7, .7, .7))); bpy.ops.object.shade_smooth()
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; b = next(x for x in W.node_tree.nodes if x.type == 'BACKGROUND'); b.inputs[0].default_value = (.55, .65, .8, 1); b.inputs[1].default_value = .55
L = bpy.data.lights.new('sun', 'SUN'); L.energy = 3.6; L.color = (1, .93, .82); L.angle = .01; o = bpy.data.objects.new('sun', L); S.collection.objects.link(o); o.rotation_euler = (math.radians(52), 0, math.radians(-48))
C = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', C); S.collection.objects.link(cam); S.camera = cam; C.sensor_fit = 'VERTICAL'; C.angle = math.radians(32); C.clip_start = .02
for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: S.render.engine = e; break
    except TypeError: pass
for k, v in (('taa_render_samples', 24), ('use_raytracing', True), ('use_shadows', True)):
    if hasattr(S.eevee, k): setattr(S.eevee, k, v)
S.view_settings.view_transform = 'AgX'; S.render.resolution_y = H; S.render.image_settings.file_format = 'PNG'; out = []
wide = max(.5, min(2.2, (size.x + (.9 if size.z > 1 else 0)) / size.z * 1.12)); far = max(size.z, size.x / 2.2, .2) / 2 / math.tan(C.angle / 2) * 1.15
for i, (at, look, w) in enumerate((((mid.x - (.3 if size.z > 1 else 0), lo.y - far, mid.z), mid, wide), ((mid.x - far * .8, lo.y - far * .75, mid.z + size.z * .1), mid, max(.8, wide)), ((mid.x - far * .3, lo.y - far * .32, lo.z + size.z * .62), Vector((mid.x, lo.y, lo.z + size.z * .5)), .9))):
    cam.location = at; cam.rotation_euler = (look - cam.location).to_track_quat('-Z', 'Y').to_euler(); S.render.resolution_x = int(H * w); f = os.path.join(tempfile.gettempdir(), f'shot_{os.getpid()}_{i}.png'); S.render.filepath = f; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f); im.colorspace_settings.name = 'Non-Color'; a = np.empty(len(im.pixels), 'f'); im.pixels.foreach_get(a); out += [a.reshape(im.size[1], im.size[0], 4), np.ones((H, 6, 4), 'f')]; os.remove(f)
a = np.concatenate(out[:-1], 1); im = bpy.data.images.new('sheet', a.shape[1], a.shape[0]); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(a.ravel()); im.file_format = 'JPEG'; im.filepath_raw = os.path.abspath(A[1]); im.save(); print(f'{A[1]}: front, slanting, close. {size.x:.2f} x {size.z:.2f} x {size.y:.2f} m')
