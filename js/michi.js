/* 行き方の文を、選んだ出発地に合わせる（2026-12-29）。元の文は東京や博多からの時間しか無いので、ちがう出発地のときは
   「東京から◯◯駅まで」の行を出さず、最寄りの駅からの文にして、時間は乗りかえ案内で見てもらう。時間は作らない。
   h は「1行め<br>2行め」の文、d は出発地（空なら何もしない） */
window.yzMichi=function(h,d){
  var MOTO={'東京':'東京|新宿|上野|浅草|羽田|関東','名古屋':'名古屋','大阪':'新大阪|大阪','福岡':'博多|福岡','仙台':'仙台','札幌':'札幌'};
  if(!h||d==='東京')return h;
  /* 出発地を選んでいない人には、例だと分かるように（2026-12-29） */
  if(!MOTO[d])return /^(?:<[^>]*>)*(?:東京|新宿|上野|浅草|羽田|新大阪|博多|札幌)から/.test(h)?'たとえば、<wbr>'+h:h;
  var T=function(x){return x.replace(/<[^>]*>/g,'');},hajime=new RegExp('^(?:'+MOTO[d]+')'),L=h.split(/<br\s*\/?>/),a=T(L[0]);
  if(hajime.test(a))return h;
  if(L.length>1&&/^(?:東京|新宿|上野|浅草|羽田|新大阪|博多|札幌)から/.test(a)){
    var e=a.match(/[^、]+?(?:駅|空港)(?=まで)/g),x=e?e[e.length-1].replace(/^.*?から/,''):'',b=L[1],t=T(b);
    L.shift();
    if(x&&/^(?:駅|空港)/.test(t))L[0]=b.replace(/^(?:駅|空港)/,x);
    else if(x&&/^特急をおりたら|^特急で、そのまま|^新宿から/.test(t))L[0]='降りる駅は、<wbr>'+x;
    else if(x&&/^電車に乗りかえ/.test(t))L[0]=x+'で、<wbr>'+b;
    else if(x&&/^[^、から]+駅まで/.test(t))L[0]=x+'から、<wbr>'+b;
  }
  /* 関東からの1行しか無い2か所は、_tools/iki.json の「最寄りの駅から」の文にする */
  if(L.length===1&&/^東京から、高速バス/.test(a))L[0]='中之条駅から、<wbr>バスで<wbr>約40分';
  if(L.length===1&&/^関東からは/.test(a))L[0]='高山駅から平湯温泉まで、<wbr>バスで<wbr>約1時間';
  if(hajime.test(T(L[0])))return L.join('<br>');
  return L.join('<br>')+'<br><small class="michi-chu">'+d+'からの時間は、<wbr>乗りかえ案内で<wbr>確かめてくださいね。</small>';
};
/* 年末年始に、閉まる時間や休みを書いた夜の話を出さないための印 */
window.yzShogatsu=function(b){var t=new Date(),m=t.getMonth()+1,n=t.getDate();b=b.replace(/<[^>]*>/g,'');return(m===12&&n>27||m===1&&n<4)&&/時半?(?:まで|から)|休み/.test(b)&&!/泊まった|灯り|照らされ/.test(b);};
