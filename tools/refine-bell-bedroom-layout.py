"""Restore the original white car and resolve Bell's bedroom circulation and cabinet seams."""
from pathlib import Path
import bpy,bmesh,math
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT.parent/'outputs/bell-bedroom-layout';OUT.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ROOT.parent/'outputs/bell-utah-match/bell-utah-matched-source.blend'))
src=(ROOT/'tools/build-bell-reference.py').read_text(encoding='utf8')
exec(src[src.index('def rgb('):src.index('cream=mat(')])
exec(src[src.index('def assign('):src.index('# Existing materials')])
exec(src[src.index('def fix_garage_normal('):src.index('# Prepare one lighting atlas')])
def bbox(o):
 ps=[o.matrix_world@v.co for v in o.data.vertices];return Vector([min(p[i] for p in ps) for i in range(3)]),Vector([max(p[i] for p in ps) for i in range(3)])
def transform(o,fn):
 M=o.matrix_world.copy();o.data=o.data.copy();o.parent=None;o.matrix_world=Matrix.Identity(4)
 for v in o.data.vertices:v.co=fn(M@v.co)
for o in list(bpy.context.scene.objects):
 if o.name.startswith('Bell CC0 electric GT'):bpy.data.objects.remove(o,do_unlink=True)
# Southwest bedroom: headboard against the west wall, facing its existing east-wall TV.
for o in bpy.context.scene.objects:
 if o.type=='MESH' and o.name.startswith('Bell original Utah bed 3 '):
  transform(o,lambda p:Vector((-6.318+(p.y+2.41),-1.97-(p.x+5.82),p.z)))
 # Preserve the suite headboard against the garage wall; clear the bathroom approach.
 if o.type=='MESH' and o.name.startswith('Bell original Utah bed principal '):o.location.y-=.25
# Rear bedroom TV: south wall, west of the doorway, not on the closet front.
for name in ['Bedroom TV bedroom2','Bedroom screen bedroom2']:
 o=bpy.data.objects.get(name)
 if o:
  lo,hi=bbox(o);c=(lo+hi)/2;front='screen' in name
  transform(o,lambda p:Vector((-5.78+(p.y-c.y),2.052-(p.x-c.x) if front else 2.025+(p.x-c.x),p.z)))
# Side-table bases use the bed-frame timber; retain the pale table tops.
dark=next(o for o in bpy.context.scene.objects if o.name.startswith('Bell original Utah bed 2 ') and o.name.endswith('01')).data.materials[0]
for label,pair in [('2',(0,1)),('3',(2,3)),('principal',(4,5))]:
 tables=[next(o for o in bpy.context.scene.objects if o.name.startswith('Bell original Utah bed '+label+' ') and o.name.endswith(suffix)) for suffix in ['08','09']]
 for table,number in zip(tables,pair):
  lo,hi=bbox(table);table.data.materials.append(dark);idx=len(table.data.materials)-1
  for f in table.data.polygons:
   z=sum((table.matrix_world@table.data.vertices[i].co).z for i in f.vertices)/len(f.vertices)
   if z<hi.z-.035:f.material_index=idx
  suffix='' if number==0 else '.'+str(number).zfill(3)
  base=bpy.data.objects['Bedside ceramic lamp'+suffix];shade=bpy.data.objects['Bedside linen shade'+suffix];bl,bh=bbox(base);c=(lo+hi)/2;bc=(bl+bh)/2;move=Vector((c.x-bc.x,c.y-bc.y,hi.z+.002-bl.z))
  base.location+=move;shade.location+=move
  print('LAMP_SUPPORTED',label,number,'center',c.x,c.y,'tabletop',hi.z,flush=True)
# Keep furniture surfaces lit in real time so old baked black seams cannot return.
cream=mat('Bell soft cream cabinetry','e6ddcd',.5)
edge=mat('Bell light cream handles','f3ecdf',.43)
stone=mat('Bell soft ivory counter','f5f0e6',.35)
shelf=mat('Bell soft shelf timber','ffffff',.58)
tex=shelf.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(ROOT.parent/'outputs/utah-floor-texture.png'));shelf.node_tree.links.new(tex.outputs['Color'],shelf.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 if 'cabinet' in o.name.lower() and o.name.startswith('Bell '):assign(o,edge if 'handle' in o.name.lower() else cream)
 if o.name in ['Bell rear white counter','Bell range counter','Bell range counter.001','Bell range white splashback']:assign(o,stone)
 if o.name.startswith('69 '):assign(o,shelf)
# Restore the original compact Mercedes from Utah, in white, with corrected normals.
before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(ROOT/'public/utah/utah-plan-v4.glb'));imported=[o for o in bpy.data.objects if o not in before]
car=next(o for o in imported if o.name.startswith('Auto (Mercedes-Benz GLA)'));lo,hi=bbox(car);center=(lo+hi)/2
transform(car,lambda p:Vector((p.x-center.x,p.y-center.y,p.z-lo.z)))
for slot in car.material_slots:
 m=slot.material.copy();slot.material=m;m.name='Restored white GLA '+m.name
 if 'CarPaint' in m.name:
  bs=m.node_tree.nodes.get('Principled BSDF')
  if bs:
   for link in list(bs.inputs['Base Color'].links):m.node_tree.links.remove(link)
   bs.inputs['Base Color'].default_value=(.93,.93,.93,1);bs.inputs['Metallic'].default_value=.18;bs.inputs['Roughness'].default_value=.32
 for n in list(m.node_tree.nodes):
  if n.type=='GROUP' and n.node_tree and 'glTF Material Output' in n.node_tree.name:m.node_tree.nodes.remove(n)
car.name='Original white compact SUV';bm=bmesh.new();bm.from_mesh(car.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(car.data);bm.free()
for o in imported:
 if o!=car:bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.object.select_all(action='DESELECT');car.select_set(True);bpy.context.view_layer.objects.active=car
bpy.ops.export_scene.gltf(filepath=str(ROOT/'public/assets/models/original-white-suv-v5.glb'),export_format='GLB',use_selection=True,export_draco_mesh_compression_enable=True)
car.location=(5.60,-.65,.04)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'bell-layout-source.blend'))
tail='# Prepare one lighting atlas'+src.split('# Prepare one lighting atlas',1)[1]
tail=tail.replace('scene.cycles.samples=32','scene.cycles.samples=16').replace('island_margin=.0015','island_margin=.004')
tail=tail.replace("'bell white satin doors']","'bell white satin doors','bell matched utah plaster','brushed aluminum','restored white gla','bell utah window','bell utah detailed interior door','bell soft cream','bell light cream','bell soft ivory','bell soft shelf']")
exec(compile(tail,__file__,'exec'))
