"""Rebuild Bell with closed doors and clean plaster surfaces."""
from pathlib import Path
import numpy as np
src=Path(__file__).with_name('build-bell-reference.py').read_text(encoding='utf8')
exec(compile(src.split('# Prepare one lighting atlas')[0],__file__,'exec'))
# Door opening centers, axis and clear width from the architectural wall mesh.
openings=[(-4.394,1.9305,0,.864),(-3.861,1.8795,1,.915),(-4.394,-.3555,0,.864),(-5.029,.737,1,.762),(.2035,-.508,1,.914),(.7365,.1525,0,.813),(3.3525,.1525,0,.813),(3.861,3.810,1,.914),(5.385,2.845,0,.914)]
for o in bpy.context.scene.objects:
 if o.type!='MESH' or not o.name.startswith('Bell Utah style'):continue
 idx=int(o.name.rsplit(' ',1)[1]);cx,cy,direction,width=openings[idx]
 pts=np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]);xy=pts[:,:2]
 _,axes=np.linalg.eigh(np.cov(xy.T));axis=axes[:,-1];normal=np.array([-axis[1],axis[0]])
 u=xy@axis;d=xy@normal;u=(u-(u.min()+u.max())/2)*(width-.012)/(u.max()-u.min());d-= (d.min()+d.max())/2
 for i,v in enumerate(o.data.vertices):v.co=(cx+(d[i] if direction else u[i]),cy+(u[i] if direction else d[i]),pts[i,2])
 o.matrix_world.identity();o['doorState']='closed'
# Clean plaster is lit in the viewer, avoiding black atlas seams on thin walls.
plaster=mat('Bell clean plaster','f4f1eb',.82)
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 for slot in o.material_slots:
  if slot.material and any(t in slot.material.name.lower() for t in ['paredes','estuco','pintura blanca','molduras']):slot.material=plaster
# Keep source furniture textures and rebake contact lighting after moving the doors.
tail='# Prepare one lighting atlas'+src.split('# Prepare one lighting atlas',1)[1]
tail=tail.replace("island_margin=.0015","island_margin=.004")
tail=tail.replace("'bell white satin doors']","'bell white satin doors','bell clean plaster']")
exec(compile(tail,__file__,'exec'))
