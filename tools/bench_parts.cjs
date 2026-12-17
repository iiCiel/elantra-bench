// Export the running bench's non-GLB parts at rest for the Blender still scene.
// Run after npm run build. Pass the destination directory as the first argument.
const {chromium}=require('playwright');
const fs=require('node:fs'), path=require('node:path');
const {pathToFileURL}=require('node:url');
const output=path.resolve(process.argv[2] || '.shots/still');
fs.mkdirSync(output,{recursive:true});
(async()=>{
  const browser=await chromium.launch({args:process.platform==='win32'?['--use-angle=d3d11','--enable-gpu']:['--enable-unsafe-swiftshader']});
  try {
    const page=await browser.newPage({viewport:{width:800,height:610},offline:true,reducedMotion:'reduce'});
    page.on('pageerror',console.error);
    await page.goto(pathToFileURL(path.resolve('index.html')).href);
    await page.waitForFunction(()=>window.__bench?.bodyGLB()?.status==='ok',null,{timeout:90000});
    await page.waitForTimeout(1200);
    const files=[];
    await page.exposeFunction('writePart', (id,name,chunks)=>{
      const file=files.length+'.bin';
      fs.writeFileSync(path.join(output,file),Buffer.concat(chunks.map(s=>Buffer.from(s,'base64'))));
      files.push({id,name,file});
    });
    await page.evaluate(async()=>{
      const {scene,parts,THREE:T}=window.__bench;
      scene.updateMatrixWorld(true);
      const basis=new T.Matrix4().set(.1,0,0,0, 0,0,-.1,-.105, 0,.1,0,.34, 0,0,0,1);
      const encode=data=>{
        const x=new Uint8Array(data.buffer,data.byteOffset,data.byteLength);let s='';
        for(let i=0;i<x.length;i+=16384)s+=String.fromCharCode(...x.subarray(i,i+16384));
        return btoa(s);
      };
      for(const [id,p] of Object.entries(parts)){
        const chunks=[];
        p.group.traverseVisible(o=>{
          if(!o.isMesh || o.userData.glb || o.userData.fx || !o.material.color || o.material.opacity<.35)return;
          const m=o.material,geo=o.geometry, pos=geo.attributes.position;
          const index=geo.index?.array??Uint32Array.from({length:pos.count},(_,i)=>i);
          const head=new Float32Array([pos.count,index.length,...m.color.toArray(),m.metalness||0,m.roughness??.6,m.opacity]);
          const instance=new T.Matrix4();
          for(let i=0;i<(o.isInstancedMesh?o.count:1);i++){
            if(o.isInstancedMesh)o.getMatrixAt(i,instance);
            const matrix=basis.clone().multiply(o.matrixWorld).multiply(instance);
            const xyz=new T.BufferAttribute(new Float32Array(pos.count*3),3).copyArray(pos.array).applyMatrix4(matrix);
            const tri=new Uint32Array(index);
            if((matrix.determinant()<0)!==(m.side===T.BackSide))for(let j=0;j<tri.length;j+=3)[tri[j],tri[j+1]]=[tri[j+1],tri[j]];
            chunks.push(encode(head),encode(xyz.array),encode(tri));
          }
        });
        if(chunks.length)await window.writePart(id,p.name,chunks);
      }
    });
    fs.writeFileSync(path.join(output,'index.json'),JSON.stringify(files));
    console.log('Exported',files.length,'groups');
  } finally {await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
