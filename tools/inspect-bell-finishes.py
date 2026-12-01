from pathlib import Path
import bpy,json
ROOT=Path(__file__).resolve().parents[1]
s=(ROOT/'tools/update-bell-utah-furniture.py').read_text(encoding='utf8').split("tail=tail.replace")[0]
exec(compile(s,__file__,'exec'))
rows=[]
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 pts=[o.matrix_world@v.co for v in o.data.vertices]
 rows.append({'name':o.name,'min':[round(min(p[i] for p in pts),3) for i in range(3)],'max':[round(max(p[i] for p in pts),3) for i in range(3)],'materials':[m.name for m in o.data.materials if m]})
(ROOT.parent/'outputs/bell-edit-inventory.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT.parent/'outputs/bell-edit-source.blend'))
