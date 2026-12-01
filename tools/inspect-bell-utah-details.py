import bpy,json,bmesh
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(ROOT.parent/'outputs/bell-finish-review/bell-finish-source.blend'))
def bounds(o,vs=None):
 p=[o.matrix_world@v.co for v in (vs or o.data.vertices)];return [[round(min(v[i] for v in p),3),round(max(v[i] for v in p),3)] for i in range(3)]
rows=[]
for o in bpy.context.scene.objects:
 if o.type=='MESH' and (o.name.startswith(('40','41','67','71','69')) or 'piso ba' in o.name):rows.append([o.name,bounds(o),[m.name for m in o.data.materials]])
for o in bpy.context.scene.objects:
 if o.type=='MESH' and o.name.startswith('67 '):
  bm=bmesh.new();bm.from_mesh(o.data);remaining=set(bm.verts)
  while remaining:
   seed=remaining.pop();island={seed};stack=[seed]
   while stack:
    for e in stack.pop().link_edges:
     for v in e.verts:
      if v in remaining:remaining.remove(v);island.add(v);stack.append(v)
   if len(island)>15:rows.append(['bath island',len(island),bounds(o,list(island)),list(set(o.data.materials[f.material_index].name for v in island for f in v.link_faces))])
  bm.free()
before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(ROOT/'public/utah/utah-plan-v4.glb'))
for o in bpy.data.objects:
 if o not in before and o.type=='MESH' and (o.name.startswith('Ventana') or o.name.startswith('Puerta interior')):rows.append([o.name,bounds(o),[m.name for m in o.data.materials]])
(ROOT.parent/'outputs/bell-utah-details.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8')
