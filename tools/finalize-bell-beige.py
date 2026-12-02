import bpy,bmesh,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT.parent/'outputs/bell-final-beige';OUT.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ROOT.parent/'outputs/bell-decor/bell-decor-source.blend'))
src=(ROOT/'tools/build-bell-reference.py').read_text(encoding='utf8');exec(src[src.index('def fix_garage_normal('):src.index('# Prepare one lighting atlas')])
bpy.data.objects['Bell compact TV cabinet suite'].location.y-=.52
for name in ['Bedside ceramic lamp.004','Bedside ceramic lamp.005','Bedside linen shade.004','Bedside linen shade.005']:bpy.data.objects[name].location.y-=.25
# Preserve textile maps at full resolution; baking their tiny weave into the shared atlas loses detail.
m=bpy.data.materials.new('Bell beige woven sofa');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF');b.inputs['Roughness'].default_value=.88
uv=n.new('ShaderNodeUVMap');uv.uv_map='UVMap'
for name,normal in [('linen-beige.png',False),('linen-normal.png',True)]:
 t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(ROOT/'tools/materials'/name));l.new(uv.outputs['UV'],t.inputs['Vector'])
 if normal:
  t.image.colorspace_settings.name='Non-Color';normalnode=n.new('ShaderNodeNormalMap');normalnode.inputs['Strength'].default_value=.65;l.new(t.outputs['Color'],normalnode.inputs['Color']);l.new(normalnode.outputs['Normal'],b.inputs['Normal'])
 else:l.new(t.outputs['Color'],b.inputs['Base Color'])
for o in bpy.data.objects:
 if o.type=='MESH' and o.name.startswith('Bell exact Utah sofa'):
  for slot in o.material_slots:
   if '70006203' in slot.material.name:slot.material=m
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'bell-final-source.blend'))
tail='# Prepare one lighting atlas'+src.split('# Prepare one lighting atlas',1)[1]
tail=tail.replace('scene.cycles.samples=32','scene.cycles.samples=16').replace('island_margin=.0015','island_margin=.004')
tail=tail.replace("'bell white satin doors']","'bell white satin doors','bell matched utah plaster','brushed aluminum','restored white gla','bell utah window','bell utah detailed interior door','bell soft cream','bell light cream','bell soft ivory','bell soft shelf','bell preserved utah decor','bell beige woven sofa']")
exec(compile(tail,__file__,'exec'))
