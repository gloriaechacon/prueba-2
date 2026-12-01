import bpy,math
from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'public/bell/bell-plan-v5.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(p))
def mat(name,color):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=.8;return m
paper=mat('Magazine paper',(.78,.74,.63));cover=mat('Magazine muted blue cover',(.055,.12,.17));title=mat('Magazine cream print',(.75,.65,.46))
def box(name,loc,dims,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
box('Bell coffee-table magazine pages',(-2.74,-.83,.482),(.26,.18,.018),paper)
box('Bell coffee-table magazine cover',(-2.74,-.83,.493),(.265,.185,.003),cover)
box('Bell magazine cover title',(-2.74,-.777,.495),(.20,.018,.001),title)
box('Bell magazine cover photograph',(-2.74,-.843,.495),(.15,.075,.001),paper)
bpy.ops.export_scene.gltf(filepath=str(p),export_format='GLB',export_extras=True,export_draco_mesh_compression_enable=True,export_draco_position_quantization=16,export_draco_texcoord_quantization=16)
