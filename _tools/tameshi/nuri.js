// 顔の絵の中を白くぬる。外がわ（ふちからつながる透明な所）だけを透明のまま残す
const pw=require('/Users/y/.npm/_npx/e41f203b7505f1fb/node_modules/playwright-core');const fs=require('fs');const [,, ROOT, OUT]=process.argv;
(async()=>{const b=await pw.webkit.launch();const p=await b.newPage();
for(const k of ['normal','steam','happy','sad']){
  const src='data:image/webp;base64,'+fs.readFileSync(ROOT+'/img/yuzu-'+k+'-mono.webp').toString('base64');
  const r=await p.evaluate(async src=>{const im=new Image();im.src=src;await im.decode();const X=160,Y=100,W=320,H=260;const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');g.drawImage(im,-X,-Y);const d=g.getImageData(0,0,W,H),a=d.data;
    const wall=new Uint8Array(W*H);for(let i=0;i<W*H;i++)if(a[i*4+3]>50)wall[i]=1;
    let fat=new Uint8Array(wall);for(let k=0;k<4;k++){const nx=new Uint8Array(fat);for(let y=1;y<H-1;y++)for(let x=1;x<W-1;x++){const i=y*W+x;if(fat[i]){nx[i-1]=nx[i+1]=nx[i-W]=nx[i+W]=1}}fat=nx}
    const out=new Uint8Array(W*H),st=[];for(let x=0;x<W;x++){st.push(x);} for(let y=0;y<H;y++){st.push(y*W);st.push(y*W+W-1)}
    // 下のふちは体につながるので、外あつかいにしない
    while(st.length){const i=st.pop();if(out[i]||fat[i])continue;out[i]=1;const x=i%W,y=(i/W)|0;if(x>0)st.push(i-1);if(x<W-1)st.push(i+1);if(y>0)st.push(i-W);if(y<H-1)st.push(i+W)}
    let near=new Uint8Array(out);for(let k=0;k<4;k++){const nx=new Uint8Array(near);for(let y=1;y<H-1;y++)for(let x=1;x<W-1;x++){const i=y*W+x;if(near[i]&&1){nx[i-1]=nx[i+1]=nx[i-W]=nx[i+W]=1}}near=nx}
    let n=0;for(let i=0;i<W*H;i++){if(out[i])continue;if(near[i]&&!wall[i])continue;const al=a[i*4+3]/255;if(al<1){n++;for(let j=0;j<3;j++)a[i*4+j]=Math.round(a[i*4+j]*al+255*(1-al));a[i*4+3]=255}}
    // 太らせた線のすぐ外に残る半透明は、そのまま
    g.putImageData(d,0,0);return {n,png:c.toDataURL('image/png')}},src);
  fs.writeFileSync(OUT+'/'+k+'.png',Buffer.from(r.png.split(',')[1],'base64'));console.log(k,'ぬった画素',r.n)}
await b.close()})()
