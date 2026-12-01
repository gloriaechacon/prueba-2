from pathlib import Path
import bpy,math,random,bmesh
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT.parent/'outputs/bell-decor';OUT.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ROOT.parent/'outputs/bell-bedroom-layout/bell-layout-source.blend'))
src=(ROOT/'tools/build-bell-reference.py').read_text(encoding='utf8')
exec(src[src.index('def rgb('):src.index('cream=mat(')])
exec(src[src.index('def assign('):src.index('# Existing materials')])
exec(src[src.index('def box('):src.index('def plant(')])
exec(src[src.index('def fix_garage_normal('):src.index('# Prepare one lighting atlas')])
for o in list(bpy.data.objects):
 if o.name.startswith(('Dining centerpiece','Kitchen herb','Living fern')) or o.name=='Bell living rug' or o.name.startswith('Bell original Utah sofa'):bpy.data.objects.remove(o,do_unlink=True)
before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(ROOT/'public/utah/utah-plan-v4.glb'));sources=[o for o in bpy.data.objects if o not in before];byname={o.name:o for o in sources}
matcache={}
def copy_piece(source,name,fn):
 o=source.copy();o.data=source.data.copy();bpy.context.collection.objects.link(o);o.parent=None;o.matrix_world=Matrix.Identity(4);o.name=name
 for v in o.data.vertices:v.co=fn(source.matrix_world@v.co)
 for slot in o.material_slots:
  old=slot.material
  if old not in matcache:
   m=old.copy();m.name='Bell preserved Utah decor '+old.name;matcache[old]=m
   coord=m.node_tree.nodes.new('ShaderNodeUVMap');coord.uv_map='UVMap'
   for tex in list(m.node_tree.nodes):
    if tex.type=='TEX_IMAGE' and tex.image and 'ao' not in tex.image.name.lower():
     m.node_tree.links.new(coord.outputs['UV'],tex.inputs['Vector'])
   for n in list(m.node_tree.nodes):
    if n.type=='GROUP' and n.node_tree and 'glTF Material Output' in n.node_tree.name:m.node_tree.nodes.remove(n)
  slot.material=matcache[old]
 return o
sofas=['grp · Sala 06','grp · Sala 07','1#2 · Sala','Monaco - Braço · Sala 01','Monaco - Braço · Sala 02','Monaco - Braço · Sala 03','1 · Sala 01','1#1 · Sala 01','1#1 · Sala 02','1 · Sala 02','1 · Sala 03']
for name in sofas:copy_piece(byname[name],'Bell exact Utah sofa '+name,lambda p:Vector((p.x-.07,p.y+2.05,p.z)))
copy_piece(byname['grp · Sala 05'],'Bell woven Utah rug',lambda p:Vector((p.x-.07,p.y+2.05,.028)))
copy_piece(byname['grp · Sala 01'],'Bell Utah magazines',lambda p:Vector((p.x+2.54-2.74,p.y+3.94-1.08,p.z-.41+.47)))
copy_piece(byname['grp · Sala 04'],'Bell Utah books',lambda p:Vector((p.x+2.745-2.74,p.y+3.265-1.65,p.z-.5+.47)))
for o in sources:bpy.data.objects.remove(o,do_unlink=True)
# Short, shallow floating cabinets beneath existing screens leave bedroom circulation clear.
wood=next(o for o in bpy.data.objects if o.name.startswith('Bell original Utah bed 2 ') and o.name.endswith('01')).data.materials[0]
for label,loc,dims in [('rear',(-5.78,2.18,.66),(1.05,.25,.20)),('front',(-4.08,-1.97,.66),(.25,1.05,.20)),('suite',(.43,-1.73,.66),(.25,1.05,.20))]:
 box('Bell compact TV cabinet '+label,loc,dims,wood,.018)
# A hollow, rounded ceramic vase replaces the dining plant.
ceramic=mat('Bell decor ivory ceramic','e8dfcf',.3)
profile=[(.07,0),(.105,.035),(.115,.12),(.09,.23),(.052,.29),(.05,.32),(.04,.32),(.042,.29),(.08,.23),(.102,.12),(.093,.04),(.065,.018)]
verts=[];faces=[];N=48
for r,z in profile:
 for j in range(N):a=2*math.pi*j/N;verts.append((-1.53+r*math.cos(a),3.72+r*math.sin(a),.81+z))
for k in range(len(profile)-1):
 for j in range(N):a=k*N+j;b=k*N+(j+1)%N;faces.append((a,b,b+N,a+N))
mesh=bpy.data.meshes.new('Hollow vase');mesh.from_pydata(verts,[],faces);o=bpy.data.objects.new('Bell dining ceramic vase',mesh);bpy.context.collection.objects.link(o);assign(o,ceramic)
for f in mesh.polygons:f.use_smooth=True
# Visible yarn fringe and narrow stitched edges give the rug an actual textile silhouette.
yarn=mat('Bell rug cotton yarn','c6b9a0',.95)
random.seed(8)
for end in [-2.95,.15]:
 for j in range(90):
  x=-4.02+j*2.12/89;length=.045+random.random()*.025
  o=cyl('Bell rug fringe',(x,end+(-1 if end<0 else 1)*length/2,.029),.0025,length,yarn);o.rotation_euler.x=math.pi/2
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'bell-decor-source.blend'))
tail='# Prepare one lighting atlas'+src.split('# Prepare one lighting atlas',1)[1]
tail=tail.replace('scene.cycles.samples=32','scene.cycles.samples=16').replace('island_margin=.0015','island_margin=.004')
tail=tail.replace("'bell white satin doors']","'bell white satin doors','bell matched utah plaster','brushed aluminum','restored white gla','bell utah window','bell utah detailed interior door','bell soft cream','bell light cream','bell soft ivory','bell soft shelf','bell preserved utah decor']")
exec(compile(tail,__file__,'exec'))
