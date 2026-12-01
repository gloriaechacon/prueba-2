import bpy
from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'public/utah/utah-lot-v4.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(p))
m=next(o.data.materials[0] for o in bpy.data.objects if o.type=='MESH' and 'sped del lote' in o.name)
bpy.ops.mesh.primitive_cube_add(size=1,location=((-7.103-6.503)/2,(-17.151-6.483)/2,-.175));o=bpy.context.object;o.name='Restored lawn beside aligned driveway';o.dimensions=(.6,10.668,.15);o.data.materials.append(m)
# Grass texture mapping follows the adjacent ground plane.
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
bpy.ops.export_scene.gltf(filepath=str(p),export_format='GLB',export_extras=True,export_draco_mesh_compression_enable=True,export_draco_position_quantization=16)
