import bpy,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(ROOT/'public/utah/utah-plan-v4.glb'))
placements=[]
for o in bpy.context.scene.objects:
 if o.type=='MESH' and o.name.startswith('VASO SANITARIO'):
  pts=[o.matrix_world@v.co for v in o.data.vertices];lo=Vector(tuple(min(v[k] for v in pts) for k in range(3)));hi=Vector(tuple(max(v[k] for v in pts) for k in range(3)));center=(lo+hi)/2;top=[v for v in pts if v.z>.65];tank=sum(top,Vector())/len(top);direction=tank-center;angle=math.atan2(direction.y,direction.x)-math.pi/2;placements.append((o.name,center.x,center.y,angle))
bpy.ops.wm.read_factory_settings(use_empty=True)
m=bpy.data.materials.new('Utah complete white porcelain');m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.94,.94,.94,1);bs.inputs['Roughness'].default_value=.22
parts=[]
def finish(o,name):
 o.name=name;o.data.materials.append(m);parts.append(o)
 for p in o.data.polygons:p.use_smooth=True
 return o
def box(name,loc,dims,bevel):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o=finish(o,name);mod=o.modifiers.new('Ceramic soft edges','BEVEL');mod.width=bevel;mod.segments=5;bpy.ops.object.modifier_apply(modifier=mod.name);o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
for name,x,y,ang in placements:
 start=len(parts)
 box(name+' pedestal',(0,-.055,.15),(.23,.38,.30),.065)
 # Continuous closed bowl shell, rounded sides and underside.
 verts=[];faces=[];rings=[(.18,.12,.17),(.27,.145,.21),(.36,.18,.255),(.405,.18,.255)]
 for z,rx,ry in rings:
  for i in range(48):a=2*math.pi*i/48;verts.append((rx*math.cos(a),-.065+ry*math.sin(a),z))
 for j in range(len(rings)-1):
  for i in range(48):faces.append((j*48+i,j*48+(i+1)%48,(j+1)*48+(i+1)%48,(j+1)*48+i))
 faces.extend([tuple(reversed(range(48))),tuple(range(144,192))]);me=bpy.data.meshes.new('Complete bowl shell');me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name+' bowl',me);bpy.context.collection.objects.link(o);finish(o,o.name)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=16,location=(0,-.065,.42));o=bpy.context.object;o.scale=(.183,.258,.024);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);finish(o,name+' closed seat lid')
 box(name+' tank',(0,.239,.56),(.35,.17,.43),.035)
 box(name+' tank lid',(0,.239,.788),(.36,.18,.026),.012)
 for o in parts[start:]:
  o.location=Vector((x+math.cos(ang)*o.location.x-math.sin(ang)*o.location.y,y+math.sin(ang)*o.location.x+math.cos(ang)*o.location.y,o.location.z));o.rotation_euler.z+=ang
bpy.ops.export_scene.gltf(filepath=str(ROOT/'public/utah/utah-toilets-v4.glb'),export_format='GLB',export_draco_mesh_compression_enable=True)
print('COMPLETE_TOILETS',len(placements))
