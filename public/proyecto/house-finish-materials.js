import * as THREE from '/vendor/three.module.js';

export function refineHouseMaterials(model, url) {
  const exterior = /exterior-v3/.test(url);
  model.traverse(node => {
    if (!node.isMesh) return;
    const materials = [].concat(node.material).map(original => {
      const wall = /estuco|muro.*blanco|paredes interiores/i.test(original.name);
      if (wall) {
        const m = new THREE.MeshStandardMaterial({name: original.name, color: '#ffffff', roughness: .85, side: THREE.DoubleSide,
          normalMap: original.normalMap, normalScale: original.normalScale?.clone() || new THREE.Vector2(1, 1), emissive: '#ffffff', emissiveIntensity: .13});
        return m;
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
  const {scene:car}=await loader.loadAsync('/assets/models/family-sedan-compatible.glb');
  const source=new THREE.Box3().setFromObject(car), center=source.getCenter(new THREE.Vector3());
  const target=bounds.getCenter(new THREE.Vector3());const s=.90;
  car.scale.setScalar(s);car.position.set(target.x-center.x*s,bounds.min.y-source.min.y*s,target.z-center.z*s);
  car.name='Utah CC0 family sedan';car.traverse(n=>{if(n.isMesh){n.castShadow=false;n.receiveShadow=false;}});
  for(const n of old)n.visible=false;
  model.add(car);
}
