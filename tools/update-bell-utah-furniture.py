from pathlib import Path
import bpy,math
from mathutils import Matrix
ROOT=Path(__file__).resolve().parents[1]
src=(ROOT/'tools/build-bell-closed.py').read_text(encoding='utf8');exec(compile(src.split("exec(compile(tail")[0],__file__,'exec'))
# Replace complete furniture sets, retaining architectural layout and closed doors.
for o in list(bpy.context.scene.objects):
 if o.type=='MESH' and (o.name.startswith(('Bell bed ','Bell living -','Bell sofa cushion')) or ('Bedroom ' in o.name and any(k in o.name for k in ['bed throw','throw drape','accent pillow']))):bpy.data.objects.remove(o,do_unlink=True)
for o in bpy.context.scene.objects:
 if o.type=='MESH' and ('Piso interior' in o.name or 'piso roble' in o.name or 'piso vestidor' in o.name):
  for m in o.data.materials:
   if m and m.use_nodes:
    for n in m.node_tree.nodes:
     if n.type=='MIX_RGB':n.inputs[2].default_value=(*rgb('713c28'),1)
before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(ROOT/'public/utah/utah-plan-v4.glb'));sources=[o for o in bpy.data.objects if o not in before];beds=[o for o in sources if o.type=='MESH' and o.name.startswith('Cama y mesitas')]
for label,cx,cy,angle in [('principal',2.70,-1.48,-math.pi/2),('2',-5.75,3.77,0),('3',-5.82,-1.97,math.pi)]:
 for source in beds:
  n=source.copy();n.data=source.data.copy();bpy.context.collection.objects.link(n);n.name='Bell original Utah bed '+label+' '+source.name;n.matrix_world=Matrix.Identity(4)
  for v in n.data.vertices:
   x,y,z=source.matrix_world@v.co;x+=5.5;y-=5.957;v.co=(cx+math.cos(angle)*x-math.sin(angle)*y,cy+math.sin(angle)*x+math.cos(angle)*y,z+.025)
sofas=['grp · Sala 06','grp · Sala 07','1#2 · Sala','Monaco - Braço · Sala 01','Monaco - Braço · Sala 02','Monaco - Braço · Sala 03','1 · Sala 01','1#1 · Sala 01','1#1 · Sala 02','1 · Sala 02','1 · Sala 03']
for source in sources:
 if source.type=='MESH' and source.name in sofas:
  n=source.copy();n.data=source.data.copy();bpy.context.collection.objects.link(n);n.name='Bell original Utah sofa '+source.name;n.matrix_world=Matrix.Identity(4)
  for v in n.data.vertices:
   x,y,z=source.matrix_world@v.co;v.co=(x-.07,y+2.05,z)
# Keep Utah textile maps as real materials instead of baking new dark seams into them.
original_materials={}
for o in bpy.context.scene.objects:
 if o.type=='MESH' and o.name.startswith('Bell original Utah'):
  for slot in o.material_slots:
   old=slot.material
   if old not in original_materials:
    new=old.copy();new.name='Utah original furniture '+old.name;original_materials[old]=new
   slot.material=original_materials[old]
for o in sources:bpy.data.objects.remove(o,do_unlink=True)
print('RESTORED_BEDS',len(beds)*3,'SOFA',sum(o.name.startswith('Bell original Utah sofa') for o in bpy.data.objects),flush=True)
tail=tail.replace('scene.cycles.samples=32','scene.cycles.samples=16').replace("'bell clean plaster']","'bell clean plaster','utah original furniture']")
exec(compile(tail,__file__,'exec'))
