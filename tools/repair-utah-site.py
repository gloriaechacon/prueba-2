import bpy,bmesh
from pathlib import Path
from mathutils import Matrix
R=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
p=R/'public/utah/utah-lot-v4.glb';bpy.ops.import_scene.gltf(filepath=str(p))
for o in list(bpy.context.scene.objects):
 if o.type!='MESH':continue
 if o.name=='Entrada de autos':o.location.x+=.6
 if o.name=='camino al anexo':o.location.x+=.6
 if o.name=='porches y camino de entrada':
  # Keep the rear landing, remove duplicate entrance slab and rebuild continuous front connector.
  bm=bmesh.new();bm.from_mesh(o.data)
  bmesh.ops.delete(bm,geom=[v for v in bm.verts if (o.matrix_world@v.co).y<0],context='VERTS');bm.to_mesh(o.data);bm.free()
  o.location.x+=.6
  mat=o.data.materials[0]
  bpy.ops.mesh.primitive_cube_add(size=1,location=((-4.064-.705)/2,(-7.599-6.484)/2,-.11))
  c=bpy.context.object;c.name='Aligned front path';c.dimensions=(4.064-.705,7.599-6.484,.08);c.data.materials.append(mat)
bpy.ops.export_scene.gltf(filepath=str(p),export_format='GLB',export_extras=True,export_draco_mesh_compression_enable=True,export_draco_position_quantization=16)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(R/'public/utah/utah-plan-v4.glb'))
door=next(o for o in bpy.data.objects if o.name.startswith('Puerta interior') and 'Pasillo 01' in o.name)
w=door.matrix_world.copy();door.parent=None;door.matrix_world=Matrix.Identity(4)
for v in door.data.vertices:
 p=w@v.co;v.co=(-6.99+(p.y+1.6105),3.181+(p.x-2.213)*1.008/.8,p.z+.024)
for o in list(bpy.data.objects):
 if o!=door:bpy.data.objects.remove(o,do_unlink=True)
door.name='Utah detailed annex door'
m=bpy.data.materials.new('Utah detailed annex door');m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(1,1,1,1);bs.inputs['Roughness'].default_value=.48
door.data.materials.clear();door.data.materials.append(m)
bpy.ops.export_scene.gltf(filepath=str(R/'public/utah/utah-annex-door-v5.glb'),export_format='GLB',export_draco_mesh_compression_enable=True,export_draco_position_quantization=16)
