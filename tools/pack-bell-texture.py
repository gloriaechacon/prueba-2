from pathlib import Path
import struct,json,io
from PIL import Image
p=Path('public/bell/bell-plan-v5.glb');data=p.read_bytes();n=struct.unpack_from('<I',data,12)[0];j=json.loads(data[20:20+n]);raw=data[28+n:];replace={}
for i,img in enumerate(j.get('images',[])):
 if img.get('mimeType')!='image/png':continue
 v=j['bufferViews'][img['bufferView']];im=Image.open(io.BytesIO(raw[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])).convert('RGB');buf=io.BytesIO();im.save(buf,'WEBP',quality=94);replace[img['bufferView']]=buf.getvalue();img['mimeType']='image/webp'
 for t in j['textures']:
  if t.get('source')==i:t.pop('source');t.setdefault('extensions',{})['EXT_texture_webp']={'source':i}
for key in ['extensionsUsed','extensionsRequired']:
 if 'EXT_texture_webp' not in j.setdefault(key,[]):j[key].append('EXT_texture_webp')
parts=[];off=0
for i,v in enumerate(j['bufferViews']):
 x=replace.get(i,raw[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]);v['byteOffset']=off;v['byteLength']=len(x);x+=b'\0'*((-len(x))%4);off+=len(x);parts.append(x)
raw=b''.join(parts);j['buffers'][0]['byteLength']=len(raw);j['asset']['extras']={'rainbowPark':{'bakedColor':True,'referenceStyle':'Bell baked furnishings, Utah timber and concrete, mahogany entrance, CC0 sedan; 2026-12-01'}}
s=json.dumps(j,separators=(',',':')).encode();s+=b' '*((-len(s))%4);p.write_bytes(struct.pack('<III',0x46546c67,2,28+len(s)+len(raw))+struct.pack('<II',len(s),0x4e4f534a)+s+struct.pack('<II',len(raw),0x004e4942)+raw);print(p.stat().st_size)
