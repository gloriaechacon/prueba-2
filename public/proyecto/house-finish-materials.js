import * as THREE from '/vendor/three.module.js';

export function refineHouseMaterials(model, url) {
  const exterior = /exterior-v3/.test(url);
  model.traverse(node => {
    if (!node.isMesh) return;
    const materials = [].concat(node.material).map(original => {
      const wall = /estuco|muro.*blanco|paredes interiores|Bell.*clean plaster|Bell matched Utah plaster/i.test(original.name);
      if (wall) {
        const m = new THREE.MeshStandardMaterial({name: original.name, color: '#ffffff', roughness: .85, side: THREE.DoubleSide,
          normalMap: original.normalMap, normalScale: original.normalScale?.clone() || new THREE.Vector2(1, 1), emissive: '#ffffff', emissiveIntensity: .13});
        return m;
      }
      if (/^Bell Utah detailed interior door/.test(original.name)) {
        return new THREE.MeshStandardMaterial({name:original.name,color:'#ffffff',roughness:.48,metalness:0,envMapIntensity:1.5,side:THREE.DoubleSide});
      }
      if (/^Bell soft cream|^Bell light cream|^Bell soft ivory/.test(original.name)) {
        const color=/ivory/.test(original.name)?'#f5f0e6':/light cream/.test(original.name)?'#f3ecdf':'#e6ddcd';
        return new THREE.MeshStandardMaterial({name:original.name,color,roughness:.5,metalness:0,emissive:color,emissiveIntensity:.22,side:THREE.DoubleSide});
      }
      if (/^Bell soft shelf/.test(original.name)) {
        return new THREE.MeshStandardMaterial({name:original.name,map:original.map,color:new THREE.Color(1.45,1.3,1.15),roughness:.62,emissiveMap:original.map,emissive:'#ffffff',emissiveIntensity:.24,side:THREE.DoubleSide});
      }
      const window = exterior && /vidrio|vidro/i.test(original.name) && !/luminaria/i.test(original.name);
      if (window) {
        // Door glass is intentionally left unchanged; the Utah window meshes are separate.
        const m = original.clone();
        node.geometry.computeBoundingBox();
        if (/utah/.test(url) && node.geometry.boundingBox.min.y < .3) return original;
        m.transparent = true; m.opacity = .62; m.depthWrite = false;
        if ('roughness' in m) { m.roughness = .16; m.metalness = .12; }
        m.color.set('#b9ced2');m.needsUpdate = true;return m;
      }
      if (/brushed.*refrigerator|brushed aluminum/i.test(original.name)) {
        return new THREE.MeshStandardMaterial({name:original.name,color:'#bfc5ca',metalness:.85,roughness:.28,envMapIntensity:1.8,side:THREE.DoubleSide});
      }
      return original;
    });
    node.material = Array.isArray(node.material) ? materials : materials[0];
  });
}

export async function replaceUtahCar(model, loader) {
  const old=[];model.traverse(n=>{if(n.userData.category==='auto'||/Auto.*Mercedes/i.test(n.name))old.push(n);});
  if (!old.length) return;
  model.updateMatrixWorld(true);
  const bounds=new THREE.Box3();for(const n of old)bounds.union(new THREE.Box3().setFromObject(n));
  const {scene:car}=await loader.loadAsync('/assets/models/original-white-suv-v5.glb');
  const source=new THREE.Box3().setFromObject(car), center=source.getCenter(new THREE.Vector3());
  const target=bounds.getCenter(new THREE.Vector3());const s=1;
  car.scale.setScalar(s);car.position.set(target.x-center.x*s,bounds.min.y-source.min.y*s,target.z-center.z*s);
  car.name='Utah original white compact SUV';car.traverse(n=>{if(n.isMesh){n.castShadow=false;n.receiveShadow=false;}});
  for(const n of old)n.visible=false;
  model.add(car);
}

// The same Utah window geometry and pointed entry planting appear in both Bell tabs.
export async function replaceBellExteriorDetails(model, loader, url) {
  model.updateMatrixWorld(true);
  const p = new THREE.Vector3();
  model.traverse(node => {
    if (!node.isMesh) return;
    const materials = [].concat(node.material);
    if (materials.some(m => /^Bell \/ (Aluminio bronce oscuro|Vidrio)$/.test(m.name))) {
      node.visible = false;
      return;
    }
    // Remove just the two old entry plants from the material-grouped exterior mesh.
    const g = node.geometry, pos = g.attributes.position, indices = g.index;
    const keep = []; let removed = 0;
    for (let i = 0, count = indices ? indices.count : pos.count; i < count; i += 3) {
      const a = indices ? indices.getX(i) : i, b = indices ? indices.getX(i + 1) : i + 1, c = indices ? indices.getX(i + 2) : i + 2;
      p.set((pos.getX(a)+pos.getX(b)+pos.getX(c))/3,(pos.getY(a)+pos.getY(b)+pos.getY(c))/3,(pos.getZ(a)+pos.getZ(b)+pos.getZ(c))/3).applyMatrix4(node.matrixWorld);
      const entryPlant = [-3.13,.072].some(x => Math.abs(p.x-x)<.23) && p.z>4.40 && p.z<4.91 && p.y>.015 && p.y<1.15;
      if (entryPlant) removed++; else keep.push(a,b,c);
    }
    if (removed) {
      node.geometry = g.clone();node.geometry.setIndex(keep);
      if (!Array.isArray(node.material)) node.geometry.clearGroups();
    }
  });
  const {scene:details}=await loader.loadAsync('/bell/bell-utah-details-v5.glb?v=utahmatch20261201');
  refineHouseMaterials(details,url);
  details.traverse(n=>{if(n.isMesh){n.castShadow=true;n.receiveShadow=true;}});
  model.add(details);
}


export async function repairUtahExterior(model, loader) {
  model.updateMatrixWorld(true);
  model.traverse(node => {
    if (!node.isMesh) return;
    if (node.name === 'Utah annex door') node.visible = false;
    if (node.name === 'Concrete_02_1K') {
      node.material = new THREE.MeshStandardMaterial({name:'Utah white foundation plinth',color:'#f7f7f3',roughness:.8,emissive:'#ffffff',emissiveIntensity:.12,side:THREE.DoubleSide});
    }
    const foliage = /Exterior.*foliage/.test(node.name);
    if (foliage || node.name === 'Baked interior') {
      const geometry=node.geometry.clone(), pos=geometry.attributes.position;
      const inv=node.matrixWorld.clone().invert(), p=new THREE.Vector3();
      for(let i=0;i<pos.count;i++) {
        p.fromBufferAttribute(pos,i).applyMatrix4(node.matrixWorld);
        const planter=p.y<.095 && p.y>-.19 && ((p.x>=-3.31&&p.x<=-1.49&&p.z>=6.35&&p.z<=6.85)||(p.x>=2.09&&p.x<=3.91&&p.z>=7.65&&p.z<=8.15)||(p.x>=5.69&&p.x<=7.51&&p.z>=6.9&&p.z<=7.4));
        if(foliage||planter){p.z-=.25;p.applyMatrix4(inv);pos.setXYZ(i,p.x,p.y,p.z);}
      }
      pos.needsUpdate=true;geometry.computeBoundingBox();geometry.computeBoundingSphere();node.geometry=geometry;
    }
  });
  const {scene:door}=await loader.loadAsync('/utah/utah-annex-door-v5.glb');
  door.traverse(n=>{if(n.isMesh){n.castShadow=true;n.receiveShadow=true;n.material=new THREE.MeshStandardMaterial({color:'#ffffff',roughness:.48,envMapIntensity:1.5,side:THREE.DoubleSide});}});
  model.add(door);
}
