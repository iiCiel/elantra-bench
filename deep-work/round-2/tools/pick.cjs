// usage: node pick.cjs "x,y x,y ..."  -> mesh names under each page pixel (desktop 1400x860, default car view)
const http=require('http'),fs=require('fs'),path=require('path');const root='D:/Projects/elantra-bench';
const {chromium}=require(path.join(root,'node_modules','playwright'));
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]).replace(/^\/+/,'')||'index.html');fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end();}r.writeHead(200,{'Content-Type':f.endsWith('.html')?'text/html':'application/octet-stream'});r.end(d);});});
(async()=>{await new Promise(r=>srv.listen(0,r));const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
const p=await (await b.newContext({viewport:{width:1400,height:860}})).newPage();
await p.goto(`http://127.0.0.1:${srv.address().port}/index.html`,{timeout:120000});await p.waitForFunction(()=>window.__bench&&window.__bench.bodyGLB(),null,{timeout:180000,polling:500});
await p.waitForTimeout(1500);
const pts=process.argv[2].split(' ').map(s=>s.split(',').map(Number));
const out=await p.evaluate((pts)=>{const B=window.__bench,T=B.THREE;const c=document.getElementById('c')||B.renderer.domElement;const r=c.getBoundingClientRect();
 const rc=new T.Raycaster();return pts.map(([x,y])=>{rc.setFromCamera(new T.Vector2((x-r.left)/r.width*2-1,-(y-r.top)/r.height*2+1),B.camera);
 const h=rc.intersectObjects(B.scene.children,true).filter(i=>i.object.visible&&i.object.isMesh).slice(0,4);
 return x+','+y+' -> '+h.map(i=>{let o=i.object,n=[];while(o&&n.length<3){n.push(o.name||'?');o=o.parent;}const m=i.object.material;return n.join('<')+' ['+(m&&(m.name||m.type))+' '+(m&&m.color?m.color.getHexString():'')+'] d='+i.distance.toFixed(2);}).join(' | ');});},pts);
console.log(out.join('\n'));await b.close();srv.close();})();
