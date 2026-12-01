/* Hero "La llegada" — Blender image sequence on a canvas, driven by the scroll progress.
   /assets/hero-sequence/manifest.json + desktop|mobile/frame_NNNN.webp (frame i = progress (i-1)/(n-1)).
   Loading: prioritize the current frame and its neighbors with bounded decoded memory; while a frame
   is missing the nearest loaded one is drawn, so fast scrolling never flashes empty.
   The three.js hero (arrival-3d.js, hero-path.js) stays in the repo as a fallback and is not loaded.
   SEQUENCE_VERSION busts the cache of the manifest and frames; keep it in sync with index.html. */
const SEQUENCE_VERSION = 'mobile20261130';
export async function mountSequence(host, { variant } = {}) {
  const manifest = await fetch('/assets/hero-sequence/manifest.json?v=' + SEQUENCE_VERSION).then(r => r.json());
  const v = manifest.variants[variant] || manifest.variants.desktop;
  const n = v.frames;
  const dir = '/assets/hero-sequence/' + (manifest.variants[variant] ? variant : 'desktop') + '/';
  const url = i => dir + 'frame_' + String(i + 1).padStart(4, '0') + '.webp?v=' + SEQUENCE_VERSION;
  const canvas = document.createElement('canvas');
  canvas.className = 'arrival-canvas';
  canvas.setAttribute('aria-hidden', 'true');
  host.append(canvas);
  const ctx = canvas.getContext('2d', { alpha: false });
  // Keep compressed files, but only a small moving window of decoded pictures.
  const frames = new Map(), blobs = new Map(), pending = new Map();
  const limit = variant === 'mobile' ? 9 : 15;
  let progress = 0, drawn = -1, raf = 0, visible = true, pumping = false;
  const target = () => Math.round(progress * (n - 1));
  function trim() {
    const sorted = [...frames.keys()].sort((a,b) => Math.abs(b-target())-Math.abs(a-target()));
    while(frames.size > limit){const k=sorted.shift();frames.get(k).close?.();frames.delete(k);}
  }
  function draw(){
    raf=0;if(!visible || !frames.size)return;
    const dpr=Math.min(devicePixelRatio||1,2);
    const cw=Math.round(host.clientWidth*dpr),ch=Math.round(host.clientHeight*dpr);
    if(!cw||!ch)return;
    if(canvas.width!==cw||canvas.height!==ch){canvas.width=cw;canvas.height=ch;drawn=-1;}
    const k=[...frames.keys()].sort((a,b)=>Math.abs(a-target())-Math.abs(b-target()))[0];
    if(k===drawn)return;
    const img=frames.get(k),scale=Math.max(cw/img.width,ch/img.height);
    ctx.drawImage(img,(cw-img.width*scale)/2,(ch-img.height*scale)/2,img.width*scale,img.height*scale);drawn=k;
  }
  const request=()=>{if(!raf)raf=requestAnimationFrame(draw);};
  function fetchFrame(i){
    if(!blobs.has(i))blobs.set(i,fetch(url(i)).then(r=>{if(!r.ok)throw Error(r.status);return r.blob();}).catch(e=>{blobs.delete(i);throw e;}));
    return blobs.get(i);
  }
  async function decode(blob){
    if(typeof createImageBitmap==='function'){
      try{return await createImageBitmap(blob);}catch{/* Safari may reject a supported image format here. */}
    }
    return new Promise((resolve,reject)=>{
      const im=new Image(),src=URL.createObjectURL(blob);
      im.onload=()=>{URL.revokeObjectURL(src);resolve(im);};
      im.onerror=()=>{URL.revokeObjectURL(src);reject(Error('Image decode failed'));};im.src=src;
    });
  }
  function load(i){
    if(frames.has(i))return Promise.resolve();
    if(pending.has(i))return pending.get(i);
    const task=fetchFrame(i).then(decode).then(img=>{frames.set(i,img);trim();request();}).finally(()=>pending.delete(i));
    pending.set(i,task);return task;
  }
  async function pump(){
    if(pumping||!visible)return;pumping=true;
    const failed=new Set();
    try{
      while(visible){
        const t=target(),order=[t];
        for(let d=1;d<=Math.floor(limit/2);d++)order.push(t+d,t-d);
        const i=order.find(k=>k>=0&&k<n&&!frames.has(k)&&!failed.has(k));
        if(i===undefined)break;
        try{await load(i);}catch{failed.add(i);}
      }
    }finally{pumping=false;}
  }
  const ready=load(0).then(()=>{draw();pump();});
  // Prefetch compressed WebP only, yielding between requests to leave navigation responsive.
  ready.then(async()=>{let next=1; await Promise.all(Array.from({length:3},async()=>{while(next<n){const i=next++;try{await fetchFrame(i);}catch{}await new Promise(r=>setTimeout(r,8));}}));}).catch(()=>{});
  new ResizeObserver(()=>{drawn=-1;request();}).observe(host);
  new IntersectionObserver(([e])=>{visible=e.isIntersecting;if(visible){drawn=-1;pump();request();}}).observe(host);
  return {manifest:v,door:manifest.door,ready,
    setProgress(p){progress=Math.min(1,Math.max(0,p));if(pending.size<3)load(target()).catch(()=>{});pump();request();},
    loaded:()=>frames.size
  };
}
