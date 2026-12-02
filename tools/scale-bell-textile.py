import bpy
from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'public/bell/bell-plan-v5.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(p))
count=0
for o in bpy.data.objects:
 if o.type!='MESH':continue
 ids={i for i,m in enumerate(o.data.materials) if 'Bell beige woven sofa' in m.name}
 if not ids:continue
 uv=o.data.uv_layers.get('UVMap') or o.data.uv_layers[0]
 for f in o.data.polygons:
  if f.material_index not in ids:continue
  axis=max(range(3),key=lambda i:abs(f.normal[i]));axes=[i for i in range(3) if i!=axis]
  for li in f.loop_indices:
   w=o.matrix_world@o.data.vertices[o.data.loops[li].vertex_index].co;uv.data[li].uv=(w[axes[0]]/.35,w[axes[1]]/.35)
  count+=1
print('TEXTILE_FACES',count)
bpy.ops.export_scene.gltf(filepath=str(p),export_format='GLB',export_extras=True,export_draco_mesh_compression_enable=True,export_draco_position_quantization=16,export_draco_texcoord_quantization=16)
