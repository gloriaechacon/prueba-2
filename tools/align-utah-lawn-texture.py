import bpy
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import barycentric_transform
R=Path(__file__).resolve().parents[1];p=R/'public/utah/utah-lot-v4.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(p))
g=next(o for o in bpy.data.objects if o.type=='MESH' and 'sped del lote' in o.name);g.data.calc_loop_triangles()
t=max((t for t in g.data.loop_triangles if abs(t.normal.z)>.9),key=lambda t:t.area)
coords=[g.matrix_world@g.data.vertices[i].co for i in t.vertices];uv=[Vector((*g.data.uv_layers.active.data[i].uv,0)) for i in t.loops]
o=bpy.data.objects['Restored lawn beside aligned driveway']
for l in o.data.loops:
 w=o.matrix_world@o.data.vertices[l.vertex_index].co;w.z=coords[0].z;q=barycentric_transform(w,*coords,*uv);o.data.uv_layers.active.data[l.index].uv=q.xy
bpy.ops.export_scene.gltf(filepath=str(p),export_format='GLB',export_extras=True,export_draco_mesh_compression_enable=True,export_draco_position_quantization=16)
