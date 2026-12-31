/* 湯めぐり帳。記録はこのブラウザの中だけに残し、どの温泉地に押したかは送らない。データの行は yz.py build が書く */
(function(){
var YU=/*yz:yu*/[["kusatsu","草津温泉","群馬県"],["noboribetsu","登別温泉","北海道"],["yufuin","由布院温泉","大分県"],["hakone","箱根温泉","神奈川県"],["arima","有馬温泉","兵庫県"],["beppu","別府温泉","大分県"],["nyuto","乳頭温泉郷","秋田県"],["zao","蔵王温泉","山形県"],["nagayu","長湯温泉","大分県"],["ikaho","伊香保温泉","群馬県"],["atami","熱海温泉","静岡県"],["gero","下呂温泉","岐阜県"],["manza","万座温泉","群馬県"],["shirahone","白骨温泉","長野県"],["nozawa","野沢温泉","長野県"],["totsukawa","十津川温泉郷","奈良県"],["toyako","洞爺湖温泉","北海道"],["jozankei","定山渓温泉","北海道"],["sounkyo","層雲峡温泉","北海道"],["hanamaki","花巻温泉郷","岩手県"],["iizaka","飯坂温泉","福島県"],["nasu","那須温泉郷","栃木県"],["kinugawa","鬼怒川温泉","栃木県"],["yugawara","湯河原温泉","神奈川県"],["shuzenji","修善寺温泉","静岡県"],["okuhida","奥飛騨温泉郷","岐阜県"],["matsunoyama","松之山温泉","新潟県"],["misasa","三朝温泉","鳥取県"],["kinosaki","城崎温泉","兵庫県"],["shirahama","白浜温泉","和歌山県"],["dogo","道後温泉","愛媛県"],["kurokawa","黒川温泉","熊本県"],["ibusuki","指宿温泉","鹿児島県"],["kirishima","霧島温泉郷","鹿児島県"],["ureshino","嬉野温泉","佐賀県"],["unzen","雲仙温泉","長崎県"],["jigoku","地獄温泉","熊本県"],["masutomi","増富温泉","山梨県"],["asahidake","旭岳温泉","北海道"],["tokachidake","十勝岳温泉","北海道"],["niseko","ニセコ温泉郷","北海道"],["shikotsu","支笏湖温泉","北海道"],["sukayu","酸ヶ湯温泉","青森県"],["yachi","谷地温泉","青森県"],["furofushi","不老ふ死温泉","青森県"],["sukawa","須川高原温泉","岩手県"],["amihara","網張温泉","岩手県"],["namari","鉛温泉","岩手県"],["natsuse","夏瀬温泉","秋田県"],["tamagawa","玉川温泉","秋田県"],["hijiori","肘折温泉","山形県"],["ginzan","銀山温泉","山形県"],["namerikawa","滑川温泉","山形県"],["semi","瀬見温泉","山形県"],["naruko","鳴子温泉郷","宮城県"],["aone","青根温泉","宮城県"],["nakanosawa","中ノ沢温泉","福島県"],["hinoemata","檜枝岐温泉","福島県"],["takayu","高湯温泉","福島県"],["shima","四万温泉","群馬県"],["hoshi","法師温泉","群馬県"],["oigami","老神温泉","群馬県"],["shiriaki","尻焼温泉","群馬県"],["okukinu","奥鬼怒温泉郷","栃木県"],["nakabusa","中房温泉","長野県"],["shibu","渋温泉","長野県"],["bessho","別所温泉","長野県"],["seki","関温泉","新潟県"],["sakihana","咲花温泉","新潟県"],["yamashiro","山代温泉","石川県"],["yamanaka","山中温泉","石川県"],["wakura","和倉温泉","石川県"],["unazuki","宇奈月温泉","富山県"],["awara","あわら温泉","福井県"],["yunomi","湯の峰温泉","和歌山県"],["kawayu","川湯温泉","和歌山県"],["ryujin","龍神温泉","和歌山県"],["yunotsu","温泉津温泉","島根県"],["nagato-yumoto","長門湯本温泉","山口県"],["yuda","湯田温泉","山口県"],["iya","祖谷温泉","徳島県"],["okudogo","奥道後温泉","愛媛県"],["konpira","こんぴら温泉","香川県"],["hirayama","平山温泉","熊本県"],["yamaga","山鹿温泉","熊本県"],["yuhira","湯平温泉","大分県"],["sujiyu","筋湯温泉","大分県"],["hitoyoshi","人吉温泉","熊本県"],["myoken","妙見温泉","鹿児島県"],["fukiage","吹上温泉","鹿児島県"],["obama","小浜温泉","長崎県"],["takeo","武雄温泉","佐賀県"],["akiu","秋保温泉","宮城県"],["asamushi","浅虫温泉","青森県"],["kakeyu","鹿教湯温泉","長野県"],["sakunami","作並温泉","宮城県"],["shimobe","下部温泉","山梨県"],["tsukioka","月岡温泉","新潟県"],["yudanaka","湯田中温泉","長野県"],["dokusawa","毒沢鉱泉","長野県"]]/*/yz:yu*/;
var KEY='yumeguri1',$=function(i){return document.getElementById(i);};
function load(){try{var a=JSON.parse(localStorage.getItem(KEY)||'[]');return Array.isArray(a)?a:[];}catch(e){return [];}}
function save(a){try{localStorage.setItem(KEY,JSON.stringify(a));return true;}catch(e){return false;}}
/* 入った日。{町:'2027-01-03'}。このブラウザの中だけ */
function hi(){try{var a=JSON.parse(localStorage.getItem('yumeguri_hi')||'{}');return a&&typeof a==='object'&&!Array.isArray(a)?a:{};}catch(e){return {};}}
function hiKaku(u,d){var a=hi();if(d)a[u]=d;else delete a[u];try{localStorage.setItem('yumeguri_hi',JSON.stringify(a));}catch(e){}}
function kyou(){var d=new Date();return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);}
/* 写しのリンクに入れる、入った日。番号の順に3文字ずつ（2000年1月1日からの日数。書いていない所は 000） */
function encHi(a){var h=hi();return YU.filter(function(y){return a.indexOf(y[0])>=0;}).map(function(y){var d=h[y[0]]?Math.round((Date.parse(h[y[0]])-946684800000)/864e5):0;return ('000'+(d>0&&d<46656?d:0).toString(36)).slice(-3);}).join('');}
function decHi(d,t){var o={};t=t||'';if(!/^[0-9a-z]*$/.test(t||''))return o;d.forEach(function(u,i){var n=parseInt(t.substr(i*3,3),36);if(n>0)o[u]=new Date(946684800000+n*864e5).toISOString().slice(0,10);});return o;}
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
    m.innerHTML=on?'<a href="yumeguri.html#p='+me+'">湯めぐり帳を見る</a>'+(document.getElementById('tsugi')?'<a href="#tsugi">つぎの一湯を見る</a>':'')+'丸をもう一度<wbr class="m">押すと、<wbr class="m">取り消せます。':'丸を押すと、<wbr class="m">はんこが<wbr class="m">湯めぐり帳に<wbr class="m">残ります。<wbr class="m">登録は<wbr class="m">いりません。';};
  b.addEventListener('click',function(){var a=load(),i=a.indexOf(me);if(i>=0)a.splice(i,1);else a.push(me);
    if(!save(a)){m.textContent='このブラウザでは、記録を残せませんでした。';return;}
    hiKaku(me,i<0?kyou():'');egaku();box.classList.remove('osu');if(i<0){void box.offsetWidth;box.classList.add('osu');kazoe('hanko_osu');}});
  box.hidden=false;egaku();window.addEventListener('pageshow',egaku);
}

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
  var a=document.createElement('a'),mie=false,fm=false,agari=false,y0=scrollY,tm=0,ft=document.querySelector('footer'),e=function(){a.hidden=mie||fm||!agari||k.getBoundingClientRect().bottom>0;};
  a.className='yz-ue';a.href='#iki';a.textContent='行き方と宿';a.hidden=true;document.body.appendChild(a);
  addEventListener('scroll',function(){var y=scrollY;if(Math.abs(y-y0)<12)return;agari=y<y0;y0=y;e();clearTimeout(tm);tm=setTimeout(function(){if(document.activeElement!==a){agari=false;e();}},4000);},{passive:true});
  new IntersectionObserver(function(x){mie=x[0].isIntersecting;e();}).observe(i);
  /* いちばん下のフッターが見えている間は出さない（黒い地の上に白い札が残らないように） */
  if(ft)new IntersectionObserver(function(x){fm=x[0].isIntersecting;e();}).observe(ft);
  a.addEventListener('click',function(){if(window.gtag)gtag('event','ue_iki');});
})();

/* 湯めぐり帳 */
var cho=$('yuCho');
if(cho){
  var chomen=function(){var a=load(),l=YU.filter(function(y){return y[1]&&a.indexOf(y[0])>=0;});
    cho.innerHTML=l.map(function(y){return '<li><a href="onsen-'+y[0]+'.html" data-u="'+y[0]+'"><span class="yu-han" aria-hidden="true"><i></i></span>'+y[1]+'<small>'+y[2]+'</small></a></li>';}).join('');
    cho.hidden=$('yuUtsushi').hidden=!l.length;$('yuKara').hidden=!!l.length;
    $('yuKazu').textContent=l.length;$('yuSu').hidden=!l.length;};
  var kawatta=function(){window.dispatchEvent(new Event('yu-kawatta'));};window.yuCho={YU:YU,load:load,save:save,hi:hi,hiKaku:hiKaku,kazoe:kazoe,chomen:function(){chomen();}};
  var modosu=function(){var t=window.__yu||(location.hash.match(/^#c=(.+)$/)||[])[1];window.__yu='';if(!t)return;
    history.replaceState(null,'',location.pathname);
    /* 写しのまん中の部分は、前にあった「行ってみたい湯」。いまは読まない（2026-12-31 に外した。古い写しも、はんこと日付は戻る） */
    var q=t.split('.'),d=dec(q[0]),dh=decHi(d,q[2]),a=load(),n=d.filter(function(s){return a.indexOf(s)<0;}),msg=$('yuMsg'),tasu=$('yuTasu');
    var na=function(l){return YU.filter(function(y){return l.indexOf(y[0])>=0;}).map(function(y){return y[1];}).join('、');};
    $('yuModosu').hidden=false;tasu.hidden=true;
    if(!d.length){msg.textContent=q[1]&&dec(q[1]).length?'この写しには、はんこが入っていません。':'このリンクからは戻せませんでした。リンクが途中で切れていないか、お確かめください。';return;}
    if(!n.length){msg.textContent='写しにあるはんこは、すべてこの帳面に入っています。';return;}
    msg.textContent='写しに、この帳面に無いはんこがあります。'+na(n)+'。';
    tasu.hidden=false;tasu.onclick=function(){tasu.hidden=true;
      if(!save(load().concat(n))){msg.textContent='このブラウザでは、記録を残せませんでした。';return;}
      Object.keys(dh).forEach(function(s){if(!hi()[s])hiKaku(s,dh[s]);});msg.textContent='帳面に戻しました。';kazoe('yumeguri_modosu');chomen();kawatta();};};
  $('yuCopy').addEventListener('click',function(){var u=location.origin+location.pathname+'#c='+enc(load())+(Object.keys(hi()).length?'..'+encHi(load()):''),k=$('yuKekka'),r=$('yuUrl');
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
