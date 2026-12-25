"""Turns a height picture from relief.py into real shape, so the outline is uneven and side light throws shadows. Run it in Blender 4.2 or newer:

  blender -b --factory-startup -P relief_mesh.py -- wall  maps/wall out.glb --w 3 --h 2.7 --d .3375
  blender -b --factory-startup -P relief_mesh.py -- post  maps/post out.glb --w .2 --h 2.6          round post
  blender -b --factory-startup -P relief_mesh.py -- beam  maps/post out.glb --w .16 --d .2 --h 3    square, edges knocked off

  --step 4       one point every so many millimetres. Joints of 10 mm need 4 or less
  --keep 0.3     share of triangles that stays: flat places need fewer
The relief runs round the corners. Stands on the ground, in metres, with its materials on it. For Unreal turn Nanite on when importing."""
import argparse, json, math, os, sys
import bpy
import numpy as np


def height(path, info):
    im = bpy.data.images.load(path + '_H.png'); im.colorspace_settings.name = 'Non-Color'; n = im.size[0]; a = np.empty(n * n * 4, 'f4'); im.pixels.foreach_get(a); bpy.data.images.remove(im); H = a.reshape(n, n, 4)[..., 0]
    def at(u, v):
        x, y = u / info['size_m'] * n - .5, v / info['size_m'] * n - .5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); p, q = x - i, y - j; g = lambda a, b: H[(j + b) % n, (i + a) % n]; return ((g(0, 0) * (1 - p) + g(1, 0) * p) * (1 - q) + (g(0, 1) * (1 - p) + g(1, 1) * p) * q - info['middle']) * info['depth_m']
    return at


def material(path, info, bumps=True):
    m = bpy.data.materials.new(os.path.basename(path)); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    def tex(k, data): n = t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(os.path.abspath(path + f'_{k}.png'), check_existing=True); n.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return n
    t.links.new(tex('D', False).outputs[0], b.inputs['Base Color']); s = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(tex('ARM', True).outputs[0], s.inputs[0]); t.links.new(s.outputs[1], b.inputs['Roughness'])
    if bumps: n = t.nodes.new('ShaderNodeNormalMap'); t.links.new(tex('N', True).outputs[0], n.inputs['Color']); t.links.new(n.outputs[0], b.inputs['Normal'])
    return m


def outline(kind, w, d, step):
    """Points of the ground plan, their direction outwards and the way along the edge."""
    if kind == 'post': k = max(24, round(math.pi * w / step)); a = np.arange(k + 1) / k * 2 * math.pi; return np.stack([np.cos(a), np.sin(a)], 1) * w / 2, np.stack([np.cos(a), np.sin(a)], 1), a * w / 2
    r = min(w, d) * (.05 if kind == 'beam' else .008); P, N = [], []; c = [(w / 2 - r, -d / 2 + r, -math.pi / 2), (w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, math.pi / 2), (-w / 2 + r, -d / 2 + r, math.pi)]
    def line(p, q, n): k = max(1, round(math.dist(p, q) / step)); [(P.append((p[0] + (q[0] - p[0]) * i / k, p[1] + (q[1] - p[1]) * i / k)), N.append(n)) for i in range(k)]
    line((-w / 2 + r, -d / 2), (w / 2 - r, -d / 2), (0, -1)); e = [((w / 2, -d / 2 + r), (w / 2, d / 2 - r), (1, 0)), ((w / 2 - r, d / 2), (-w / 2 + r, d / 2), (0, 1)), ((-w / 2, d / 2 - r), (-w / 2, -d / 2 + r), (-1, 0)), None]; q = max(2, round(r * 1.57 / step))
    for (x, y, a0), s in zip(c, e):
        for i in range(q): a = a0 + math.pi / 2 * i / q; P.append((x + r * math.cos(a), y + r * math.sin(a))); N.append((math.cos(a), math.sin(a)))
        if s: line(*s)
    P.append(P[0]); N.append(N[0]); P, N = np.array(P), np.array(N); return P, N, np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]


def build(kind, path, w, d, h, step=.004, relief=True, bumps=True, off=(0, 0), name=None):
    info = json.load(open(path + '.json')); T = info['size_m']; at = height(path, info)
    if info['kind'] in ('brick', 'plaster') and kind == 'wall': w, d = (max(1, round(x / .3375)) * .3375 for x in (w, d)); h = max(1, round(h / .075)) * .075                                      # whole bricks at the corners
    P, N, s = outline(kind, w, d, step); turns = s[-1]; s = s + off[0] - (.0 if kind == 'post' else -.0); whole = max(1, round(turns / T * (8 if kind != 'wall' else 1))) * T / (8 if kind != 'wall' else 1); u = s if kind == 'wall' else s
    z = np.linspace(0, h, max(2, round(h / step) + 1)); k = len(P); S, Z = np.meshgrid(u, z); D = at(S, Z + off[1]) if relief else 0 * S
    fade = np.minimum(1, np.minimum(s - s[0], s[-1] - s) / .03) if kind != 'wall' else np.ones(k)                                                                      # the picture doesn't close round a post: meet softly at the back
    D = D * fade + (D[:, :1] + D[:, -1:]) / 2 * (1 - fade); x, y = P[:, 0] + N[:, 0] * D, P[:, 1] + N[:, 1] * D; x[:, -1], y[:, -1] = x[:, 0], y[:, 0]; V = np.stack([x, y, np.broadcast_to(z[:, None], x.shape)], -1).reshape(-1, 3); i = np.arange(len(z) * k).reshape(len(z), k); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); caps = [i[0, :-1][::-1], i[-1, :-1]]; L = np.concatenate([F.ravel(), *caps]); me = bpy.data.meshes.new(name or kind); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(len(L)); me.loops.foreach_set('vertex_index', L); size = np.r_[np.full(len(F), 4), [len(c) for c in caps]]; me.polygons.add(len(size)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(size)[:-1]]); me.polygons.foreach_set('loop_total', size); me.update(calc_edges=True)
    uv = np.stack([S, Z + off[1]], -1).reshape(-1, 2) / T; q = uv[L]; m = len(caps[0]) * 2; q[-m:] = V[L[-m:], :2] / T; me.uv_layers.new(name='uv').data.foreach_set('uv', q.astype('f4').ravel()); me.polygons.foreach_set('use_smooth', np.r_[np.ones(len(F), bool), False, False]); me.materials.append(material(path, info, bumps)); o = bpy.data.objects.new(name or kind, me); bpy.context.collection.objects.link(o); return o


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('kind', choices=['wall', 'post', 'beam']); p.add_argument('maps'); p.add_argument('out'); p.add_argument('--w', type=float, default=3); p.add_argument('--h', type=float, default=2.7); p.add_argument('--d', type=float, default=.3375); p.add_argument('--step', type=float, default=4); p.add_argument('--keep', type=float, default=.3); a = p.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    if not os.path.isfile(a.maps + '.json'): sys.exit(f'{a.maps}.json is missing: make the pictures with relief.py first')
    if min(a.w, a.h, a.d, a.step) <= 0 or not 0 < a.keep <= 1: sys.exit('sizes must be above 0, --keep between 0 and 1')
    if 2 * (a.w + a.d) * a.h / (a.step / 1000) ** 2 > 6e6: sys.exit('that is more than 6 million squares. Make a smaller piece and repeat it, or a larger --step')
    bpy.ops.wm.read_factory_settings(use_empty=True); o = build(a.kind, a.maps, a.w, a.d, a.h, a.step / 1000); bpy.context.view_layer.objects.active = o; o.select_set(True)
    if a.keep < 1: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = a.keep; bpy.ops.object.modifier_apply(modifier='d')
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True); bpy.ops.export_scene.gltf(filepath=os.path.abspath(a.out), use_selection=True, export_image_format='JPEG'); x, y, z = o.dimensions; o.data.calc_loop_triangles(); print(f'{a.out}: {len(o.data.loop_triangles):,} triangles, {x:.3f} x {y:.3f} x {z:.3f} m')


if __name__ == '__main__': main()
