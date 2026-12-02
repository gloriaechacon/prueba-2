import bpy
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import barycentric_transform
R=Path(__file__).resolve().parents[1];p=R/'public/utah/utah-lot-v4.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(p))
g=next(o for o in bpy.data.objects if o.type=='MESH' and 'sped del lote' in o.name);g.data.calc_loop_triangles();t=max((t for t in g.data.loop_triangles if abs(t.normal.z)>.9),key=lambda t:t.area)
coords=[g.matrix_world@g.data.vertices[i].co for i in t.vertices];uv=[Vector((*g.data.uv_layers.active.data[i].uv,0)) for i in t.loops];inv=g.matrix_world.inverted();changed=set()
for v in g.data.vertices:
 w=g.matrix_world@v.co
 if abs(w.x+7.766)<.003 or abs(w.x+8.985)<.003:
  w.x+=.602;v.co=inv@w;changed.add(v.index)
for l in g.data.loops:
 if l.vertex_index in changed:
  w=g.matrix_world@g.data.vertices[l.vertex_index].co;w.z=coords[0].z;g.data.uv_layers.active.data[l.index].uv=barycentric_transform(w,*coords,*uv).xy
print('CLOSED_LAWN_GAP',len(changed))
bpy.ops.export_scene.gltf(filepath=str(p),export_format='GLB',export_extras=True,export_draco_mesh_compression_enable=True,export_draco_position_quantization=16)
