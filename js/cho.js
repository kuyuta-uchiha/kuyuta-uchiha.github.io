/* 湯めぐり帳の、めくれる帳面。記録（はんこ・入った日・表紙の色）は、このブラウザの中だけに残す。js/yumeguri.js のあとに読む */
(function(){
var C=window.yuCho,$=function(i){return document.getElementById(i);},ne=$('ch');if(!C||!ne)return;
var hon=$('chHon'),ue=null,shita=null,i=0,P=[],ugoku=false,IRO={kon:['紺','#23303a'],koke:['苔','#3a4a3e'],budo:['葡萄','#483a4e'],shiro:['白','#eef0ef']};
var mi=function(u){return C.YU.filter(function(y){return y[1]&&y[0]===u;})[0];};
var kan=function(n){var k='〇一二三四五六七八九';return n<10?k[n]:(n<20?'':k[Math.floor(n/10)])+'十'+(n%10?k[n%10]:'');};
var hizuke=function(d){var m=/^(\d{4})-(\d\d)-(\d\d)$/.exec(d||'');return m?m[1].split('').map(function(c){return '〇一二三四五六七八九'[+c];}).join('')+'年　'+kan(+m[2])+'月'+kan(+m[3])+'日':'';};
var kyou=function(){var d=new Date();return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);};
/* ページの順: 表紙 → 入った湯（日付の古い順） → 白いページ（「行ってみたい湯」のページは 2026-12-31 に外した） */
var narabe=function(){var hi=C.hi(),a=C.load().filter(mi),g=new Date().getMonth(),ki=g<2||g>10?'winter':g<5?'spring':g<8?'summer':'autumn';
  a=a.map(function(u,n){return [u,hi[u]||'',n];}).sort(function(x,y){return x[1]<y[1]?-1:x[1]>y[1]?1:x[2]-y[2];}).map(function(x){return x[0];});
  /* まだ何も無い人には、いまの季節の3か所のページを見せる */
  var s=a.length?[]:[].map.call(document.querySelectorAll('#yuHajime i[data-k="'+ki+'"]'),function(b){return b.dataset.u;}).filter(mi);
  P=[{t:'hyo'}].concat(a.map(function(u){return {t:'yu',u:u};}),s.map(function(u){return {t:'mada',u:u,s:1};}),[{t:'shiro'}]);};
var kaku=function(p){var y=p.u&&mi(p.u),e=y?'<img class="ch-e" src="img/hero-sp/onsen-'+p.u+'.webp" alt="" draggable="false">':'';
  if(p.t==='hyo')return '<div class="ch-p ch-hyo"><p class="ch-dai">湯めぐり帳</p><img src="img/yuzu-steam-mono.webp" alt="" draggable="false"></div>';
  if(p.t==='shiro')return '<div class="ch-p ch-shiro"><p><span>'+(C.load().filter(mi).length?'つぎ':'はじめ')+'の湯の、</span><span>白いページです。</span></p><button type="button" class="ch-erabu">はんこを押す</button></div>';
  var na='<h3 class="ch-na" style="--n:'+Array.from(y[1]).length+'"><a href="onsen-'+p.u+'.html" draggable="false">'+y[1]+'</a></h3><p class="ch-ken">'+y[2]+'</p>';
  if(p.t==='mada')return '<div class="ch-p ch-mada">'+e+na+'<button type="button" class="ch-osu" aria-label="'+y[1]+'に入ったので、はんこを押す">入ったら<br>押す</button></div>';
  var h=C.hi()[p.u];
  return '<div class="ch-p ch-yu">'+e+na+'<label class="ch-hi'+(h?'':' nashi')+'">'+(hizuke(h)||'日付を書く')+'<input type="date" max="'+kyou()+'" value="'+(h||'')+'" aria-label="'+y[1]+'に入った日"></label><span class="ch-in" style="background-image:url(img/kei/h-onsen-'+p.u+'.svg)"></span><p class="ch-kaku" aria-hidden="true">入湯</p></div>';};
var hameru=function(p,k){var d=document.createElement('div');d.innerHTML=kaku(p);var x=d.firstChild;x.classList.add(k);hon.appendChild(x);return x;};
var shirase=function(){var p=P[i],n=P.filter(function(x){return x.t==='yu';}).length,y=p.u&&mi(p.u);
  $('chMae').disabled=i===0;$('chTsugi').disabled=i===P.length-1;$('chTsugi').textContent=i?'めくる':'ひらく';$('chMae').textContent=i===1?'とじる':'もどる';$('chIro').hidden=i!==0;$('chSetsu').hidden=i!==0||n>0;$('chKesu').hidden=p.t!=='yu';
  $('chIma').innerHTML=p.t==='hyo'?(n?'<b>'+n+'</b>湯':''):p.t==='yu'?i+'／'+n:p.t==='mada'?'この季節の湯':'';
  $('chYomi').textContent=p.t==='hyo'?'表紙':y?y[1]+'のページ':'白いページ';};
var egaku=function(){hon.querySelectorAll('.ch-p').forEach(function(x){x.remove();});ue=hameru(P[i],'ch-ue');shirase();
  /* となりのページの絵を、先に読んでおく */
  [i-1,i+1].forEach(function(n){if(P[n]&&P[n].u)new Image().src='img/hero-sp/onsen-'+P[n].u+'.webp';});};
var iku=function(d){var n=i+d;if(ugoku||n<0||n>=P.length)return;ugoku=true;$('chMsg').textContent='';
  var owari=function(){if(!ugoku)return;ugoku=false;i=n;egaku();};
  if(d>0){ue.remove();shita=hameru(P[n],'ch-shita');ue=hameru(P[i],'ch-ue');ue.classList.add('mekuru');}
  else{ue.classList.remove('ch-ue');ue=hameru(P[n],'ch-ue');ue.classList.add('modosu');}
  ue.addEventListener('animationend',function(e){if(e.target===ue)owari();});setTimeout(owari,900);};
var hiraku=function(u){narabe();var n=P.findIndex(function(p){return p.u===u;});if(n<0)return false;i=n;ugoku=false;egaku();return true;};
$('chMae').onclick=function(){iku(-1);};$('chTsugi').onclick=function(){iku(1);if(i===0&&!ne.dataset.h){ne.dataset.h=1;C.kazoe('chomen_hiraku');}};
/* 指でめくる。右から左へ払うと次、左から右へ払うと前。表紙とページの右がわは、押してもめくれる */
var x0=null,y0=0;hon.addEventListener('touchstart',function(e){x0=e.touches[0].clientX;y0=e.touches[0].clientY;},{passive:true});
hon.addEventListener('touchend',function(e){if(x0===null)return;var t=e.changedTouches[0],x=t.clientX-x0,y=t.clientY-y0;x0=null;if(Math.abs(x)>36&&Math.abs(x)>Math.abs(y)*1.3){e.preventDefault();iku(x<0?1:-1);}});
/* はんこを押す。日付は今日（あとでページの日付を押して直せる）。押しまちがえたときのために「取り消す」を出す */
var osu=function(u){var a=C.load();if(a.indexOf(u)<0)a.push(u);if(!C.save(a)){$('chMsg').textContent='このブラウザでは、記録を残せませんでした。';return false;}
  C.hiKaku(u,kyou());C.kazoe('hanko_osu');hiraku(u);ue.querySelector('.ch-in').classList.add('osu');C.chomen();
  /* 日付は今日で入る。前に行った湯のために、その場で直せることを見せる */
  var m=$('chMsg'),b=document.createElement('button'),d=document.createElement('button');m.textContent='はんこを押しました。';d.type=b.type='button';d.textContent='日付を直す';b.textContent='取り消す';m.appendChild(d);m.appendChild(b);
  d.onclick=function(){var n=ue&&ue.querySelector('.ch-hi input');if(!n)return;try{if(n.showPicker){n.showPicker();return;}}catch(x){}n.focus();n.click();};
  b.onclick=function(){C.save(C.load().filter(function(x){return x!==u;}));C.hiKaku(u,'');C.chomen();if(!hiraku(u)){i=0;egaku();}m.textContent='';};return true;};
hon.addEventListener('click',function(e){var p=P[i];
  if(e.target.closest('.ch-osu')){osu(p.u);return;}
  if(e.target.closest('.ch-erabu')){erabu();return;}
  var d=e.target.closest('.ch-hi');if(d){var n=d.querySelector('input');try{if(n.showPicker)n.showPicker();}catch(x){}return;}
  if(e.target.closest('a,button'))return;var r=hon.getBoundingClientRect();iku(i===0||e.clientX-r.left>r.width*.4?1:-1);});
hon.addEventListener('change',function(e){if(e.target.type!=='date')return;var u=P[i].u,v=e.target.value;C.hiKaku(u,v&&v<=kyou()?v:'');hiraku(u);});
/* 入った湯のはんこを消す。押しまちがえたときのために、戻すボタンを出す */
$('chKesu').onclick=function(){var p=P[i];if(!p||p.t!=='yu')return;var u=p.u,y=mi(u),h=C.hi()[u]||'';
  if(!C.save(C.load().filter(function(x){return x!==u;}))){$('chMsg').textContent='このブラウザでは、記録を変えられませんでした。';return;}
  C.hiKaku(u,'');C.kazoe('hanko_kesu');C.chomen();if(!hiraku(u)){narabe();i=Math.min(i,P.length-1);egaku();}
  var m=$('chMsg'),b=document.createElement('button');m.textContent=y[1]+'のはんこを消しました。';b.type='button';b.textContent='戻す';m.appendChild(b);
  b.onclick=function(){var a=C.load();if(a.indexOf(u)<0)a.push(u);C.save(a);C.hiKaku(u,h);C.chomen();hiraku(u);m.textContent='';};};
/* 町をえらんで、その場ではんこを押す（2026-12-31。前は、温泉地のページまで行かないと押せなかった） */
var er=$('er'),KEN='北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split(' '),
  KENR='hokkaido aomori iwate miyagi akita yamagata fukushima ibaraki tochigi gunma saitama chiba tokyo kanagawa nigata toyama ishikawa fukui yamanashi nagano gifu shizuoka aichi mie shiga kyoto osaka hyogo nara wakayama tottori shimane okayama hiroshima yamaguchi tokushima kagawa ehime kochi fukuoka saga nagasaki kumamoto oita miyazaki kagoshima okinawa'.split(' ');
/* ひらがなで打っている途中でも見つかるよう、かなをローマ字にして、ページの名前（kusatsu など）と見くらべる。のばす音は詰める */
var KANA={};'あa いi うu えe おo かka きki くku けke こko さsa しshi すsu せse そso たta ちchi つtsu てte とto なna にni ぬnu ねne のno はha ひhi ふfu へhe ほho まma みmi むmu めme もmo やya ゆyu よyo らra りri るru れre ろro わwa をo んn がga ぎgi ぐgu げge ごgo ざza じji ずzu ぜze ぞzo だda ぢji づzu でde どdo ばba びbi ぶbu べbe ぼbo ぱpa ぴpi ぷpu ぺpe ぽpo'.split(' ').forEach(function(x){KANA[x[0]]=x.slice(1);});
var roma=function(t){var o='',soku=false;for(var n=0;n<t.length;n++){var c=t[n],r=KANA[c],y={'ゃ':'a','ゅ':'u','ょ':'o'}[t[n+1]];
    if(c==='ー')continue;if(c==='っ'){soku=true;continue;}if(!r)return '';
    if(y&&/i$/.test(r)){r=r.slice(0,-1);r+=(/^(sh|ch|j)$/.test(r)?'':'y')+y;n++;}
    if(soku){r=r[0]+r;soku=false;}o+=r;}return o;};
var tsume=function(r){r=r.replace(/-/g,'');for(var z='';z!==r;){z=r;r=r.replace(/ou|oo/g,'o').replace(/uu/g,'u').replace(/ii/g,'i');}return r;};
var MACHI=C.YU.filter(function(y){return y[1];}).map(function(y){var k=KEN.indexOf(y[2]);return {u:y[0],n:y[1],k:y[2],j:k,r:tsume(y[0]),kr:KENR[k]||''};}).sort(function(a,b){return a.j-b.j;});
var erKaku=function(){var q=$('erSagasu').value.replace(/\s/g,''),a=C.load(),r='';
  if(q){var h=q.replace(/[ァ-ヶ]/g,function(c){return String.fromCharCode(c.charCodeAt(0)-96);});r=/^[ぁ-んー]+$/.test(h)?tsume(roma(h)):/^[a-zA-Z-]+$/.test(q)?tsume(q.toLowerCase()):'';}
  /* 名前の頭から合う町を先に、途中で合う町を後ろに */
  var l=MACHI.filter(function(x){return !q||x.n.indexOf(q)>=0||x.k.indexOf(q)>=0||(r&&(x.r.indexOf(r)>=0||x.kr.indexOf(r)===0));});
  if(q)l=l.filter(function(x){return x.n.indexOf(q)===0||(r&&x.r.indexOf(r)===0);}).concat(l.filter(function(x){return !(x.n.indexOf(q)===0||(r&&x.r.indexOf(r)===0));}));
  $('erList').innerHTML=l.map(function(x){var z=a.indexOf(x.u)>=0,n='<span>'+x.n+'<small>'+x.k+'</small></span>';
    return z?'<li class="zumi"><div>'+n+'<i>押してあります</i></div></li>':'<li><button type="button" data-u="'+x.u+'" aria-label="'+x.n+'に、はんこを押す">'+n+'<i aria-hidden="true">押す</i></button></li>';}).join('');
  $('erNashi').hidden=!!l.length;$('erList').scrollTop=0;};
/* 文字を打つ板が出たら、紙をその上に合わせる（板の下にかくれないように） */
var vv=window.visualViewport,erAwase=function(){if(!er.open)return;var kb=vv?Math.max(0,Math.round(innerHeight-vv.height-vv.offsetTop)):0;er.style.bottom=kb>80?kb+'px':'';er.style.height=kb>80?Math.max(240,Math.round(vv.height-12))+'px':'';};
var erabu=function(){if(!er||!er.showModal){location.href='onsen-list.html';return;}
  $('erSagasu').value='';erKaku();er.showModal();document.documentElement.style.overflow='hidden';$('erDai').focus();erAwase();C.kazoe('erabu_hiraku');};
if(er){er.addEventListener('close',function(){document.documentElement.style.overflow='';er.style.bottom=er.style.height='';});
  $('erToji').onclick=function(){er.close();};$('erSagasu').addEventListener('input',erKaku);if(vv)vv.addEventListener('resize',erAwase);
  er.addEventListener('click',function(e){if(e.target===er){er.close();return;}var b=e.target.closest('button[data-u]');if(!b)return;var u=b.dataset.u;er.close();
    if(osu(u))ne.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'});});}
$('yuOsu').onclick=erabu;
/* 表紙の色 */
var iro=function(k){if(!IRO[k])k='kon';ne.dataset.iro=k;ne.style.setProperty('--hy',IRO[k][1]);[].forEach.call($('chIro').querySelectorAll('button'),function(b){b.setAttribute('aria-pressed',b.dataset.k===k);});};
Object.keys(IRO).forEach(function(k){var b=document.createElement('button');b.type='button';b.dataset.k=k;b.setAttribute('aria-label','表紙を'+IRO[k][0]+'にする');b.innerHTML='<i style="background:'+IRO[k][1]+'"></i>';
  b.onclick=function(){try{localStorage.setItem('yumeguri_iro',k);}catch(e){}iro(k);};$('chIro').appendChild(b);});
var k0='';try{k0=localStorage.getItem('yumeguri_iro')||'';}catch(e){}iro(k0);
/* もくじの朱印を押すと、そのページがひらく */
$('yuCho').addEventListener('click',function(e){var a=e.target.closest('a');if(!a)return;var u=a.getAttribute('data-u');if(!u||!hiraku(u))return;e.preventDefault();ne.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'});});
window.addEventListener('yu-kawatta',function(){var u=P[i]&&P[i].u;narabe();if(u&&hiraku(u))return;if(i>=P.length||u)i=0;egaku();});
narabe();var h=(location.hash.match(/^#p=([\w-]+)$/)||[])[1];if(!h||!hiraku(h))egaku();
window.addEventListener('pageshow',function(e){if(e.persisted){narabe();if(i>=P.length)i=0;egaku();}});
})();
