"""Bell follow-up: use Utah joinery, match plaster, and refine requested details."""
import bpy,math,bmesh,json,random
from pathlib import Path
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT.parent/'outputs/bell-utah-match';OUT.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ROOT.parent/'outputs/bell-finish-review/bell-finish-source.blend'))
src=(ROOT/'tools/build-bell-reference.py').read_text(encoding='utf8')
exec(src[src.index('def rgb('):src.index('cream=mat(')])
exec(src[src.index('def assign('):src.index('# Existing materials')])
exec(src[src.index('def fix_garage_normal('):src.index('# Prepare one lighting atlas')])
# Preserve completed furnishings and kitchen; remove bedroom rugs and old vehicle.
for o in list(bpy.context.scene.objects):
 if o.name.startswith('Bell CC0 sedan') or (o.name.startswith('Bedroom ') and 'woven rug' in o.name):bpy.data.objects.remove(o,do_unlink=True)
# Double screen area without crossing the bedroom door openings.
for o in bpy.context.scene.objects:
 if o.type=='MESH' and o.name.startswith(('Bedroom TV ','Bedroom screen ')):
  o.scale.y*=1.65;o.scale.z*=1.65
# Move the complete secondary toilet, including the tank and base, to its rear wall.
bath=next(o for o in bpy.context.scene.objects if o.name.startswith('67 '))
ids=set()
for f in bath.data.polygons:
 matname=bath.data.materials[f.material_index].name.lower()
 pts=[bath.matrix_world@bath.data.vertices[i].co for i in f.vertices]
 if ('white' in matname or 'acero' in matname) and all(-6.40<p.x<-5.90 and 1.05<p.y<1.88 for p in pts):ids.update(f.vertices)
if ids:
 rear=max((bath.matrix_world@bath.data.vertices[i].co).y for i in ids);shift=1.874-rear
 for i in ids:bath.data.vertices[i].co.y+=shift
 print('TOILET_REAR',rear,'SHIFT',shift,'VERTICES',len(ids),flush=True)
for m in bpy.data.materials:
 if m.name.startswith('Bell beige porcelain floor'):
  for n in m.node_tree.nodes:
   if n.type=='TEX_BRICK':
    n.inputs['Color1'].default_value=(*rgb('e0d3bd'),1);n.inputs['Color2'].default_value=(*rgb('eae2d3'),1);n.inputs['Mortar'].default_value=(*rgb('c9bcaa'),1)
# Rich timber on closet fronts and shelves, distinct from white room doors.
closet=mat('Bell natural oak closet','9b7048',.48)
n=closet.node_tree.nodes;l=closet.node_tree.links;co=n.new('ShaderNodeTexCoord');sc=n.new('ShaderNodeVectorMath');sc.operation='MULTIPLY';sc.inputs[1].default_value=(35,35,2);l.new(co.outputs['Object'],sc.inputs[0]);noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=2;l.new(sc.outputs[0],noise.inputs['Vector']);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*rgb('765032'),1);r.color_ramp.elements[1].color=(*rgb('bc9367'),1);l.new(noise.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],n.get('Principled BSDF').inputs['Base Color'])
for o in bpy.context.scene.objects:
 if o.type=='MESH' and (o.name.startswith('Bell accordion closet') or o.name.startswith('69 ')):assign(o,closet)
# Read exact sources from Utah before building replacements.
before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(ROOT/'public/utah/utah-plan-v4.glb'));imported=[o for o in bpy.data.objects if o not in before]
utahwall=next(m for o in imported if o.type=='MESH' for m in o.data.materials if m and 'Muro' in m.name and 'blanco' in m.name).copy();utahwall.name='Bell matched Utah plaster'
for o in bpy.context.scene.objects:
 if o in imported or o.type!='MESH':continue
 for slot in o.material_slots:
  if slot.material and any(s in slot.material.name.lower() for s in ['clean plaster','facade warm white trim']):slot.material=utahwall
# Copy Utah's full door profile, without flattening its relief or handles.
door=next(o for o in imported if o.name=='Puerta interior · Pasillo 01');doorMat=door.data.materials[0].copy();doorMat.name='Bell Utah detailed interior door'
bs=doorMat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(1,1,1,1);bs.inputs['Roughness'].default_value=.48
openings=[(-4.394,1.9305,0,.864),(-3.861,1.8795,1,.915),(-4.394,-.3555,0,.864),(-5.029,.737,1,.762),(.2035,-.508,1,.914),(.7365,.1525,0,.813),(3.3525,.1525,0,.813),(3.861,3.810,1,.914),(5.385,2.845,0,.914)]
for o in list(bpy.context.scene.objects):
 if o not in imported and o.name.startswith('Bell Utah style'):bpy.data.objects.remove(o,do_unlink=True)
for i,(cx,cy,axis,width) in enumerate(openings):
 o=door.copy();o.data=door.data.copy();bpy.context.collection.objects.link(o);o.parent=None;o.matrix_world=Matrix.Identity(4);o.name='Bell copied Utah paneled door '+str(i)
 for v in o.data.vertices:
  p=door.matrix_world@v.co;u=(p.x-2.213)*(width-.012)/.8;d=p.y+1.6105;v.co=(cx+(d if axis else u),cy+(u if axis else d),p.z+.024)
 assign(o,doorMat)
# Find Bell's six window openings from the frame geometry, preserving their sizes.
frame=next(o for o in bpy.context.scene.objects if o not in imported and o.name.startswith('40 '));groups=[]
for front in [True,False]:
 faces=[f for f in frame.data.polygons if (sum(frame.data.vertices[i].co.y for i in f.vertices)/len(f.vertices)<0)==front]
 intervals=sorted((min(frame.data.vertices[i].co.x for i in f.vertices),max(frame.data.vertices[i].co.x for i in f.vertices)) for f in faces)
 merged=[]
 for lo,hi in intervals:
  if merged and lo<=merged[-1][1]+.002:merged[-1][1]=max(hi,merged[-1][1])
  else:merged.append([lo,hi])
 for lo,hi in merged:
  vs=[frame.data.vertices[i] for f in faces for i in f.vertices if lo-.002<=frame.data.vertices[i].co.x<=hi+.002]
  if hi-lo>.2:groups.append((lo,hi,min(v.co.y for v in vs),max(v.co.y for v in vs),min(v.co.z for v in vs),max(v.co.z for v in vs)))
window=next(o for o in imported if o.name=='Ventana · Casa 01');addon=[]
for i,(x0,x1,y0,y1,z0,z1) in enumerate(groups):
 o=window.copy();o.data=window.data.copy();bpy.context.collection.objects.link(o);o.parent=None;o.matrix_world=Matrix.Identity(4);o.name='Bell copied Utah window '+str(i)
 for v in o.data.vertices:
  p=window.matrix_world@v.co;v.co=(x0+(p.x-1.58)*(x1-x0)/.97,(y0+y1)/2+(p.y+7.167),z0+(p.z-.435)*(z1-z0)/1.6)
 for slot in o.material_slots:
  m=slot.material.copy();m.name='Bell Utah window '+m.name;slot.material=m
 addon.append(o)
bpy.data.objects.remove(frame,do_unlink=True)
# Retain the full-height sliding opening and match its frame to Utah's profile material.
frameMat=next(m for m in window.data.materials if 'hhhVentanas' in m.name).copy();frameMat.name='Bell Utah window frame'
slider=next(o for o in bpy.context.scene.objects if o not in imported and o.name.startswith('44 '));assign(slider,frameMat);addon.append(slider)
glass=next(o for o in bpy.context.scene.objects if o not in imported and o.name.startswith('41 '));bm=bmesh.new();bm.from_mesh(glass.data)
remove=[]
for f in bm.faces:
 p=f.calc_center_median()
 if any(x0-.03<p.x<x1+.03 and y0-.1<p.y<y1+.1 and z0-.05<p.z<z1+.05 for x0,x1,y0,y1,z0,z1 in groups):remove.append(f)
bmesh.ops.delete(bm,geom=remove,context='FACES');bm.to_mesh(glass.data);bm.free();addon.append(glass)
for o in imported:bpy.data.objects.remove(o,do_unlink=True)
print('UTAH_WINDOWS_COPIED',len(groups),groups,flush=True)
# Replace round leaf blobs with curved, pointed leaves and visible stems.
pots=next(o for o in bpy.context.scene.objects if o.name.startswith('71 '));bm=bmesh.new();bm.from_mesh(pots.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if any(k in pots.data.materials[f.material_index].name.lower() for k in ['hoja','vegetaci'])],context='FACES');bm.to_mesh(pots.data);bm.free();addon.append(pots)
leafMats=[mat('Bell pointed foliage '+str(i),c,.68) for i,c in enumerate(['345736','496f40','5d7b49'])]
for plant,cx in enumerate([-3.13,.072]):
 cy=-4.657
 for j in range(22):
  angle=j*2.399;length=.38+(j%5)*.045;rad=.16+(j%4)*.055;z=.31
  start=Vector((cx,cy,z));end=Vector((cx+math.cos(angle)*rad,cy+math.sin(angle)*rad,z+length));side=Vector((-math.sin(angle),math.cos(angle),0));verts=[]
  for k in range(7):
   t=k/6;center=start.lerp(end,t)+Vector((math.cos(angle)*.14*math.sin(math.pi*t),math.sin(angle)*.14*math.sin(math.pi*t),.08*math.sin(math.pi*t)));width=.075*math.sin(math.pi*t)**.8
   verts.extend([tuple(center-side*width),tuple(center+Vector((0,0,.018*math.sin(math.pi*t)))),tuple(center+side*width)])
  faces=[]
  for k in range(6):
   for q in range(2):a=k*3+q;faces.append((a,a+3,a+4,a+1))
  mesh=bpy.data.meshes.new('Pointed leaf blade');mesh.from_pydata(verts,[],faces);mesh.update();o=bpy.data.objects.new('Bell entry leaf '+str(plant)+' '+str(j),mesh);bpy.context.collection.objects.link(o);assign(o,leafMats[j%3]);addon.append(o)
  for f in mesh.polygons:f.use_smooth=True
# Share this same joinery and vegetation with the exterior tab.
bpy.ops.object.select_all(action='DESELECT')
for o in addon:o.select_set(True)
bpy.context.view_layer.objects.active=addon[0]
bpy.ops.export_scene.gltf(filepath=str(ROOT/'public/bell/bell-utah-details-v5.glb'),export_format='GLB',use_selection=True,export_extras=True,export_draco_mesh_compression_enable=True)
# Contemporary electric GT; copy instanced mesh data before moving each part.
before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(ROOT/'public/assets/models/electric-gt-compatible.glb'));car=[o for o in bpy.data.objects if o not in before];meshes=[o for o in car if o.type=='MESH'];mats={o:o.matrix_world.copy() for o in meshes};pts=[mats[o]@v.co for o in meshes for v in o.data.vertices];lo=Vector([min(p[i] for p in pts) for i in range(3)]);hi=Vector([max(p[i] for p in pts) for i in range(3)]);center=(lo+hi)/2;s=.90
for o in meshes:
 M=mats[o];o.data=o.data.copy();o.parent=None;o.matrix_world=Matrix.Identity(4)
 for v in o.data.vertices:
  p=M@v.co;v.co=((p.x-center.x)*s+5.6,(p.y-center.y)*s-.65,(p.z-lo.z)*s+.04)
 o.name='Bell CC0 electric GT '+o.name
 for slot in o.material_slots:
  if slot.material:slot.material.name='Library modern car '+slot.material.name
for o in car:
 if o.type!='MESH':bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'bell-utah-matched-source.blend'))
tail='# Prepare one lighting atlas'+src.split('# Prepare one lighting atlas',1)[1]
tail=tail.replace('scene.cycles.samples=32','scene.cycles.samples=16').replace('island_margin=.0015','island_margin=.004')
tail=tail.replace("'bell white satin doors']","'bell white satin doors','bell matched utah plaster','brushed aluminum','library modern car','bell utah window','bell utah detailed interior door']")
exec(compile(tail,__file__,'exec'))
