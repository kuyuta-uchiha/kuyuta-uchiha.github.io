// 見え方の検査: 全ページを実際にブラウザで開き、人の目に見えるかを機械で調べる。
// 使い方: ローカルで `python3 -m http.server 8793 --bind 127.0.0.1` を起動し、
//         ブラウザ操作の道具（Playwright）でこの関数を実行する。画面を変えたら公開前に必ず回す。
// 調べるもの（スマホ幅 390px）:
//   文字   地の色との差（コントラスト比）が 4.5 未満。24px 以上の大きな文字は 3 未満。透けさせた文字（opacity）も計算に入れる
//   線画   黒い線画（-mono.webp）が暗い地に直接置かれている（白かクリームの丸に入れる）
//   はみ出し ページが横にスクロールする
//   画像   読み込めない画像
//   押しにくさ 高さ 32px 未満のボタン・単独のリンク（文中のリンクは除く）
// 機械で測れないもの: 画像やグラデーションの上の文字、動きの途中の見え方、全体の釣り合い。これは画面全体を目で見る。
async (page) => {
  const BASE='http://127.0.0.1:8793/';
  await page.setViewportSize({width:390,height:844});
  await page.goto(BASE+'index.html?nc='+Date.now(),{waitUntil:'domcontentloaded'});
  const pages=await page.evaluate(async()=>{const t=await (await fetch('/sitemap.xml?nc='+Date.now())).text();const a=[...t.matchAll(/<loc>https:\/\/yuzukan\.net\/([^<]*)<\/loc>/g)].map(m=>m[1]||'index.html');return a.concat(['shindan/simple.html','404.html']);});
  const all={};let total=0;
  const add=(kind,key,u,txt)=>{total++;const k=kind+' | '+key;(all[k]=all[k]||{pages:new Set(),txt}).pages.add(u);};
  for(const u of pages){
    await page.goto(BASE+u+(u.includes('?')?'&':'?')+'nc='+Date.now(),{waitUntil:'load'});
    await page.waitForTimeout(250);
    const rs=await page.evaluate(()=>{
      const parse=c=>{const m=c.match(/[\d.]+/g);if(!m)return null;return {r:+m[0],g:+m[1],b:+m[2],a:m[3]===undefined?1:+m[3]};};
      const over=(f,b)=>({r:f.r*f.a+b.r*(1-f.a),g:f.g*f.a+b.g*(1-f.a),b:f.b*f.a+b.b*(1-f.a),a:1});
      const lum=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(c.r)+.7152*f(c.g)+.0722*f(c.b);};
      const shown=el=>{let op=1,e=el;while(e&&e!==document.documentElement){const c=getComputedStyle(e);if(c.display==='none'||c.visibility==='hidden'||e.hidden)return 0;op*=parseFloat(c.opacity);e=e.parentElement;}return op;};
      const bgOf=el=>{let layers=[],img=false,e=el;while(e){const c=getComputedStyle(e);if(c.backgroundImage&&c.backgroundImage!=='none')img=true;const b=parse(c.backgroundColor);if(b&&b.a>0){layers.push(b);if(b.a>=1)break;}e=e.parentElement;}let bg={r:255,g:255,b:255,a:1};for(const l of layers.reverse())bg=over(l,bg);return {bg,img};};
      const name=el=>el.tagName.toLowerCase()+(el.className&&typeof el.className==='string'?'.'+el.className.trim().split(/\s+/).slice(0,2).join('.'):'');
      const out=[];
      for(const el of document.querySelectorAll('body *')){
        if(['SCRIPT','STYLE','NOSCRIPT'].includes(el.tagName)||el.closest('svg'))continue;
        const txt=[...el.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent.trim()).join('');
        if(!txt||/^[—→・|｜\/]+$/.test(txt))continue;
        const op=shown(el);if(op<0.05)continue; // 動きの前で見えていないものは測らない
        const cs=getComputedStyle(el);const {bg,img}=bgOf(el);
        const c=parse(cs.color);c.a*=op;const fg=over(c,bg);
        const a=lum(fg),b=lum(bg);const ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
        if(ratio<(parseFloat(cs.fontSize)>=24?3:4.5))out.push(['文字',name(el)+' | '+cs.color+(op<1?' 透け'+op.toFixed(2):'')+' | '+(img?'画像の上':'色の上')+' | '+ratio.toFixed(2),txt.slice(0,18)]);
      }
      for(const im of document.querySelectorAll('img')){
        if(shown(im)<0.05)continue;
        if(im.complete&&!im.naturalWidth&&im.getAttribute('src'))out.push(['画像','読み込めない '+im.getAttribute('src'),'']);
        if(/-mono\.webp/.test(im.getAttribute('src')||'')&&!/invert/.test(getComputedStyle(im).filter)){const {bg}=bgOf(im);if(lum(bg)<0.2)out.push(['線画','暗い地に直接 '+name(im.parentElement)+' > '+im.getAttribute('src').split('/').pop(),'']);}
      }
      if(document.documentElement.scrollWidth>innerWidth+1)out.push(['はみ出し','横に '+(document.documentElement.scrollWidth-innerWidth)+'px','']);
      for(const el of document.querySelectorAll('a,button')){
        if(shown(el)<0.05)continue;const r=el.getBoundingClientRect();if(!r.width||!r.height)continue;
        const inline=getComputedStyle(el).display==='inline'&&el.parentElement&&el.parentElement.textContent.trim().length>el.textContent.trim().length+4;
        if(!inline&&r.height<32)out.push(['押しにくさ',name(el)+' 高さ'+Math.round(r.height)+'px',el.textContent.trim().slice(0,14)]);
      }
      return out;
    });
    for(const [kind,key,txt] of rs)add(kind,key,u,txt);
  }
  const rows=Object.entries(all).map(([k,v])=>`${k} | ${v.pages.size}ページ | 例 ${[...v.pages][0]}${v.txt?' 「'+v.txt+'」':''}`).sort();
  return 'ページ '+pages.length+' / 気になる所 '+total+' 件・'+rows.length+' 種類\n'+rows.join('\n');
}
