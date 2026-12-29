/* 診断の答えを、選ばれた町での1泊として見せる。中身は、その町のページと js/ichinichi.json から読む。
   読めなかったときは、これまでの結果のカードがそのまま残る。見た目は css/ippaku.css と css/tabi.css */
(function(){
  const $=i=>document.getElementById(i),ga=(n,p)=>{if(window.gtag)gtag('event',n,p);};
  const ato=['.rother-places','.rnear','.res-disclaimer','#yuzuHappy','.retry'],kimeta=['.rbook-head','.rbook-s','.rbook-row','.riki','.res-share'];
  const kata=(el,ws)=>ws.forEach(w=>{const s=document.createElement('span');s.textContent=w;el.appendChild(s);});
  const slug=p=>p.u.slice(6,-5),yuku=el=>el.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth',block:'start'});
  let HI=null,ban=0,hajime=true,mita=[];
  function css(){return Promise.all(['/css/tabi.css?v=30','/css/ippaku.css?v=16'].map(h=>new Promise((ok,ng)=>{
    if(document.querySelector('link[href="'+h+'"]'))return ok();
    const l=document.createElement('link');l.rel='stylesheet';l.href=h;l.onload=ok;l.onerror=ng;document.head.appendChild(l);})));}
  /* 予約・残す・送るは「ここにする」のあとへ、ほかの町ややり直しは、その下へ。1回だけ動かす */
  function utsusu(){if(!hajime)return;hajime=false;
    const k=$('ipKimeta'),a=$('ipAto'),l=$('ipYomu');
    kimeta.forEach(c=>{const e=document.querySelector('#res '+c);if(e)k.insertBefore(e,l);});
    [...document.querySelectorAll(ato.map(c=>'#res '+c).join(','))].forEach(e=>a.appendChild(e));}
  let DK=null;   /* 「どこから行く？」の箱。町を替えるたびに置き直すので、つかんでおく */
  function gyo(dl,a,ws){if(!ws)return;const t=document.createElement('dt'),d=document.createElement('dd');t.textContent=a;if(typeof ws==='string')d.innerHTML=ws;else kata(d,ws);dl.append(t,d);}
  window.ipTojiru=function(){ban++;mita=[];window.KIMETA=null;$('ippaku').hidden=true;$('rWhy').classList.remove('ato');document.querySelector('.rplace-block').hidden=false;};
  window.ipMita=()=>mita;
  window.ippaku=function(pl,o){
    const b=++ban,sec=$('ippaku'),kado=document.querySelector('.rplace-block'),mon=new Date().getMonth()+1;
    window.KIMETA=null;kado.hidden=true;if(!mita.includes(pl.u))mita.push(pl.u);
    return Promise.all([fetch(pl.u).then(r=>{if(!r.ok)throw 0;return r.text();}),ichiYomu(),css()]).then(([t,ic])=>{
      if(b!==ban)return;
      const d=new DOMParser().parseFromString(t,'text/html'),q=x=>d.querySelector(x),me=ic[slug(pl)]||[],sc=$('ipSc');
      const to=q('.tb-tobira');if(!to)throw 0;{const z=(ic._kotoba||{})[slug(pl)],e=to.querySelector('.tb-kotoba');if(z&&e&&z[0].includes(new Date().getMonth()+1))e.innerHTML=z[1].join('<br>');}
      const ima=l=>me.some(x=>x[0]===l&&(!x[2]||x[2].includes(mon))),fa=((ic._fuyuaji||{})[slug(pl)]||[]),fuyu=fa.length&&fa[2].includes(mon)?fa:null;
      d.querySelectorAll('[id]').forEach(x=>x.removeAttribute('id'));d.querySelectorAll('script').forEach(x=>x.remove());
      const so=$('ipSo');so.innerHTML='';/* 「〇〇と答えたあなたに」が上に出ているときは、同じことを2度言わず、すぐ町を見せる */
      const onaji=!o.so&&$('rNote')&&!$('rNote').hidden;so.parentNode.classList.toggle('mijikaku',!!onaji);so.hidden=!!onaji;kata(so,o.so||o.kimochi||['そんなあなたを、','連れていきたい','町があります。']);
      const wk=$('ipWake');wk.innerHTML='';/* 選んだわけは、町の名前の下に出す */
      if(o.toi){const s=document.createElement('span');s.textContent=o.toi;wk.appendChild(s);}
      sc.innerHTML='';const h1=to.querySelector('h1');if(h1){h1.setAttribute('role','heading');h1.setAttribute('aria-level','2');}
      sc.appendChild(document.importNode(to,true));
      {const e=sc.querySelector('.onsen-fig figcaption small');if(e)e.textContent='絵はイメージ';}   /* 湯の色の面は、この画面では出さない */
      /* 町の名前のすぐ下に、行くと決めるための数行 */
      const im=document.createElement('dl');im.className='ima3';
      if(o.wake){const hen=o.wake.map(x=>{const p=document.createElement('p');kata(p,x);return p.outerHTML;}).join('');
        /* 町の一言は、点ごとでなく、文ごとに行を分ける。折れるのは助詞のあとだけ。かぎかっこと、点・丸の前では折らない */
        const wa=x=>x.replace(/([^こそあどお][をにはがでとへもてや]|[^こそあど]の)(?=[一-龥ァ-ヴ0-9])/g,'$1<wbr>').replace(/を(?=[ぁ-ん])/g,'を<wbr>');
        const nz=x=>x.replace(/[\s、。「」]/g,''),tk=nz(to.textContent),kasanaru=b=>{const x=nz(b);let n=0;for(let i=0;i<x.length-3;i++)if(tk.includes(x.substr(i,4)))n++;const kj=x.match(/[一-龥ァ-ヴ]/g)||[],on=kj.filter(c=>tk.includes(c)).length;return n>=3||on>=4&&on/kj.length>=.5;};/* 縦書きの一言と同じ話は、2度言わない（2026-12-29） */
        const bun=((o.t||'').match(/[^。]+。?/g)||[]).filter(b=>!kasanaru(b)).map(b=>'<p class="wk-t">'+b.split(/(「[^」]{1,10}」[はがをにのもでとへ]?[、。]?|[^、。」][、。])/).map((x,i)=>i%2?(x[0]==='「'?'<wbr>':'')+'<span class="np">'+x+'</span><wbr>':wa(x)).join('')+'</p>').join('');
        gyo(im,'選んだわけ',hen+bun);}
      const cj=q('.chika-j'),aji=q('.tb-aji'),an=aji&&aji.querySelector('b'),ab=aji&&aji.querySelector('.tb-ajib');
      gyo(im,'行き方',yzMichi((ic._iki||{})[slug(pl)]||(cj&&cj.innerHTML),dokoYomu()).replace(/(確かめてくださいね。<\/small>)$/,'$1<a class="michi-a" href="'+pl.u+'#iki">駅からの行き方</a>'));
      /* 「どこから行く？」は、行き方のすぐ下（2026-12-29 ゆりこの指摘。行き方の欄が無い町では、決める所に置く） */
      {const h=im.lastElementChild,ari=h&&h.previousElementSibling&&h.previousElementSibling.textContent==='行き方';DK=DK||$('ipDoko');(ari?h:$('ipKiku')).appendChild(DK);}
      const yu=q('.tb-kibun .tb-yu');if(yu){gyo(im,'お湯',yu.dataset.k?[yu.dataset.k]:yu.innerHTML);if(o.chu){const c=document.createElement('p');c.className='chu';phr(c,o.chu);im.lastElementChild.appendChild(c);}}   /* 源泉の熱さは、入る湯の温度と読みちがえるので出さない（2026-12-27） */
      const jiki=(z=>z&&z.length&&!z.includes(mon))((ic._ajitsuki||{})[slug(pl)]||pl.e);
      if(fuyu){gyo(im,'冬の味',[fuyu[0]]);if(an)an.textContent=fuyu[0];if(ab){ab.textContent='';kata(ab,fuyu[1]);}}
      else if(an&&!jiki)gyo(im,'名物',[an.textContent]);
      me.filter(x=>x[0]==='行く前に').forEach(x=>gyo(im,x[0],x[1]));
      sc.appendChild(im);
      {const w=document.createElement('div');w.className='ip-saki';const x=document.createElement('button');x.type='button';x.className='k1';x.textContent='ここにする';x.onclick=()=>$('ipKoko').click();const y=document.createElement('p');y.textContent='もう少し見てから決めるなら、下へ。';w.append(x,y);sc.appendChild(w);}
      /* お湯の説明は、町を見たあとに読む形にする。入浴を避ける人の注意が入る硫黄泉と酸性泉は、町より先に読めるよう、動かさない */
      {const y=$('rWhy'),sn=$('rSense'),u=y&&!o.so&&!/避ける/.test(y.textContent)&&y.textContent.trim();if(y)y.classList.toggle('ato',!!u);
        if(u){const w=document.createElement('div');w.className='ip-yu';const a=document.createElement('p'),b=document.createElement('p');a.textContent='あなたに合うお湯　'+(sn?sn.textContent.trim():'');b.innerHTML=y.innerHTML;w.append(a,b);sc.appendChild(w);}}
      if(o.chu&&!im.querySelector('.chu')){const c=document.createElement('p');c.className='ip-chu';phr(c,o.chu);sc.insertBefore(c,sc.lastChild);}
      const hi=document.createElement('div');hi.className='tb-hi';
      const ts=q('.tb-hi>.tb-s:not(.tb-aruku)');if(ts){const c=document.importNode(ts,true);const eru=c.querySelector('p[data-k]');c.querySelectorAll('p:not(.tb-l)').forEach((x,i)=>{if(eru?x!==eru:i)x.remove();});hi.appendChild(c);}const mukashi=ts&&/昔の話/.test((ts.querySelector('.tb-l')||{}).textContent||'')&&hi.firstChild;
      const ar=q('.tb-aruku');if(aji){aji.remove();const ag=aji.querySelector("img");if(ag)ag.setAttribute("src",ag.getAttribute("src").split("#")[0]);}
      if(ar&&(ima('歩いたら')||(ar_=>ar_&&(!ar_.length||ar_.includes(mon)))((ic._aruku||{})[slug(pl)])))hi.appendChild(document.importNode(ar,true));
      if(aji&&!(jiki&&!fuyu)){const w=document.createElement('div');w.className='taberu';const l=aji.querySelector('p');if(l)l.textContent='おなかがすいたら';w.appendChild(document.importNode(aji,true));hi.appendChild(w);}
      if(mukashi&&hi.lastChild!==mukashi)hi.appendChild(mukashi);   /* 昔の話は、歩く楽しみのあと */
      /* いまの季節でない1文（冬の「秋は、りんごが実ります」など）は、ここでは外す。町のページには残る。閉まる・通れない話は、いつも残す（2026-12-29） */
      {const K={早春:[2,3],春:[3,4,5],初夏:[5,6],夏:[6,7,8],秋:[9,10,11],冬:[12,1,2]},yoi=b=>{const w=b.replace(/<[^>]*>/g,'').trim().match(/^(早春|初夏|春|夏|秋|冬)(?:は|に|の|になると)/);return !w||K[w[1]].includes(mon)||/閉ま|休み|休業|通れ|入れません|通行止め|気をつけ/.test(b);},MA=/<i class="tb-ma"><\/i>/;
        hi.querySelectorAll('.tb-s p:not(.tb-l)').forEach(p=>{let kawaru=0;const D=p.innerHTML.split(MA).map(d=>{const x=document.createElement('p');x.innerHTML=d;const L=x.textContent.match(/[^。]+。[」』）]?/g)||[],h=p.parentNode.querySelector('h2'),n=L.filter(yoi);if(n.length===L.length||h&&/紅葉|桜|新緑|ホタル|花/.test(h.textContent))return d;kawaru=1;return n.join('').replace(/&/g,'&amp;').replace(/</g,'&lt;');}).filter(d=>d.trim());if(kawaru&&D.length)p.innerHTML=D.join('<i class="tb-ma"></i>');});}
      sc.appendChild(hi);
      const yo=q('.tb-yoru'),yl=yo&&yo.querySelector('.tb-l');if(yo&&(ima((yl&&yl.textContent.trim())||'日が暮れたら')||(slug(pl)==='ginzan'&&mon===12)))sc.appendChild(document.importNode(yo,true));
        /* 町のページの夜の話が夏・秋・朝などのとき、冬は、冬の夜の話を出す（朝の話があれば、その前に） */
        let yf=(ic._yofuyu||{})[slug(pl)];if(yf&&yf[3]){const t=new Date(),z=x=>String(x).padStart(2,'0'),h=t.getFullYear()+'-'+z(t.getMonth()+1)+'-'+z(t.getDate());if(h<yf[3][0]||h>yf[3][1])yf=null;}
        /* 年末年始は、町の湯の時間が変わる所が多い。閉まる時間や休みを書いた夜の場面は、12月28日から1月3日のあいだ出さない（泊まった宿の湯は別。2026-12-29） */
        if(yf&&yzShogatsu(yf[1]))yf=null;
        const kure=yl&&/^(日が暮れたら|湯上がりに)$/.test(yl.textContent.trim())&&ima(yl.textContent.trim());
        if(yf&&(mon===12||mon<3)&&!kure){const n=document.createElement('section');n.className='tb-yoru';n.innerHTML='<div class="tb-s"><p class="tb-l">日が暮れたら</p><h2></h2><p></p></div><div class="tb-tsuki '+yf[2]+'" aria-hidden="true"></div>';
          yf[0].forEach((w,i)=>{const h=n.querySelector('h2'),x=document.createElement('span');x.className='tb-n';x.textContent=w;if(i)h.appendChild(document.createElement('br'));h.appendChild(x);});n.querySelector('h2+p').innerHTML=yf[1];
          const a=sc.lastChild;if(a.classList.contains('asa'))sc.insertBefore(n,a);else sc.appendChild(n);}
      /* 同じ食べものの話が、あとの場面にもあるときは、「おなかがすいたら」を出さない（「名物」の行に残る） */
      {const w=sc.querySelector('.taberu'),b=w&&w.querySelector('b'),nm=b&&b.textContent.replace(/^.*の(?=.{3})/,'');if(nm&&[...sc.querySelectorAll('.tb-yoru')].some(y=>y.textContent.includes(nm)))w.remove();}
      /* 選んだわけのうち、すぐ下の場面で読める話（5文字以上つづけて同じ）は、上では言わない。「ここにする」までを近くする（2026-12-29） */
      {const nz=x=>x.replace(/[\s、。「」]/g,''),st=[...sc.querySelectorAll('.tb-hi,.tb-yoru')].map(x=>nz(x.textContent)).join('｜');sc.querySelectorAll('.wk-t').forEach(p=>{const x=nz(p.textContent);for(let i=0;i<x.length-4;i++)if(st.includes(x.substr(i,5))){p.remove();break;}});}
      /* 夜の場面は、その時間の気分を先に。料金・受付・休みは、下に小さく（2026-12-27） */
      sc.querySelectorAll('.tb-yoru h2+p').forEach(p=>{const bun=p.innerHTML.match(/[^。]+。?/g)||[],ch=x=>/\d円|休み|受付|月\d+日まで/.test(x.replace(/<[^>]+>/g,'')),ko=bun.filter((x,i)=>i&&ch(x));
        if(!ko.length||bun.some(x=>(x.match(/<span/g)||[]).length!==(x.match(/<\/span/g)||[]).length))return;
        const m=document.createElement('p');m.className='koma';m.innerHTML=ko.join('');p.innerHTML=bun.filter((x,i)=>!i||!ch(x)).join('');p.after(m);});
      utsusu();
      const h=$('ipKiku').querySelector('h2');h.innerHTML='';kata(h,[pl.n+'に、','しますか。']);
      $('ipKiku').hidden=false;$('ipKimeta').hidden=true;
      $('ipKoko').onclick=()=>{ga('kimeru',{machi:slug(pl),shindan_type:o.key});try{localStorage.setItem('yz_kimeta',slug(pl));}catch(e){}window.KIMETA={n:pl.n,u:pl.u,s:[]};
        const k=$('ipKimeta'),h2=k.querySelector('h2'),dl=k.querySelector('dl');h2.textContent=pl.n+'へ。';dl.innerHTML='';k.querySelectorAll('.ip-e,.ip-ei').forEach(x=>x.remove());if($('ipSc').querySelector('.onsen-fig')){const i=new Image();i.className='ip-e';i.alt='';i.decoding='async';const q=document.createElement('p');q.className='ip-ei';const fc=$('ipSc').querySelector('.onsen-fig figcaption');if(fc)q.innerHTML=fc.innerHTML;else q.textContent='絵はイメージ';i.onerror=()=>{i.remove();q.remove();};i.src='img/hero-sp/onsen-'+slug(pl)+'.webp';h2.after(i,q);}
        {k.querySelectorAll('.ip-tobu').forEach(x=>x.remove());const w=document.createElement('div');w.className='ip-tobu';[['行き方を見る',()=>[...dl.querySelectorAll('dt')].find(x=>x.textContent==='行き方')],['宿をさがす',()=>k.querySelector('.rbook-head')]].forEach(z=>{const b=document.createElement('button');b.type='button';b.textContent=z[0];b.onclick=()=>{const x=z[1]();if(x)scrollTo({top:x.getBoundingClientRect().top+scrollY-96,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'});};w.append(b);});dl.before(w);}
        /* 決めたあとは、まず1泊を短く。上で見せた場面の見出しを、時間の順に3つまで（送る文にも同じものが入る） */
        {const S=$('ipSc'),h2=x=>x&&x.querySelector('h2'),lb=x=>x&&(x.querySelector('.tb-l')||{}).textContent||'',ts=S.querySelector('.tb-hi>.tb-s:not(.tb-aruku)'),ar=S.querySelector('.tb-aruku'),ta=S.querySelector('.taberu b'),yo=S.querySelector('.tb-yoru:not(.asa)'),L=[];
          /* 歩く話と同じ食べものは、2行つづけない */const at=h2(ar)?h2(ar).textContent:'',kasa=ta&&((ta.textContent.match(/[一-龥ァ-ヴー]{2,}/g)||[]).some(w=>w!=='温泉'&&at.includes(w))||/くじらもち/.test(at));
          if(h2(ar))L.push(['歩いたら',h2(ar)]);if(ta&&!kasa)L.push(['おなかがすいたら',ta]);if(h2(yo))L.push([lb(yo).trim()||'日が暮れたら',h2(yo)]);
          if(L.length<2&&h2(ts)&&!(L.length&&/昔の話/.test(lb(ts))))L.unshift([lb(ts).trim(),h2(ts)]);
          const yu=q('.tb-kibun .tb-yu');if(yu)gyo(dl,'お湯',yu.dataset.k?[yu.dataset.k]:yu.innerHTML);   /* 合うお湯で選んだので、お湯の話から */
          L.forEach(z=>{const h=z[1].cloneNode(true);h.querySelectorAll('br').forEach(x=>x.remove());gyo(dl,z[0],h.innerHTML);window.KIMETA.s.push(h.textContent.trim().replace(/。$/,''));
            /* 見出しだけだと、用語の並びに見える。その場面から、見出しと同じことばがいちばん多く入った文を1つ添える（食べものは、はじめの文）。
               長い文・かっこの途中で切れた文・1文だけでは意味の通らない文（「…した侍。」など）・いまの季節でない文は出さない */
            const ta1=z[1].tagName==='B',p=ta1?z[1].parentNode.querySelector('.tb-ajib'):z[1].parentNode.querySelector('p:not(.tb-l)'),g=new Date().getMonth()+1,ki={春:[3,4,5],桜:[3,4,5],初夏:[5,6],夏:[6,7,8],ホタル:[6],秋:[9,10,11],紅葉:[9,10,11],冬:[12,1,2],雪:[12,1,2]},
              ko=[...new Set(h.textContent.match(/[一-龥ァ-ヴー]/g)||[])],ten=x=>!x?0:ta1?1:ko.filter(c=>x.includes(c)).length,
              N=((p&&p.textContent.match(/[^。]+。/g))||[]).map(x=>x.trim()),
              /* 読んで合わなかった町だけ、文を決めておく（空なら出さない） */
              kime=({kusatsu:{'歩いたら':'鬼の茶釜','おなかがすいたら':''},tamagawa:{'おなかがすいたら':''},shirahama:{'おなかがすいたら':''},oigami:{'おなかがすいたら':''},ikaho:{'おなかがすいたら':''},tokachidake:{'おなかがすいたら':'横隔膜'},dogo:{'歩いたら':'空の散歩道','日が暮れたら':'赤いガラス'},hakone:{'日が暮れたら':''},sukayu:{'日が暮れたら':'女性だけの時間'},unazuki:{'歩いたら':'くろなぎ'},akiu:{'歩いたら':'秋保工芸の里'},ibusuki:{'おなかがすいたら':'源泉で作る温泉卵'}}[slug(pl)]||{})[z[0]],
              t=kime!==undefined?kime&&N.find(x=>x.includes(kime))||'':N.filter(x=>x.length<=48&&/(です|ます|ました|でした|ません|だそう|そうです)。$/.test(x)&&!/^(その|この|そこ|ここ|また|ほか|どちら)/.test(x)&&x.split('（').length===x.split('）').length&&!Object.keys(ki).some(w=>x.includes(w)&&!ki[w].includes(g))).reduce((a,x)=>ten(x)>ten(a)?x:a,'');
            if(t){const s=document.createElement('p');s.className='ip-soe';/* 折るのは、ことばの切れ目（助詞や読点のあと）だけ。短い「」と、終わりのことばは、途中で折らない */
              const m=(t.match(/[一-龥ァ-ヴー々]*[ぁ-ん]+。$/)||[''])[0],o=m.length>12?m.slice(-6):m,jk=x=>{const w=document.createElement('i');w.className='jk';w.textContent=x;return w;};
              t.slice(0,t.length-o.length).split(/(「[^」]{1,14}」[はがをにでとへのも]?)/).forEach((x,i)=>{if(i%2){s.append(document.createElement('wbr'),jk(x),document.createElement('wbr'));return;}x.replace(/([ぁ-ん、）])(?=[一-龥ァ-ヴ0-9])/g,'$1\n').split('\n').forEach((y,n)=>{if(n)s.append(document.createElement('wbr'));s.append(y);});});s.append(document.createElement('wbr'),jk(o));dl.lastElementChild.append(s);}});}
        me.filter(x=>x[0]==='行く前に').forEach(x=>gyo(dl,x[0],x[1]));gyo(dl,'行き方',yzMichi((ic._iki||{})[slug(pl)]||(cj&&cj.innerHTML),dokoYomu()).replace(/(確かめてくださいね。<\/small>)$/,'$1<a class="michi-a" href="'+pl.u+'#iki">駅からの行き方</a>'));
        const ko=[...d.querySelectorAll('.tb-kotowari')].find(x=>/避けるとされ/.test(x.textContent));/* 数字の但し書きも同じ形なので、お肌の断りだけを選ぶ */if(ko){gyo(dl,'お肌のこと',ko.innerHTML);dl.lastElementChild.className='ip-hada';}
        /* 旅の日にち。残すと、トップに「旅まで、あと〇日。」と出る（このブラウザの中だけ） */
        {k.querySelectorAll('.ip-hi').forEach(x=>x.remove());const w=document.createElement('div'),l=document.createElement('label'),i=document.createElement('input'),s=document.createElement('p'),t=new Date(),z=x=>String(x).padStart(2,'0'),kyou=t.getFullYear()+'-'+z(t.getMonth()+1)+'-'+z(t.getDate());
          w.className='ip-hi';l.textContent='いつ行きますか';l.htmlFor=i.id='ipHi';i.type='date';i.min=kyou;s.setAttribute('role','status');
          const b=document.createElement('div');b.className='ip-hi-b';
          const iu=()=>{s.textContent='';b.classList.toggle('kara',!i.value);window.KIMETA.d=i.value;const n=i.value&&Math.round((new Date(i.value+'T00:00')-new Date(kyou+'T00:00'))/864e5);kata(s,!i.value?['選ぶと、','トップに、','あと何日かが出ます。']:n>1?['旅まで、','あと'+n+'日。','トップにも出ます。']:n===1?['旅は、','あしたです。']:['今日が、','旅の日です。']);};
          try{const h=JSON.parse(localStorage.getItem('yz_hi')||'null');if(h&&h[0]===slug(pl)&&h[1]>=kyou)i.value=h[1];}catch(e){}
          i.onchange=()=>{if(i.value&&i.value<kyou)i.value='';try{if(i.value){localStorage.setItem('yz_hi',JSON.stringify([slug(pl),i.value]));ga('tabi_no_hi',{machi:slug(pl)});}else localStorage.removeItem('yz_hi');}catch(e){s.textContent='このブラウザでは、日にちを残せませんでした。';return;}iu();};
          iu();b.append(i);w.append(l,b,s);dl.after(w);HI=w;}
        /* 決めた人がいちばん先にしたいのは宿なので、1泊のまとめ → 宿 → 日にち → 送る、の順 */
        const a=$('ipYomu');a.href=pl.u;a.textContent=pl.n+'を、くわしく読む';
        /* その町の宿がならぶ、公式の案内（広告ではない）。町が変わるたびに入れかえる */
        k.querySelectorAll('.iki-yado-k,.ip-koko').forEach(x=>x.remove());const yk=q('.iki-yado-k'),rr=k.querySelector('.rbook-row');
        if(yk&&rr){const n=document.importNode(yk,true),w=document.createElement('p');w.className='ip-koko';w.textContent='次の案内は、広告ではありません。';rr.after(w,n);}
        {const ri=k.querySelector('.riki'),so=k.querySelector('.res-share');if(ri)ri.before(HI);if(so)HI.after(so);}
        k.querySelectorAll('.rbook-row,.riki,.res-share').forEach(e=>{e.style.opacity=1;});
        $('ipKiku').hidden=true;k.hidden=false;h2.focus({preventScroll:true});const y=()=>k.scrollIntoView({block:'start'});y();requestAnimationFrame(y);setTimeout(y,300);};
      const tsugi=()=>{o.tsugi();const c=ban;const m=()=>{if(c===ban)yuku($('ipSo').parentNode);};setTimeout(m,350);};
      $('ipHoka').onclick=()=>{ga('hoka_no_machi',{machi:slug(pl)});tsugi();};
      const dk=DK;dk.querySelectorAll('button').forEach(x=>x.remove());
      Object.keys(DOKO).concat('こだわらない').forEach(n=>{const x=document.createElement('button');x.type='button';x.textContent=n;x.setAttribute('aria-pressed',String((dokoYomu()||'こだわらない')===n));
        x.onclick=()=>{try{localStorage.setItem('yz_doko',n==='こだわらない'?'':n);}catch(e){}mita=[];ga('doko',{doko:n});tsugi();};dk.appendChild(x);});
      sec.hidden=false;
    }).catch(()=>{if(b!==ban)return;kado.hidden=false;if(!hajime){sec.hidden=false;$('ipSc').innerHTML='';$('ipSo').innerHTML='';$('ipWake').innerHTML='';$('ipKiku').hidden=true;$('ipKimeta').hidden=false;$('ipKimeta').querySelector('h2').textContent='';$('ipKimeta').querySelector('dl').innerHTML='';const a=$('ipYomu');a.href=pl.u;a.textContent=pl.n+'を、くわしく読む';}});
  };
})();
