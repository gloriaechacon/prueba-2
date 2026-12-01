from pathlib import Path
import bpy
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT.parent/'outputs/bell-utah-match'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'bell-reference-editable.blend'))
o=next(o for o in bpy.context.scene.objects if o.type=='MESH');im=bpy.data.images.load(str(OUT/'bell-reference-bake.png'),check_existing=False)
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
src=(ROOT/'tools/build-bell-reference.py').read_text(encoding='utf8');tail=src[src.index("baked=bpy.data.materials.new"):]
tail=tail.replace("'bell white satin doors']","'bell white satin doors','bell matched utah plaster','brushed aluminum','library modern car','bell utah window','bell utah detailed interior door']")
exec(compile(tail,__file__,'exec'))
