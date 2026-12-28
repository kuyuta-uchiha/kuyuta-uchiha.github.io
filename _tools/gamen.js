// 公開の前に、変わったページをスマホの幅で開き、横にはみ出していないか・絵が出ているかを見る。node _tools/gamen.js ファイル…
// playwright-core の場所は環境変数 PW で変えられる
const pw=require(process.env.PW||'/Users/y/.npm/_npx/e41f203b7505f1fb/node_modules/playwright-core');
const http=require('http'),fs=require('fs'),path=require('path');
const T={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.webp':'image/webp','.jpg':'image/jpeg','.png':'image/png','.woff2':'font/woff2','.mp4':'video/mp4','.json':'application/json'};
const root=path.resolve('.');
const s=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(root)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end();}r.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r);});
s.listen(0,'127.0.0.1',async()=>{const u='http://127.0.0.1:'+s.address().port+'/';const b=await pw.webkit.launch();const q=process.argv.slice(2);let bad=0,n=0;
  await Promise.all([...Array(Math.min(4,q.length))].map(async()=>{while(q.length){const f=q.shift();const p=await b.newPage({viewport:{width:390,height:844}});
    await p.route(x=>!x.href.startsWith(u),r=>r.abort());const e=[];p.on('pageerror',x=>e.push(String(x).slice(0,120)));
    try{await p.goto(u+f,{waitUntil:'load',timeout:20000});
      const r=await p.evaluate(async()=>{const l=[...document.images].filter(i=>i.getAttribute('src'));l.forEach(i=>i.loading='eager');await Promise.race([Promise.all(l.map(i=>i.complete?0:new Promise(k=>{i.onload=i.onerror=k}))),new Promise(k=>setTimeout(k,8000))]);
        return{haba:document.documentElement.scrollWidth,e:l.filter(i=>i.complete&&!i.naturalWidth).map(i=>i.getAttribute('src')),h1:(document.querySelector('h1')||{}).innerText}});
      n++;if(r.haba>390||r.e.length||!r.h1||e.length){bad++;console.log('だめ',f,JSON.stringify(r),e.join(' / '));}
    }catch(x){bad++;console.log('だめ',f,String(x).slice(0,160));}
    await p.close();}}));
  await b.close();s.close();console.log(`画面: ${n} ページを見て、だめ ${bad}`);process.exit(bad?1:0);});
