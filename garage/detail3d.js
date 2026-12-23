/* The Garage: detailed 3D models. A few cars have a hand-built model in models/. It loads only when that car's own page shows 3D;
   everywhere else, and if it can't load, the light model from car3d.js is used. */
(function(){
"use strict";
/* car id -> model file. A model file calls Detail3D.add(name, header, base64 of gzipped arrays) */
const MAP={"german-porsche-911-gt3-rs-white-black-accents-2022-1":"porsche-911-gt3-rs-2022"};
const raw={}, ready={};
const BASE=(document.currentScript&&document.currentScript.src)||location.href;   // game copy: the model file sits beside this script
const bytes=b64=>{ const s=atob(b64), u=new Uint8Array(s.length); for(let i=0;i<s.length;i++) u[i]=s.charCodeAt(i); return u; };
async function unpack(name){
  const [head,b64]=raw[name]; delete raw[name];
  const buf=await new Response(new Blob([bytes(b64)]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
  const slots={};
  for(const s of head.slots){ let o=s.o; const g=new THREE.BufferGeometry(), pad=n=>n+(-n&3);
    const p=new Int16Array(buf,o,s.v*3), P=new Float32Array(s.v*3); for(let i=0;i<P.length;i++) P[i]=p[i]/10000; o+=pad(s.v*6);
    g.setAttribute("position",new THREE.BufferAttribute(P,3)); g.setAttribute("normal",new THREE.BufferAttribute(new Int8Array(buf,o,s.v*4),4,true)); o+=s.v*4;
    g.setIndex(new THREE.BufferAttribute(s.w===2?new Uint16Array(buf,o,s.i):new Uint32Array(buf,o,s.i),1)); g.computeBoundingSphere(); slots[s.n]=g; }
  return {L:head.L,W:head.W,slots};
}
function load(id){
  const name=MAP[id]; if(!name||typeof DecompressionStream!=="function") return Promise.resolve(null);
  return ready[name]||(ready[name]=new Promise((ok,no)=>{ const s=document.createElement("script"); s.src=new URL(`${name}.js`,BASE).href; s.onload=()=>raw[name]?ok():no(new Error("empty")); s.onerror=()=>no(new Error("load")); document.head.appendChild(s); })
    .then(()=>unpack(name)).catch(e=>{ console.warn("detail3d",e); delete ready[name]; return null; }));
}
window.Detail3D={has:id=>!!MAP[id], load, add:(n,h,b)=>{ raw[n]=[h,b]; }};
})();
