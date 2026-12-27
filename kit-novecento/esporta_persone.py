"""python esporta_persone.py [quota] [nomi] — GLB leggeri delle persone in uscita/asset/ (quota: parte di triangoli tenuta). Colori sui vertici, nessuna texture."""
import sys
from pathlib import Path
import bpy
D = Path(__file__).parent; q = float(sys.argv[1]) if len(sys.argv) > 1 else .12; (D / 'uscita/asset').mkdir(parents=True, exist_ok=True)
for n in sys.argv[2:] or [f.stem for f in sorted((D / 'persone').glob('*_base.blend'))]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(D / f'persone/{n}.blend')) as (_, a): a.objects = [n]
    o = a.objects[0]; bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = q
    for w in o.data.materials: t = w.node_tree; p = t.nodes['Principled BSDF']; v = next(x for x in t.nodes if x.type == 'VERTEX_COLOR'); t.links.new(v.outputs[0], p.inputs['Base Color'])
    f = D / f'uscita/asset/{n}.glb'; bpy.ops.export_scene.gltf(filepath=str(f), export_apply=True, export_vertex_color='MATERIAL'); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(f)); g = [x for x in bpy.data.objects if x.type == 'MESH']; print('GLB', n, sum(len(x.data.polygons) for x in g), 'triangoli', f.stat().st_size // 1024, 'KB', [a.name for a in g[0].data.color_attributes], flush=True)
