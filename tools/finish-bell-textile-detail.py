import numpy as np,struct,json
from PIL import Image
from pathlib import Path
p=Path('tools/materials/linen-beige.png');y,x=np.mgrid[:512,:512];rng=np.random.default_rng(31)
h=.5+.18*np.cos(2*np.pi*x/8)+.18*np.cos(2*np.pi*y/8)+.035*rng.standard_normal((512,512))
shade=.80+.40*np.clip(h,0,1)+.01*np.sin(x/33)*np.cos(y/29);rgb=np.clip(shade[:,:,None]*np.array([207,184,150]),0,255).astype('uint8');Image.fromarray(rgb).save(p)
f=Path('public/bell/bell-plan-v5.glb');b=f.read_bytes();jl=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+jl]);start=20+jl;bl=struct.unpack_from('<I',b,start)[0];data=bytearray(b[start+8:start+8+bl])
m=next(m for m in j['materials'] if m.get('name')=='Bell beige woven sofa');m['normalTexture']['scale']=.9;t=j['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']];ix=t.get('source',t.get('extensions',{}).get('EXT_texture_webp',{}).get('source'));t['source']=ix;t.pop('extensions',None)
while len(data)%4:data.append(0)
new=p.read_bytes();j['bufferViews'].append({'buffer':0,'byteOffset':len(data),'byteLength':len(new)});j['images'][ix]={'bufferView':len(j['bufferViews'])-1,'mimeType':'image/png','name':'Beige woven linen'};data.extend(new)
while len(data)%4:data.append(0)
j['buffers'][0]['byteLength']=len(data);js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);f.write_bytes(struct.pack('<III',0x46546c67,2,28+len(js)+len(data))+struct.pack('<II',len(js),0x4e4f534a)+js+struct.pack('<II',len(data),0x004e4942)+data)
