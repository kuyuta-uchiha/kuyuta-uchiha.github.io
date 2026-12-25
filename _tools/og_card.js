// 共有カードを撮る。じかに呼ばず、python3 _tools/og.py から使う（標準入力でカードの中身の JSON を受けとる）
// playwright-core の場所は環境変数 PW で変えられる
const pw=require(process.env.PW||'/Users/y/.npm/_npx/e41f203b7505f1fb/node_modules/playwright-core');
const fs=require('fs'),path=require('path');const q=Object.entries(JSON.parse(fs.readFileSync(0,'utf8')));
(async()=>{const b=await pw.webkit.launch();let bad=0;fs.mkdirSync('img/og',{recursive:true});
await Promise.all([...Array(Math.min(6,q.length))].map(async()=>{const p=await b.newPage({viewport:{width:1200,height:630}});await p.goto('file://'+path.resolve('_tools/og_card.html'));
  while(q.length){const [k,d]=q.shift();const r=await p.evaluate(d=>window.ireru(d),d);await p.waitForTimeout(120);
    if(!r.ok){bad++;console.log('はみ出し',k,JSON.stringify(r));}
    await p.screenshot({path:'img/og/'+k+'.jpg',type:'jpeg',quality:86});}
  await p.close();}));
await b.close();if(bad)process.exit(1);})();
