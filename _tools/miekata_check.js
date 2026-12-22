// 見え方の検査: 全ページの文字について、地の色との差（コントラスト比）を調べる。
// 使い方: ローカルで `python3 -m http.server 8793 --bind 127.0.0.1` を起動し、
//         ブラウザ操作の道具（Playwright）でこの関数を実行する。画面を変えたら公開前に必ず回す。
// 見るもの: 比が 4.5 未満の文字（24px 以上の大きな文字は 3 未満）。画像の上の文字は機械では測れないので、目で見る。
// 飾りの記号（— や →）と、色分けした図のラベルは、結果を見て人が判断する。
async (page) => {
  await page.setViewportSize({width:390,height:844});
  await page.goto('http://127.0.0.1:8793/index.html',{waitUntil:'domcontentloaded'});
  const pages=await page.evaluate(async()=>{const t=await (await fetch('/sitemap.xml')).text();const a=[...t.matchAll(/<loc>https:\/\/yuzukan\.net\/([^<]*)<\/loc>/g)].map(m=>m[1]||'index.html');return a.concat(['shindan/simple.html','404.html']);});
  const all={};let total=0;
  for(const u of pages){
    await page.goto('http://127.0.0.1:8793/'+u,{waitUntil:'domcontentloaded'});
    await page.waitForTimeout(150);
    const rs=await page.evaluate(()=>{
      const parse=c=>{const m=c.match(/[\d.]+/g);if(!m)return null;return {r:+m[0],g:+m[1],b:+m[2],a:m[3]===undefined?1:+m[3]};};
      const over=(f,b)=>({r:f.r*f.a+b.r*(1-f.a),g:f.g*f.a+b.g*(1-f.a),b:f.b*f.a+b.b*(1-f.a),a:1});
      const lum=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(c.r)+.7152*f(c.g)+.0722*f(c.b);};
      const out=[];
      for(const el of document.querySelectorAll('body *')){
        if(['SCRIPT','STYLE','NOSCRIPT'].includes(el.tagName)||el.closest('svg'))continue;
        const txt=[...el.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent.trim()).join('');
        if(!txt||/^[—→・|｜\/]+$/.test(txt))continue;
        if(el.closest('[hidden]'))continue;
        let hid=false,e=el;while(e&&e!==document.body){const c=getComputedStyle(e);if(c.display==='none'||c.visibility==='hidden'){hid=true;break;}e=e.parentElement;}
        if(hid)continue;
        const cs=getComputedStyle(el);
        let layers=[],img=false;e=el;
        while(e){const c=getComputedStyle(e);if(c.backgroundImage&&c.backgroundImage!=='none')img=true;const b=parse(c.backgroundColor);if(b&&b.a>0){layers.push(b);if(b.a>=1)break;}e=e.parentElement;}
        let bg={r:255,g:255,b:255,a:1};for(const l of layers.reverse())bg=over(l,bg);
        const fg=over(parse(cs.color),bg);
        const a=lum(fg),b=lum(bg);const ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
        const need=parseFloat(cs.fontSize)>=24?3:4.5;
        if(ratio<need)out.push({sel:(el.tagName.toLowerCase()+(el.className&&typeof el.className==='string'?'.'+el.className.trim().split(/\s+/).join('.'):'')),ratio:+ratio.toFixed(2),img,color:cs.color,txt:txt.slice(0,18)});
      }
      return out;
    });
    for(const r of rs){total++;const k=r.sel+' | '+r.color+' | '+(r.img?'画像の上':'色の上')+' | '+r.ratio;(all[k]=all[k]||{n:0,pages:new Set(),txt:r.txt}).n++;all[k].pages.add(u);}
  }
  const rows=Object.entries(all).map(([k,v])=>({k,pages:v.pages.size,ex:[...v.pages][0],txt:v.txt})).sort((a,b)=>parseFloat(a.k.split('|').pop())-parseFloat(b.k.split('|').pop()));
  return 'ページ '+pages.length+' / 読みにくい文字 '+total+' 件・'+rows.length+' 種類\n'+rows.map(r=>`${r.k} | ${r.pages}ページ | 例 ${r.ex} 「${r.txt}」`).join('\n');
}
