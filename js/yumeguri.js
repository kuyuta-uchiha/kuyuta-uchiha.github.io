/* 湯めぐり帳。記録はこのブラウザの中だけに残し、どの温泉地に押したかは送らない。データの行は yz.py build が書く */
(function(){
var YU=/*yz:yu*/[["kusatsu","草津温泉","群馬県"],["noboribetsu","登別温泉","北海道"],["yufuin","由布院温泉","大分県"],["hakone","箱根温泉","神奈川県"],["arima","有馬温泉","兵庫県"],["beppu","別府温泉","大分県"],["nyuto","乳頭温泉郷","秋田県"],["zao","蔵王温泉","山形県"],["nagayu","長湯温泉","大分県"],["ikaho","伊香保温泉","群馬県"],["atami","熱海温泉","静岡県"],["gero","下呂温泉","岐阜県"],["manza","万座温泉","群馬県"],["shirahone","白骨温泉","長野県"],["nozawa","野沢温泉","長野県"],["totsukawa","十津川温泉郷","奈良県"],["toyako","洞爺湖温泉","北海道"],["jozankei","定山渓温泉","北海道"],["sounkyo","層雲峡温泉","北海道"],["hanamaki","花巻温泉郷","岩手県"],["iizaka","飯坂温泉","福島県"],["nasu","那須温泉郷","栃木県"],["kinugawa","鬼怒川温泉","栃木県"],["yugawara","湯河原温泉","神奈川県"],["shuzenji","修善寺温泉","静岡県"],["okuhida","奥飛騨温泉郷","岐阜県"],["matsunoyama","松之山温泉","新潟県"],["misasa","三朝温泉","鳥取県"],["kinosaki","城崎温泉","兵庫県"],["shirahama","白浜温泉","和歌山県"],["dogo","道後温泉","愛媛県"],["kurokawa","黒川温泉","熊本県"],["ibusuki","指宿温泉","鹿児島県"],["kirishima","霧島温泉郷","鹿児島県"],["ureshino","嬉野温泉","佐賀県"],["unzen","雲仙温泉","長崎県"],["jigoku","地獄温泉","熊本県"],["masutomi","増富温泉","山梨県"],["asahidake","旭岳温泉","北海道"],["tokachidake","十勝岳温泉","北海道"],["niseko","ニセコ温泉郷","北海道"],["shikotsu","支笏湖温泉","北海道"],["sukayu","酸ヶ湯温泉","青森県"],["yachi","谷地温泉","青森県"],["furofushi","不老ふ死温泉","青森県"],["sukawa","須川高原温泉","岩手県"],["amihara","網張温泉","岩手県"],["namari","鉛温泉","岩手県"],["natsuse","夏瀬温泉","秋田県"],["tamagawa","玉川温泉","秋田県"],["hijiori","肘折温泉","山形県"],["ginzan","銀山温泉","山形県"],["namerikawa","滑川温泉","山形県"],["semi","瀬見温泉","山形県"],["naruko","鳴子温泉郷","宮城県"],["aone","青根温泉","宮城県"],["nakanosawa","中ノ沢温泉","福島県"],["hinoemata","檜枝岐温泉","福島県"],["takayu","高湯温泉","福島県"],["shima","四万温泉","群馬県"],["hoshi","法師温泉","群馬県"],["oigami","老神温泉","群馬県"],["shiriaki","尻焼温泉","群馬県"],["okukinu","奥鬼怒温泉郷","栃木県"],["nakabusa","中房温泉","長野県"],["shibu","渋温泉","長野県"],["bessho","別所温泉","長野県"],["seki","関温泉","新潟県"],["sakihana","咲花温泉","新潟県"],["yamashiro","山代温泉","石川県"],["yamanaka","山中温泉","石川県"],["wakura","和倉温泉","石川県"],["unazuki","宇奈月温泉","富山県"],["awara","あわら温泉","福井県"],["yunomi","湯の峰温泉","和歌山県"],["kawayu","川湯温泉","和歌山県"],["ryujin","龍神温泉","和歌山県"],["yunotsu","温泉津温泉","島根県"],["nagato-yumoto","長門湯本温泉","山口県"],["yuda","湯田温泉","山口県"],["iya","祖谷温泉","徳島県"],["okudogo","奥道後温泉","愛媛県"],["konpira","こんぴら温泉","香川県"],["hirayama","平山温泉","熊本県"],["yamaga","山鹿温泉","熊本県"],["yuhira","湯平温泉","大分県"],["sujiyu","筋湯温泉","大分県"],["hitoyoshi","人吉温泉","熊本県"],["myoken","妙見温泉","鹿児島県"],["fukiage","吹上温泉","鹿児島県"],["obama","小浜温泉","長崎県"],["takeo","武雄温泉","佐賀県"],["akiu","秋保温泉","宮城県"],["asamushi","浅虫温泉","青森県"],["kakeyu","鹿教湯温泉","長野県"],["sakunami","作並温泉","宮城県"],["shimobe","下部温泉","山梨県"],["tsukioka","月岡温泉","新潟県"],["yudanaka","湯田中温泉","長野県"],["dokusawa","毒沢鉱泉","長野県"]]/*/yz:yu*/;
var KEY='yumeguri1',$=function(i){return document.getElementById(i);};
function load(){try{var a=JSON.parse(localStorage.getItem(KEY)||'[]');return Array.isArray(a)?a:[];}catch(e){return [];}}
function save(a){try{localStorage.setItem(KEY,JSON.stringify(a));return true;}catch(e){return false;}}
/* 回数だけを数える。温泉地のページの場所も送らないよう、場所を湯めぐり帳に置きかえる */
function kazoe(n){if(window.gtag)gtag('event',n,{page_location:'https://yuzukan.net/yumeguri.html',page_title:'湯めぐり帳',page_referrer:''});}
function enc(a){var b=[],i;for(i=0;i<Math.ceil(YU.length/8);i++)b.push(0);YU.forEach(function(y,i){if(a.indexOf(y[0])>=0)b[i>>3]|=1<<(i&7);});
  return '1'+btoa(String.fromCharCode.apply(null,b)).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');}
function dec(t){if(!/^1[A-Za-z0-9_-]+$/.test(t))return [];try{var r=atob(t.slice(1).replace(/-/g,'+').replace(/_/g,'/'));
  return YU.filter(function(y,i){return y[1]&&(i>>3)<r.length&&(r.charCodeAt(i>>3)>>(i&7)&1);}).map(function(y){return y[0];});}catch(e){return [];}}

/* 温泉地のページ */
var box=document.querySelector('.yu-osu');
if(box){
  var me=box.getAttribute('data-yu'),b=box.querySelector('button'),t=box.querySelector('b'),m=box.querySelector('p span');
  var egaku=function(){var on=load().indexOf(me)>=0;box.classList.toggle('haitta',on);t.textContent=on?'この湯に入った':'この湯に入ったら';
    b.setAttribute('aria-label',on?'はんこを取り消す':'はんこを押す');
    m.innerHTML=on?'<a href="yumeguri.html">湯めぐり帳を見る</a>'+(document.getElementById('tsugi')?'<a href="#tsugi">つぎの一湯を見る</a>':'')+'丸をもう一度<wbr class="m">押すと、<wbr class="m">取り消せます。':'丸を押すと、<wbr class="m">はんこが<wbr class="m">湯めぐり帳に<wbr class="m">残ります。<wbr class="m">登録は<wbr class="m">いりません。';};
  b.addEventListener('click',function(){var a=load(),i=a.indexOf(me);if(i>=0)a.splice(i,1);else a.push(me);
    if(!save(a)){m.textContent='このブラウザでは、記録を残せませんでした。';return;}
    egaku();box.classList.remove('osu');if(i<0){void box.offsetWidth;box.classList.add('osu');kazoe('hanko_osu');}});
  box.hidden=false;egaku();window.addEventListener('pageshow',egaku);
}

/* 行ってみたい湯。記録はこのブラウザの中だけ */
var IKI='yumeguri_iki',ikis=function(){try{var a=JSON.parse(localStorage.getItem(IKI)||'[]');return Array.isArray(a)?a:[];}catch(e){return [];}};
var ies=[];
document.querySelectorAll('.yu-iki').forEach(function(ip){
  var iu=box.getAttribute('data-yu'),ib=ip.querySelector('button'),im=ip.querySelector('span');
  var ie=function(){var on=ikis().indexOf(iu)>=0;ib.textContent=on?'行ってみたい湯から外す':'行ってみたい湯に残す';ib.setAttribute('aria-pressed',on);
    im.innerHTML=on?'<a href="yumeguri.html">湯めぐり帳</a>に残しました。':'';};
  ib.addEventListener('click',function(){var a=ikis(),i=a.indexOf(iu);if(i>=0)a.splice(i,1);else a.unshift(iu);
    try{localStorage.setItem(IKI,JSON.stringify(a));}catch(e){im.textContent='このブラウザでは、記録を残せませんでした。';return;}
    ies.forEach(function(f){f();});if(i<0)kazoe('iki_nokosu');});
  ies.push(ie);ip.hidden=false;ie();window.addEventListener('pageshow',ie);
});

/* 温泉地のページの「この町から、1問」。正解した印は、温泉クイズの湯船と同じ所（このブラウザの中だけ） */
[].forEach.call(document.querySelectorAll('.tb-mon'),function(s){
  var q=JSON.parse(s.querySelector('.tb-mon-q').textContent),bs=[].slice.call(s.querySelectorAll('.kq-c button')),x=s.querySelector('.kq-ex');
  var siru=function(b,t){var m=document.createElement('small');m.textContent=t;b.appendChild(m);};
  bs.forEach(function(b,i){b.addEventListener('click',function(){var ok=i===q[1];
    bs.forEach(function(z){z.disabled=true;});bs[q[1]].classList.add('ok');siru(bs[q[1]],'正解');if(!ok)siru(b,'えらんだ答え');
    x.querySelector('b').textContent=ok?'正解です。':'ざんねん。';x.hidden=false;
    if(ok)try{var h=5381,c=Array.from(q[0]);for(var n=0;n<c.length;n++)h=(h*33^c[n].codePointAt(0))>>>0;h=h.toString(36);var m=JSON.parse(localStorage.getItem('quiz_seikai')||'[]');if(Array.isArray(m)&&m.indexOf(h)<0){m.push(h);localStorage.setItem('quiz_seikai',JSON.stringify(m));
      /* クイズの湯船に湯がたまったことを、その場で知らせる */
      var p=document.createElement('span');p.className='kq-tama';p.textContent='クイズのページの湯船に、湯がたまりました。いま'+m.length+'問ぶんです。';x.insertBefore(p,x.querySelector('a'));}}catch(e){}
    if(window.gtag)gtag('event','quiz_answer',{correct:ok?1:0,quiz_count:1});});});
});

/* 温泉地のページは長いので、下へ進んだあと上へ戻し始めたら、右下に「行き方と宿」を出す（一覧の「えらび直す」と同じ動き。読んでいる文にかぶらない） */
(function(){var i=document.getElementById('iki'),k=document.querySelector('.tb-kibun');if(!i||!k||!window.IntersectionObserver)return;
  /* 止まって読みはじめたら、4秒で引っこむ */
  var a=document.createElement('a'),mie=false,agari=false,y0=scrollY,tm=0,e=function(){a.hidden=mie||!agari||k.getBoundingClientRect().bottom>0;};
  a.className='yz-ue';a.href='#iki';a.textContent='行き方と宿';a.hidden=true;document.body.appendChild(a);
  addEventListener('scroll',function(){var y=scrollY;if(Math.abs(y-y0)<12)return;agari=y<y0;y0=y;e();clearTimeout(tm);tm=setTimeout(function(){if(document.activeElement!==a){agari=false;e();}},4000);},{passive:true});
  new IntersectionObserver(function(x){mie=x[0].isIntersecting;e();}).observe(i);
  a.addEventListener('click',function(){if(window.gtag)gtag('event','ue_iki');});
})();

/* 湯めぐり帳 */
var cho=$('yuCho');
if(cho){
  /* 残した湯の小さな丸い絵。その土地の絵がある所は切り抜き、無い所は丸窓の景色（どちらがあるかは build が書く） */
  var maru=function(u){return '<img src="img/kei/s-onsen-'+u+'.svg" alt="" width="76" height="76">';};
  /* つぎの一湯。いちばん新しいはんこの町から、同じ泉質の湯と、まるでちがう湯を1つずつ。もう入った町は出さない（2026-12-29） */
  var tb=0,tsugi=function(a){var T=window.__yut||{},B=$('yuTsugi'),yo=function(u){return YU.filter(function(y){return y[1]&&y[0]===u;})[0];},
      moto=a.filter(function(u){var t=T[u];return t&&yo(u)&&[t[0],t[2]].some(function(v){return v&&a.indexOf(v)<0;});}).reverse();
    if(!B)return;B.hidden=!moto.length;if(!moto.length)return;
    var u=moto[tb%moto.length],t=T[u],H=T._h;$('yuTsugiT').innerHTML='<span>'+yo(u)[1]+'に</span><span>入ったあなたへ。</span>';
    $('yuTsugiL').innerHTML=[[t[0],t[1]],[t[2],t[3]]].filter(function(v){return v[0]&&yo(v[0])&&a.indexOf(v[0])<0;}).map(function(v){var y=yo(v[0]);
      return '<li><small class="yu-naze"><span>'+v[1].join('</span><span>')+'</span></small><a href="onsen-'+y[0]+'.html">'+maru(y[0])+'<span class="na">'+y[1]+'</span><small>'+y[2]+'</small>'+(H[y[0]]?'<em>'+H[y[0]]+'</em>':'')+'</a></li>';}).join('');
    $('yuTsugiB').hidden=moto.length<2;if(moto.length>1)$('yuTsugiB').textContent=yo(moto[(tb+1)%moto.length])[1]+'からも選ぶ';};
  if($('yuTsugiB'))$('yuTsugiB').onclick=function(){tb++;tsugi(load());kazoe('tsugi_kaeru');};
  var chomen=function(){var a=load(),l=YU.filter(function(y){return y[1]&&a.indexOf(y[0])>=0;});
    cho.innerHTML=l.map(function(y){return '<li><a href="onsen-'+y[0]+'.html"><span class="yu-han" aria-hidden="true"><i></i></span>'+y[1]+'<small>'+y[2]+'</small></a></li>';}).join('');
    if(l.length)for(var s=l.length;s<3||s%3;s++)cho.insertAdjacentHTML('beforeend','<li class="yu-kara" aria-hidden="true"><span class="yu-han"></span></li>');
    if(!l.length)cho.innerHTML='<li class="yu-mihon"><span class="yu-han" aria-hidden="true"><i></i></span>はんこの見本</li>'+'<li class="yu-kara" aria-hidden="true"><span class="yu-han"></span></li>'.repeat(2);
    cho.hidden=false;$('yuKara').hidden=!!l.length;$('yuUtsushi').hidden=!l.length&&!ikis().length;
    $('yuKazu').textContent=l.length;$('yuAto').textContent=l.length%3?'あと'+(3-l.length%3)+'つで、はんこが1列そろいます。':'はんこが、きれいに'+l.length/3+'列そろいました。';$('yuSu').hidden=!l.length;$('yuChiho').hidden=$('yuChihoH').hidden=false;
    [].forEach.call(document.querySelectorAll('#yuChiho li'),function(li){var p=li.getAttribute('data-p').split(' ');li.querySelector('b').textContent=l.filter(function(y){return p.indexOf(y[2])>=0;}).length;li.querySelector('s').hidden=!l.length;});
    tsugi(a);
    var k=ikis(),w=k.map(function(x){return YU.filter(function(y){return y[1]&&y[0]===x;})[0];}).filter(Boolean),hai=load(),mata=w.filter(function(y){return hai.indexOf(y[0])>=0;});
    /* もう入った湯は、消さずに「また行きたい湯」として下に分ける（2026-12-29） */
    w=w.filter(function(y){return hai.indexOf(y[0])<0;});var saku=w.length;w=w.concat(mata);
    var H=window.__yuh||{},M=window.__yuj||{};$('yuIki').innerHTML=w.map(function(y,wi){return (wi===saku?'<li class="yu-mata">また行きたい湯</li>':'')+'<li><a href="onsen-'+y[0]+'.html">'+maru(y[0])+'<span class="na">'+y[1]+'</span><small>'+y[2]+'</small>'+(H[y[0]]?'<em><span>'+H[y[0]].join('</span><span>')+'</span></em>':'')+(M[y[0]]?'<em class="yu-michi"><span>'+M[y[0]].join('</span><span>')+'</span>'+(/駅まで、?$/.test(M[y[0]][0])&&/^[^、]{0,8}駅から/.test(((window.__yuk||{})[y[0]]||[])[2]||'')?'<br><span>'+window.__yuk[y[0]][2].replace(/<wbr>/g,'')+'</span>':'')+'</em>':(window.__yuk||{})[y[0]]?'<em class="yu-michi"><span>'+window.__yuk[y[0]][2].replace(/、(?=<?w?b?r?>?駅から)/,'、<br>').replace(/([一-龥ァ-ヴー]+駅へ)/g,'<span class="nwx">$1</span>').replace(/(\d+〜\d+分)/g,'<span class="nwx">$1</span>')+'</span></em>':'')+'</a></li>';}).join('');
    /* 残した湯が2つ以上あれば、新しい2つを並べる。どちらが上かは決めない */
    var K=window.__yuk||{},D=$('yuDocchi'),p2=w.slice(0,2),
      /* 行き方は、上の一覧と同じ文を出す。出発する所がちがう2つは、くらべられないので、どちらも近くの駅や空港からの文だけにする（2026-12-29） */
      deru=function(y){return M[y[0]]?M[y[0]][0].split('から')[0]:'';},onajiD=p2.length>1&&deru(p2[0])&&deru(p2[0])===deru(p2[1]),
      sp=function(a){return a.map(function(x){return '<span>'+x+'</span>';}).join('');};
    if(D){D.hidden=p2.length<2;if(p2.length>1){var fuyu=/^(12|1|2)$/.test(new Date().getMonth()+1);
      /* 冬は、春や夏の話どうしでなく、冬の夜でくらべる */
      var yoru=function(u){var v=K[u];return !v?['','']:fuyu&&v[3]&&v[5]&&v[5].length?[v[5],'']:[v[1],v[3]];};/* 「大分駅から豊後竹田駅へ60分、駅からバス30分」は、最後に乗る駅からの分だけにする（もう片方と、くらべ方をそろえる） */
      var saigo=function(h){var m=h.replace(/<wbr[^>]*>/g,'').match(/^(?:.*から)?([^、から<>]+駅)(?:まで|へ).*?、駅から(.+)$/);return m?m[1]+'から、<wbr>'+m[2]:h;};
      var gyo=function(t,f){var v=p2.map(function(y){return f(y[0]);});return v[0]&&v[1]?'<dt>'+t+'</dt><dd class="f"><p>'+v[0]+'</p><p>'+v[1]+'</p></dd>':'';};
      $('yuDocchiT').innerHTML='<p class="yu-wake"><span>新しく残した2つを、</span><span>ならべました。</span></p><div class="f">'+p2.map(function(y){return '<p>'+maru(y[0])+'<a href="onsen-'+y[0]+'.html">'+y[1]+'</a></p>';}).join('')+'</div><dl>'
        +gyo('場所',function(u){return K[u]?K[u][4]:'';})+gyo(onajiD?'行き方':'行き方の例',function(u){return (onajiD&&M[u]?sp(M[u].map(function(x){return x.replace('から','から<wbr>').replace(/([^>]{6,})駅まで/,'$1<wbr>駅まで');}))+'<span class="tsugi">':'<span class="tsugi">')+(K[u]?(onajiD&&M[u]?K[u][2]:saigo(K[u][2])):'')+'</span>';})+gyo('湯の種類',function(u){return K[u]?K[u][0].length>4?sp([K[u][0][0]+'、',K[u][0][1]+'など、',K[u][0].length+'種類']):sp(K[u][0].map(function(x,i,a){return x+(i<a.length-1?'、':'');})):'';})+(function(){var la=p2.map(function(y){return yoru(y[0])[1]||'日が暮れたら';}),onaji2=la[0]===la[1];return gyo(onaji2?la[0]:'そのあとは',function(u){return K[u]?(onaji2?'':'<small class="toki">'+(yoru(u)[1]||'日が暮れたら')+'</small>')+sp(yoru(u)[0]):'';});})()+'<dt>宿</dt><dd class="f">'+p2.map(function(y){return '<p><a class="yado" href="onsen-'+y[0]+'.html#yado">'+y[1].replace(/(温泉郷|温泉|鉱泉)$/,'')+'の宿</a></p>';}).join('')+'</dd></dl>';$('yuDocchiT').querySelectorAll('dd p').forEach(function(p){if(!p.querySelector('a'))p.innerHTML=p.innerHTML.replace(/\d+〜\d+[^\d<、]/g,'<i class="jk" style="font-style:normal;white-space:nowrap">$&</i>');});}}
    $('yuIkiKara').hidden=!!w.length;$('yuIki').hidden=!w.length;
    /* 泉質めぐり。その温泉地にある泉質の丸に、湯が満ちる（行ってみたい湯は少し、入った湯はたっぷり）。まだの泉質から、日替わりで1か所をすすめる */
    var S=window.__yus||{},T=$('yuSenT');if(T){var li=document.querySelectorAll('#yuSen li'),ha={},ik={};
      a.forEach(function(u){(S[u]||'').split('').forEach(function(i){ha[i]=(ha[i]||0)+1;});});k.forEach(function(u){(S[u]||'').split('').forEach(function(i){ik[i]=1;});});
      var nh=0,na=[];[].forEach.call(li,function(e,i){e.className=ha[i]?'haitta h'+Math.min(ha[i],3):ik[i]?'iki':'';var sm=e.querySelector('small');sm.dataset.z=sm.dataset.z||sm.textContent;sm.textContent=ha[i]?ha[i]>2?'いっぱい':ha[i]+'／3か所':ik[i]?'残した湯':Object.keys(ha).length||Object.keys(ik).length?'\u00a0':sm.dataset.z;/* 入った数・残した湯・ぜんぶの数を、1つの画面にまぜない */if(ha[i])nh++;else if(!ik[i])na.push(i);});
      var bun=nh?['入った温泉地には、','9つのうち'+nh+'つの泉質が','ありました。','同じ泉質の湯に','3か所入ると、','丸がいっぱいになります。'].concat(Object.keys(ik).some(function(i){return !ha[i];})?['色のうすい丸は、','行ってみたい湯です。']:[]):k.length?['色のついた丸は、','行ってみたい湯の泉質です。','旅から帰って','はんこを押すと、','色がふえます。']:['ゆずかんの温泉地には、','9つの泉質があります。','湯を残すと、','その泉質の丸に','湯が満ちていきます。'];
      T.textContent='';bun.forEach(function(x){var s=document.createElement('span');s.textContent=x;T.appendChild(s);});
      if((nh||k.length)&&na.length){var d=Math.floor((Date.now()+32400000)/86400000),t=na[d%na.length],o=YU.filter(function(y){return y[1]&&(S[y[0]]||'').indexOf(t)>=0;}),y=o[d%o.length],s=document.createElement('span'),l=document.createElement('a');
        s.className='yu-mada';l.href='onsen-'+y[0]+'.html';l.textContent=y[1];T.appendChild(s);s.textContent='まだ空の丸もあります。';var sn=document.createElement('span');sn.style.display='inline-block';s.appendChild(sn);sn.textContent=li[t].querySelector('a').firstChild.nextSibling.textContent+(li[t].querySelector('wbr')?li[t].querySelector('wbr').nextSibling.textContent:'')+'なら、';s.appendChild(l);s.appendChild(document.createTextNode('へ。'));}}
    var g=new Date().getMonth(),ki=g<2||g>10?'winter':g<5?'spring':g<8?'summer':'autumn';
    [].forEach.call(document.querySelectorAll('.yu-hajime'),function(u){u.hidden=!!w.length||u.getAttribute('data-k')!==ki;});};
  [].forEach.call(document.querySelectorAll('.yu-hajime button'),function(b){b.addEventListener('click',function(){var a=ikis(),u=b.getAttribute('data-u');
    if(a.indexOf(u)<0)a.unshift(u);try{localStorage.setItem(IKI,JSON.stringify(a));}catch(e){return;}kazoe('iki_nokosu');chomen();$('yuIki').scrollIntoView({block:'center'});});});
  var modosu=function(){var t=window.__yu||(location.hash.match(/^#c=(.+)$/)||[])[1];window.__yu='';if(!t)return;
    history.replaceState(null,'',location.pathname);
    var q=t.split('.'),d=dec(q[0]),e=q[1]?dec(q[1]):[],a=load(),k=ikis(),n=d.filter(function(s){return a.indexOf(s)<0;}),w=e.filter(function(s){return k.indexOf(s)<0;}),msg=$('yuMsg'),tasu=$('yuTasu');
    var na=function(l){return YU.filter(function(y){return l.indexOf(y[0])>=0;}).map(function(y){return y[1];}).join('、');};
    $('yuModosu').hidden=false;tasu.hidden=true;
    if(!d.length&&!e.length){msg.textContent='このリンクからは戻せませんでした。リンクが途中で切れていないか、お確かめください。';return;}
    if(!n.length&&!w.length){msg.textContent='写しにあるものは、すべてこの帳面に入っています。';return;}
    msg.textContent='写しに、この帳面に無いものがあります。'+(n.length?'はんこは、'+na(n)+'。':'')+(w.length?'行ってみたい湯は、'+na(w)+'。':'');
    tasu.hidden=false;tasu.onclick=function(){tasu.hidden=true;try{localStorage.setItem(IKI,JSON.stringify(ikis().concat(w)));}catch(x){}
      if(!save(load().concat(n))){msg.textContent='このブラウザでは、記録を残せませんでした。';return;}
      msg.textContent='帳面に戻しました。';kazoe('yumeguri_modosu');chomen();};};
  $('yuCopy').addEventListener('click',function(){var u=location.origin+location.pathname+'#c='+enc(load())+(ikis().length?'.'+enc(ikis()):''),k=$('yuKekka'),r=$('yuUrl');
    var ok=function(){k.textContent='コピーしました。LINEの自分用トークやメモに貼って、とっておいてください。';};
    var ng=function(){r.hidden=false;r.value=u;r.focus();r.select();k.textContent='上のリンクを長押しでコピーして、メモなどに貼っておいてください。';};
    try{navigator.clipboard.writeText(u).then(ok,ng);}catch(e){ng();}});
  chomen();modosu();window.addEventListener('hashchange',modosu);window.addEventListener('pageshow',chomen);
}
/* 年末年始だけの一言。バスや共同浴場の時間が変わる所があるので、行き方の下に出す（12月26日〜1月4日。2026-12-29） */
try{(function(){var p=document.querySelector('.iki-src'),d=new Date(Date.now()+324e5),m=d.getUTCMonth()+1,n=d.getUTCDate();
  if(!p||!(m===12&&n>25||m===1&&n<5))return;
  var a=document.createElement('p');a.className='iki-nenmatsu';
  ['年末年始は、','バスの時刻や、','お湯の時間が','変わる所があります。','出かける日の朝に、','公式の案内を','見てくださいね。'].forEach(function(w){var x=document.createElement('span');x.textContent=w;x.style.display='inline-block';a.appendChild(x);});
  p.parentNode.insertBefore(a,p);
  /* 同じお願いを2回続けない。確かめた日だけ残す */
  [].forEach.call(p.querySelectorAll('.nwx'),function(x){x.remove();});})();}catch(e){}
})();
