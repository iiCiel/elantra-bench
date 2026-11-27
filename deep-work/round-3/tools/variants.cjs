// usage: node variants.cjs <outdir> <crop x0,y0,x1,y1> name1 "js1" name2 "js2" ...  -> page shots (1400x860 default car view), each after running js
const http=require('http'),fs=require('fs'),path=require('path');const root='D:/Projects/elantra-bench';
const {chromium}=require(path.join(root,'node_modules','playwright'));
const [out,crop,...rest]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});const [x0,y0,x1,y1]=crop.split(',').map(Number);
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]).replace(/^\/+/,'')||'index.html');fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end();}r.writeHead(200,{'Content-Type':f.endsWith('.html')?'text/html':'application/octet-stream'});r.end(d);});});
(async()=>{await new Promise(r=>srv.listen(0,r));const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
const p=await (await b.newContext({viewport:{width:1400,height:860}})).newPage();
await p.goto(`http://127.0.0.1:${srv.address().port}/index.html`,{timeout:120000});await p.waitForFunction(()=>window.__bench&&window.__bench.bodyGLB(),null,{timeout:180000,polling:500});
await p.evaluate(()=>{const P=document.querySelector('[data-act="pause"],#pause');});
const pause=await p.$('text=Pause');if(pause)await pause.click();await p.waitForTimeout(1500);
for(let i=0;i<rest.length;i+=2){const nm=rest[i],js=rest[i+1];if(js)await p.evaluate(js);await p.waitForTimeout(1200);
 await p.screenshot({path:path.join(out,nm+'.png'),clip:{x:x0,y:y0,width:x1-x0,height:y1-y0}});console.log('shot',nm);}
await b.close();srv.close();})();
