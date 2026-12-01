from pathlib import Path
import bpy,math,bmesh
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT.parent/'outputs/bell-finish-review';OUT.mkdir(exist_ok=True)
source_blend=ROOT.parent/'outputs/bell-edit-source.blend'
if not source_blend.exists():
 exec(compile((ROOT/'tools/inspect-bell-finishes.py').read_text(encoding='utf8'),str(ROOT/'tools/inspect-bell-finishes.py'),'exec'))
 OUT=ROOT.parent/'outputs/bell-finish-review';OUT.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(source_blend))
# Extract the existing Utah textures rather than relying on a machine-specific image path.
import struct,json
blob=(ROOT/'public/utah/utah-plan-v4.glb').read_bytes();chunk=struct.unpack_from('<I',blob,12)[0];gltf=json.loads(blob[20:20+chunk])
for mi,filename in [(63,'utah-floor-texture.png'),(64,'utah-garage-texture.webp')]:
 texture=gltf['textures'][gltf['materials'][mi]['pbrMetallicRoughness']['baseColorTexture']['index']]
 image=gltf['images'][texture.get('source',texture.get('extensions',{}).get('EXT_texture_webp',{}).get('source'))]
 view=gltf['bufferViews'][image['bufferView']];start=28+chunk+view.get('byteOffset',0)
 (ROOT.parent/'outputs'/filename).write_bytes(blob[start:start+view['byteLength']])
src=(ROOT/'tools/build-bell-reference.py').read_text(encoding='utf8')
exec(src[src.index('def rgb('):src.index('cream=mat(')])
exec(src[src.index('def assign('):src.index('# Existing materials')])
exec(src[src.index('def box('):src.index('def cushion(')])
exec(src[src.index('def fix_garage_normal('):src.index('# Prepare one lighting atlas')])
white=mat('Bell clean plaster','ffffff',.82)
linen=mat('Bell baked linen','d9c9ac',.86,True)
cream=mat('Bell baked cotton','eee4d1',.9,True)
chair=mat('Bell baked annex chair linen','acaa8b',.8,True)
leather=mat('Bell baked cognac leather','936143',.47,True)
ceramic=mat('Bell ceramic cabinetry','dfd7c8',.38,True)
steel=mat('Brushed aluminum refrigerator','b7bec3',.29)
steel.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.85
wood=mat('Bell readable warm timber','976644',.6)
n=wood.node_tree.nodes;l=wood.node_tree.links;b=n.get('Principled BSDF');coord=n.new('ShaderNodeTexCoord');scale=n.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(3,75,4);l.new(coord.outputs['Object'],scale.inputs[0]);noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=2;l.new(scale.outputs[0],noise.inputs['Vector']);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*rgb('75462e'),1);r.color_ramp.elements[1].color=(*rgb('bb9166'),1);l.new(noise.outputs['Fac'],r.inputs[0]);l.new(r.outputs['Color'],b.inputs['Base Color'])
# Brick rows create actual visible staggered plank joints at house scale.
br=n.new('ShaderNodeTexBrick');br.inputs['Scale'].default_value=1;br.inputs['Mortar Size'].default_value=.002;br.inputs['Brick Width'].default_value=1.2;br.inputs['Row Height'].default_value=.19;br.inputs['Color1'].default_value=(.75,.68,.56,1);br.inputs['Color2'].default_value=(1,1,1,1);br.inputs['Mortar'].default_value=(.15,.11,.08,1);l.new(coord.outputs['Object'],br.inputs['Vector']);mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.65;l.new(r.outputs[0],mix.inputs[1]);l.new(br.outputs['Color'],mix.inputs[2]);l.new(mix.outputs[0],b.inputs['Base Color'])
# Use Utah's actual plank photograph, with a slightly lighter finish.
tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(ROOT.parent/'outputs/utah-floor-texture.png'));tex.extension='REPEAT'
light=n.new('ShaderNodeMixRGB');light.blend_type='SCREEN';light.inputs[0].default_value=.10;light.inputs[2].default_value=(.42,.30,.19,1);l.new(tex.outputs['Color'],light.inputs[1]);l.new(light.outputs[0],b.inputs['Base Color'])
darkwood=wood.copy();darkwood.name='Bell dark walnut table';r=next(n for n in darkwood.node_tree.nodes if n.type=='VALTORGB');r.color_ramp.elements[0].color=(*rgb('392719'),1);r.color_ramp.elements[1].color=(*rgb('805738'),1)
dn=darkwood.node_tree.nodes;dl=darkwood.node_tree.links;db=dn.get('Principled BSDF');dt=next(n for n in dn if n.type=='TEX_IMAGE');dm=dn.new('ShaderNodeMixRGB');dm.blend_type='MULTIPLY';dm.inputs[0].default_value=1;dm.inputs[2].default_value=(.45,.40,.35,1);dl.new(dt.outputs['Color'],dm.inputs[1]);dl.new(dm.outputs[0],db.inputs['Base Color'])
tile=mat('Bell beige porcelain floor','cbb89a',.42,True)
tn=tile.node_tree.nodes;tl=tile.node_tree.links;tc=tn.new('ShaderNodeTexCoord');tb=tn.new('ShaderNodeTexBrick');tb.offset=0;tb.inputs['Scale'].default_value=1;tb.inputs['Brick Width'].default_value=.45;tb.inputs['Row Height'].default_value=.45;tb.inputs['Mortar Size'].default_value=.003;tb.inputs['Color1'].default_value=(*rgb('cbb89a'),1);tb.inputs['Color2'].default_value=(*rgb('d8c8af'),1);tb.inputs['Mortar'].default_value=(*rgb('a79882'),1);tl.new(tc.outputs['Object'],tb.inputs['Vector']);tl.new(tb.outputs['Color'],tn.get('Principled BSDF').inputs['Base Color'])
concrete=mat('Bell light garage concrete','b6b5ac',.8,True)
cn=concrete.node_tree.nodes;ct=cn.new('ShaderNodeTexImage');ct.image=bpy.data.images.load(str(ROOT.parent/'outputs/utah-garage-texture.webp'));ct.extension='REPEAT';concrete.node_tree.links.new(ct.outputs['Color'],cn.get('Principled BSDF').inputs['Base Color'])
for o in list(bpy.context.scene.objects):
 if o.type!='MESH':continue
 name=o.name
 if name.startswith('Console plant') or name=='Bell garage / Utah car':bpy.data.objects.remove(o,do_unlink=True);continue
 if name.startswith('Bell original Utah bed'):
  for slot in o.material_slots:
   old=slot.material.name.lower()
   slot.material=darkwood if 'texture 2.jpeg' in old or 'texture 3.jpeg' in old else cream if 'texture 31' in old or '70006203' in old else linen
  shift=(.014,0,0) if 'bed principal ' in name else (0,.17,0) if 'bed 2 ' in name else (0,-.44,0)
  o.location+=Vector(shift)
 if name.startswith('Bell original Utah sofa'):assign(o,linen)
 if name.startswith('Bell dining Utah'):assign(o,chair)
 if name=='Bell leather pouf':assign(o,leather)
 if 'piso ba' in name:assign(o,tile)
 if name=='Bell oval coffee table' or name.startswith('Coffee table support'):assign(o,darkwood)
 if 'refrigerator' in name and 'handle' not in name:assign(o,steel)
 if 'sink cabinet' in name or 'cabinet' in name.lower():assign(o,ceramic)
 if 'double sink' in name:assign(o,steel)
 if 'Piso interior' in name or 'piso roble' in name or 'piso vestidor' in name:
  assign(o,wood)
  uv=o.data.uv_layers.active or o.data.uv_layers.new(name='UVMap')
  for poly in o.data.polygons:
   for li in poly.loop_indices:
    v=o.matrix_world@o.data.vertices[o.data.loops[li].vertex_index].co;uv.data[li].uv=(v.x/2,v.y/1.5)
 if name.startswith('04 ') or name=='Bell garage concrete':
  assign(o,concrete)
  uv=o.data.uv_layers.active or o.data.uv_layers.new(name='UVMap')
  for poly in o.data.polygons:
   for li in poly.loop_indices:
    v=o.matrix_world@o.data.vertices[o.data.loops[li].vertex_index].co;uv.data[li].uv=(v.x/2,v.y/2)
 if name.startswith('66 '):
  for slot in o.material_slots:
   if slot.material and any(k in slot.material.name.lower() for k in ['porcel','blanco','cuarzo']):slot.material=ceramic
 for slot in o.material_slots:
  m=slot.material
  if m and ('clean plaster' in m.name or 'pintura blanca' in m.name.lower()):slot.material=white
  if m and ('ceram' in m.name.lower() or 'beige bathroom tile' in m.name.lower()) and (name.startswith(('67','68')) or 'piso ba' in name):slot.material=tile
# A thin, tiled floor inside each bathroom, preserving fixtures and clearances.


# TVs sit on free side walls, away from the door openings, without consoles.
tv=mat('TV charcoal frame','191c1e',.38);screen=mat('TV softly reflective screen','29353c',.22)
for label,x,y in [('suite',.292,-2.25),('bedroom2',-3.945,3.45),('bedroom3',-3.945,-2.0)]:
 box('Bedroom TV '+label,(x,y,1.54),(.045,.87,.50),tv,.018)
 box('Bedroom screen '+label,(x+(.025 if label=='suite' else -.025),y,1.54),(.008,.82,.45),screen,.003)
# Match the exterior front door using its actual mesh and materials.
before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(ROOT/'public/bell/bell-exterior-v3.glb'));imported=[o for o in bpy.data.objects if o not in before]
doors=[]
mahogany=next((m for o in imported if o.type=='MESH' for m in o.data.materials if m and 'Puerta' in m.name and 'caoba' in m.name),None)
if mahogany:
 for o in bpy.context.scene.objects:
  if o not in imported and o.name.startswith('45 '):
   for slot in o.material_slots:
    if slot.material and 'Roble' in slot.material.name:slot.material=mahogany
if doors:
 old=[o for o in bpy.context.scene.objects if o not in imported and o.name.startswith('45 ')];
 for o in old:bpy.data.objects.remove(o,do_unlink=True)
 for o in doors:o.name='Bell matching exterior entrance door';o.parent=None
for o in imported:
 if o not in doors:bpy.data.objects.remove(o,do_unlink=True)
# Licensed CC0 sedan, fitted with room for walking around it.
before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(ROOT/'public/assets/models/family-sedan-compatible.glb'));car=[o for o in bpy.data.objects if o not in before];meshes=[o for o in car if o.type=='MESH'];pts=[o.matrix_world@v.co for o in meshes for v in o.data.vertices];lo=Vector([min(p[i] for p in pts) for i in range(3)]);hi=Vector([max(p[i] for p in pts) for i in range(3)]);print('CAR_BOUNDS',list(lo),list(hi),flush=True)
s=.90;center=(lo+hi)/2
matrices={o:o.matrix_world.copy() for o in meshes}
for o in meshes:
 M=matrices[o];o.data=o.data.copy();o.parent=None;o.matrix_world=Matrix.Identity(4)
 for v in o.data.vertices:
  p=M@v.co;v.co=((p.x-center.x)*s+5.6,(p.y-center.y)*s-.65,(p.z-lo.z)*s+.04)
 o.name='Bell CC0 sedan '+o.name
 for slot in o.material_slots:
  if slot.material:slot.material.name='Library sedan '+slot.material.name
for o in car:
 if o.type!='MESH':bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'bell-finish-source.blend'))
tail='# Prepare one lighting atlas'+src.split('# Prepare one lighting atlas',1)[1]
tail=tail.replace('scene.cycles.samples=32','scene.cycles.samples=16').replace('island_margin=.0015','island_margin=.004')
tail=tail.replace("'bell white satin doors']","'bell white satin doors','bell clean plaster','brushed aluminum','library sedan']")
exec(compile(tail,__file__,'exec'))
