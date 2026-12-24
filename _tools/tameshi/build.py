"""湯の色をためす見本を、白くなる理由の記事に入れる。もう一度走らせても同じ結果になる。"""
import base64, math, re, sys
ROOT, OUT = sys.argv[1], sys.argv[2]
INK = "#1c1008"

def rocks(lo, hi):
    o = ""
    for i in range(14):
        a = 2 * math.pi * i / 14 + 0.22
        x, y = 180 + 152 * math.cos(a), 178 + 70 * math.sin(a)
        if lo <= y < hi:
            rx, ry = 27 + 4 * math.sin(i * 2.3), 15 + 2 * math.cos(i * 1.7)
            o += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#d6ccbc" stroke="{INK}" stroke-width="2.5"/>'
    return o

peb = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*0.55:.1f}" fill="#ddd3c3" stroke="rgba(28,16,8,.4)" stroke-width="1.5"/>'
              for x, y, r in [(92, 172, 13), (128, 205, 11), (176, 218, 14), (232, 208, 12), (268, 178, 13), (236, 150, 10), (118, 150, 10), (70, 190, 8), (290, 196, 8)])
KAO = ["normal", "steam", "happy", "sad"]
kao = "".join(f'<image class="tm-kao{" on" if k == "normal" else ""}" data-kao="{k}" href="IMG:{k}" x="160" y="100" width="320" height="260" clip-path="url(#tmKubi)"/>' for k in KAO)
tsubu = "".join(f'<circle cx="{x}" cy="{y}" r="{rr}"/>' for x, y, rr in [(70, 176, 2.4), (88, 196, 1.8), (104, 214, 2.2), (132, 224, 1.7), (168, 228, 2.4), (206, 226, 1.8), (240, 218, 2.3), (272, 202, 1.8), (292, 182, 2.4), (282, 160, 1.7), (78, 158, 1.8), (254, 228, 1.6), (120, 200, 1.6), (296, 196, 1.6)])
SVG = f'''<svg class="tm-zu" viewBox="0 56 360 214" role="button" tabindex="0" aria-label="露天風呂に入る、ゆずかんくん。左右の矢印キーでゆらすと、湯が空気にふれます">
<defs><clipPath id="tmKubi"><path d="M160 100H480V306H455C400 352 240 352 185 306H160Z"/></clipPath><clipPath id="tmFuchi"><ellipse cx="180" cy="178" rx="132.5" ry="55.5"/></clipPath></defs>
{rocks(0, 178)}
<ellipse cx="180" cy="178" rx="134" ry="57" fill="#efe8dc" stroke="{INK}" stroke-width="2.5"/>
<g class="tm-soko">{peb}</g>
<ellipse class="tm-yu" cx="180" cy="178" rx="132.5" ry="55.5" fill="#a8d3e6" fill-opacity=".38"/>
<g class="tm-tsubu" clip-path="url(#tmFuchi)" opacity="0">{tsubu}</g>
<g clip-path="url(#tmFuchi)"><ellipse class="tm-wa" cx="262" cy="212" rx="0" ry="0" fill="none" stroke="#fff" stroke-width="2.5" opacity="0"/><ellipse class="tm-wa" cx="262" cy="212" rx="0" ry="0" fill="none" stroke="#fff" stroke-width="2" opacity="0"/></g>
<g class="tm-yure"><g class="tm-puka"><g transform="translate(-18.4 -13.7) scale(.62)">{kao}
<path d="M455 306C400 352 240 352 185 306" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/>
<path d="M455 306C400 352 240 352 185 306" fill="none" stroke="{INK}" stroke-width="2.5" stroke-opacity=".5" stroke-linecap="round"/>
<path d="M492 314C440 380 200 380 148 314" fill="none" stroke="#fff" stroke-width="4.5" stroke-opacity=".75" stroke-linecap="round"/></g></g></g>
<g class="tm-yaji" fill="none" stroke-linecap="round" stroke-linejoin="round"><g class="tm-yl"><path d="M74 186L64 196L74 206" stroke="#fff" stroke-width="8"/><path d="M74 186L64 196L74 206" stroke="{INK}" stroke-width="3.5"/></g><g class="tm-yr"><path d="M286 186L296 196L286 206" stroke="#fff" stroke-width="8"/><path d="M286 186L296 196L286 206" stroke="{INK}" stroke-width="3.5"/></g></g>
{rocks(178, 999)}
</svg>'''

def e(body):
    return f'<svg viewBox="0 0 52 52" aria-hidden="true" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round">{body}</svg>'
fern = '<path d="M26 51C26 38 27 22 30 6"/>' + "".join(f'<path fill="#5a4326" d="M{26+k*.5:.1f} {y}C{18-k} {y-9} {10} {y-8} {7+k} {y-12}C{14} {y-14} {22} {y-11} {26+k*.5:.1f} {y}Z"/><path fill="#5a4326" d="M{26.3+k*.5:.1f} {y-3}C{34+k} {y-13} {42} {y-12} {45-k} {y-16}C{38} {y-18} {31} {y-14} {26.3+k*.5:.1f} {y-3}Z"/>' for k, y in [(0, 47), (1, 37), (2, 27)])
E = {
 "s": e('<path fill="#e9d24f" d="M7 51L13 27L23 35L30 13L40 32L46 51Z"/><path stroke-width="1.4" stroke-opacity=".55" d="M23 35L26 51M30 13L33 37L40 32M33 37L36 51"/>'),
 "fe": e('<path fill="#9a5a3a" d="M6 51C4 41 9 31 19 29C25 20 38 22 41 31C48 35 49 46 46 51Z"/><path stroke-width="1.4" stroke-opacity=".55" d="M19 29C22 33 21 38 17 41M41 31C37 33 35 37 37 42"/>'),
 "pl": e(fern),
 "yo": e('<path fill="#b89466" d="M26 9C34 21 41 29 41 37A15 15 0 0 1 11 37C11 29 18 21 26 9Z"/><path stroke="#fff" stroke-width="2.4" stroke-opacity=".8" d="M18 37A8 8 0 0 0 24 45"/>'),
 "ke": e('<path fill="#8fd6ee" d="M26 7L41 27L26 51L11 27Z"/><path stroke-width="1.4" stroke-opacity=".55" d="M11 27H41M26 7L20 27L26 51M26 7L32 27L26 51"/>'),
 "doro": e('<path fill="#a39f93" d="M3 51C5 39 13 36 18 39C20 28 34 28 36 38C43 34 49 41 49 51Z"/><path stroke-width="1.6" stroke-opacity=".55" d="M16 46H17M27 42H28M38 46H39"/>'),
 "oke": e('<path fill="#dcc9a2" d="M8 26H44L40 51H12Z"/><ellipse cx="26" cy="26" rx="18" ry="4.5" fill="#a8d3e6"/><path stroke-width="1.8" d="M9.3 34H42.7M10.8 44H41.2"/>'),
}
def mono(k, na, attr):
    return f'<button type="button" class="tm-mono" {attr}><span class="tm-e">{E[k]}</span><span class="tm-na">{na}</span></button>'
TANA = "\n      ".join([
    mono("s", "硫黄", 'data-mono="s" aria-pressed="false"'),
    mono("fe", "鉄", 'data-mono="fe" aria-pressed="false"'),
    mono("pl", "<span>大昔の</span><span>植物</span>", 'data-mono="pl" aria-pressed="false"'),
    mono("yo", "よう素", 'data-mono="yo" aria-pressed="false"'),
    mono("ke", "<span>メタ</span><span>けい酸</span>", 'data-mono="ke" aria-pressed="false"'),
    mono("doro", "泥", 'data-mono="doro" aria-pressed="false"'),
    mono("oke", "<span>湯を</span><span>かえる</span>", 'id="tmModosu" style="grid-column:4"'),
])

CSS = '''/*tameshi*/
.tm{margin:8px auto 0;max-width:460px;}
.tm-butai{background:#f7f1e8;border-radius:20px;padding:20px 8px 4px;-webkit-user-select:none;user-select:none;}
.tm-tana{position:relative;z-index:2;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px 4px;align-items:start;margin:0 0 10px;background:linear-gradient(#1c1008,#1c1008) 0 52px/100% 3px no-repeat,linear-gradient(#1c1008,#1c1008) 0 166px/100% 3px no-repeat;border-radius:2px;}
.tm-mono{font:inherit;display:flex;flex-direction:column;align-items:center;padding:0;margin:0;border:0;background:none;color:#1c1008;cursor:pointer;-webkit-tap-highlight-color:transparent;min-width:0;}
.tm-e{display:block;width:52px;height:52px;position:relative;z-index:3;touch-action:none;cursor:grab;}
.tm-e svg{display:block;width:52px;height:52px;overflow:visible;transition:opacity .3s ease;pointer-events:none;}
.tm-mono[aria-pressed="true"] .tm-e svg{opacity:.16;}
.tm-mono.tsukami .tm-e{cursor:grabbing;z-index:5;}
.tm-na{display:block;margin-top:12px;height:42px;font-size:15px;font-weight:700;line-height:1.4;text-align:center;white-space:nowrap;}
.tm-na span{display:block;}
.tm-mono:focus-visible{outline:2px solid #1c1008;outline-offset:2px;border-radius:8px;}
.tm-zu{display:block;position:relative;z-index:1;width:100%;margin:0 auto;touch-action:pan-y;cursor:grab;outline:none;-webkit-tap-highlight-color:transparent;}
.tm-zu:focus-visible{outline:2px solid #1c1008;outline-offset:2px;border-radius:16px;}
.tm-zu image{pointer-events:none;}
.tm-yu,.tm-soko{transition:fill .5s ease,fill-opacity .5s ease,opacity .5s ease;}
.tm-tsubu{transition:opacity .5s ease;}
.tm.te .tm-yu,.tm.te .tm-soko,.tm.te .tm-tsubu{transition:none;}
.tm-kao{opacity:0;}.tm-kao.on{opacity:1;}
.tm-puka{animation:tmPuka 3.4s ease-in-out infinite alternate;}
@keyframes tmPuka{from{transform:translateY(0);}to{transform:translateY(2.4px);}}
.tm-tsubu circle{animation:tmYura 4.6s ease-in-out infinite alternate;}
.tm-tsubu circle:nth-child(3n){animation-duration:5.8s;animation-delay:-2s;}
.tm-tsubu circle:nth-child(3n+1){animation-duration:3.9s;animation-delay:-1s;}
@keyframes tmYura{from{transform:translate(0,0);}to{transform:translate(6px,-2.5px);}}
.tm-yaji{opacity:0;transition:opacity .3s ease;pointer-events:none;}
.tm.yureru .tm-yaji{opacity:1;}
.tm-yl{animation:tmYl .8s ease-in-out infinite alternate;}
.tm-yr{animation:tmYr .8s ease-in-out infinite alternate;}
@keyframes tmYl{to{transform:translateX(-7px);}}
@keyframes tmYr{to{transform:translateX(7px);}}
.tm-seina{font-size:15px;font-weight:700;line-height:1.4;text-align:center;margin:2px 0 4px;color:#1c1008;}
.tm-tsumami{--t:.5;position:relative;margin:0 auto 14px;max-width:340px;touch-action:pan-y;cursor:grab;outline:none;-webkit-tap-highlight-color:transparent;}
.tm-tsumami:focus-visible{outline:2px solid #1c1008;outline-offset:4px;border-radius:12px;}
.tm-memori{position:relative;height:24px;}
.tm-memori span{position:absolute;top:0;transform:translateX(-50%);font-size:15px;font-weight:700;line-height:1.4;white-space:nowrap;color:#1c1008;}
.tm-memori span:nth-child(1){left:38px;}.tm-memori span:nth-child(2){left:50%;}.tm-memori span:nth-child(3){left:calc(100% - 38px);}
.tm-michi{position:relative;height:40px;margin:0 38px;}
.tm-michi::before{content:"";position:absolute;left:0;right:0;top:18px;height:4px;border-radius:2px;background:#1c1008;}
.tm-michi i{position:absolute;top:11px;width:4px;height:18px;margin-left:-2px;border-radius:2px;background:#1c1008;}
.tm-michi i:nth-child(1){left:0;}.tm-michi i:nth-child(2){left:50%;}.tm-michi i:nth-child(3){left:100%;}
.tm-koma{position:absolute;top:2px;left:calc(var(--t)*100%);width:36px;height:36px;margin-left:-18px;box-sizing:border-box;border-radius:50%;background:#c9a877;border:2.2px solid #1c1008;transition:left .28s ease;}
.tm-koma::after{content:"";position:absolute;left:9px;right:9px;top:14px;height:4px;border-radius:2px;background:rgba(28,16,8,.45);}
.tm-tsumami.te .tm-koma{transition:none;}
.tm-nw,.tm-kekka a{white-space:nowrap;}
.tm-bun{display:inline-block;}
.tm-kekka{margin:14px 0 0;padding:20px 22px;background:#fff;border:1.5px solid #1c1008;border-radius:16px;min-height:176px;}
.tm-kekka h3{font-size:20px;font-weight:700;line-height:1.6;margin:0 0 8px;color:#1c1008;}
.tm-kekka p{font-size:17px;line-height:1.9;margin:0;color:#1c1008;}
.tm-kekka .tm-hon{margin-top:12px;}
.tm-kekka a{color:#1c1008;text-decoration:underline;text-underline-offset:4px;text-decoration-color:rgba(28,16,8,.45);}
@media(prefers-reduced-motion:reduce){.tm-yu,.tm-soko,.tm-tsubu,.tm-e svg{transition:none;}.tm-puka,.tm-tsubu circle,.tm-yl,.tm-yr{animation:none;}.tm-koma{transition:none;}}
/*/tameshi*/'''

HTML = f'''<!--tameshi-->
<section class="art-section" id="tameshi">
  <h2 class="art-h2">湯の色を、ためしてみる</h2>
  <p class="art-p">まっさらな湯に、ゆずかんくんが入っています。たなのものを湯に入れて、ゆずかんくんを左右に<span class="tm-nw">ゆらしてみてください。</span></p>
  <div class="tm" id="tm">
    <div class="tm-butai">
      <div class="tm-tana" role="group" aria-label="湯に入れるもの">
      {TANA}
      </div>
      {SVG}
      <p class="tm-seina">湯の性質</p>
      <div class="tm-tsumami" id="tmSei" role="slider" tabindex="0" aria-label="湯の性質" aria-valuemin="0" aria-valuemax="2" aria-valuenow="1" aria-valuetext="そのまま">
        <div class="tm-memori"><span>酸性</span><span>そのまま</span><span>アルカリ性</span></div>
        <div class="tm-michi"><i></i><i></i><i></i><b class="tm-koma"></b></div>
      </div>
    </div>
    <div class="tm-kekka" aria-live="polite"><h3 id="tmT"></h3><p id="tmP"></p><p class="tm-hon" id="tmH"></p></div>
  </div>
  <p class="art-note">図はイメージです。色の説明は、日本温泉協会「温泉の色」をもとにしています。実際の色は、源泉や浴槽によって違います。画面の中だけの実験です。家で何かを混ぜて、<span class="tm-nw">まねをしないでください。</span></p>
</section>
<!--/tameshi-->'''

JS = r'''<!--tameshi-js--><script>
/* 湯の色をためす。色の説明は、日本温泉協会「温泉の色」に書いてあることだけを使う。書いていない組み合わせは「まだ分かりません」と出す */
(function(){
  var el=document.getElementById('tm');if(!el)return;
  var zu=el.querySelector('.tm-zu'),yu=el.querySelector('.tm-yu'),soko=el.querySelector('.tm-soko'),tsubu=el.querySelector('.tm-tsubu'),yure=el.querySelector('.tm-yure'),wa=el.querySelectorAll('.tm-wa');
  var tsu=document.getElementById('tmSei'),oke=document.getElementById('tmModosu');
  var T=document.getElementById('tmT'),P=document.getElementById('tmP'),H=document.getElementById('tmH');
  var mono='',sei=1,kuki=false,susumi=0,off=0,raf=0,raf2=0,timer=0,hidari=false,owari=0,waT=0;
  var shizuka=window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches;
  /* 色, こさ, 底の石の見え方, 粒の色 */
  var IRO={toumei:['#a8d3e6',.38,1,''],shiro:['#f1f4f0',.86,0,'#d3d7d0'],shiroKoi:['#f6f7f3',.97,0,'#d3d7d0'],aka:['#ab5229',.93,0,'#7f3a1b'],midori:['#b7d9a4',.5,1,''],kimidori:['#cfe08a',.66,.5,''],kuro:['#3b2616',.93,.1,''],usucha:['#c9a877',.6,.8,''],ao:['#57b9de',.58,1,''],hai:['#cdcbc2',.96,0,'#a7a498']};
  var YURASU='ゆずかんくんを左右にゆらして、空気にふれさせてみましょう。';
  function nw(t){return t.length>9?t.slice(0,-8)+'<span class="tm-nw">'+t.slice(-8)+'</span>':t;}
  function a(t,u){return '<a data-u="'+u+'">'+t+'</a>';}
  function moto(k){
    if(mono==='s'){
      if(sei===2)return ['kimidori','happy','黄緑色の湯です','中性からアルカリ性の硫黄の湯は、黄緑色になる場合があるようです。','本物の湯: 弱アルカリ性の'+a('月岡温泉','../onsen-tsukioka.html')];
      if(!k)return ['toumei','normal','まだ、すきとおっています','わき出したときは透明でも、あとから色がつく湯があります。'+YURASU,''];
      if(sei===0)return ['shiroKoi','happy','白く、にごりました','酸性が強く、硫黄の成分がこいほど、にごりが出やすいようです。','本物の湯: '+a('草津温泉','../onsen-kusatsu.html')+'、'+a('万座温泉','../onsen-manza.html')+'、'+a('酸ヶ湯温泉','../onsen-sukayu.html')];
      return ['shiro','happy','白く、にごりました','硫黄の成分が空気にふれて変わり、細かい粒になって湯に浮かぶため、と考えられています。','本物の湯: '+a('白骨温泉','../onsen-shirahone.html')];
    }
    if(mono==='fe'){
      if(sei===0)return k?['midori','normal','赤くなりません','酸性が強いと、鉄の赤い粒はできないそうです。','']:['midori','happy','うすい緑色です','酸性で鉄をふくむ湯は、すきとおった、うすい緑色をしているようです。'+YURASU,''];
      if(!k)return ['toumei','normal','まだ、すきとおっています','鉄をふくむ湯は、わき出したときは無色透明に近いそうです。'+YURASU,''];
      return ['aka','happy','赤茶色に、変わりました','鉄の成分が空気にふれて変わり、赤褐色の細かい粒ができます。','本物の湯: '+a('有馬温泉','../onsen-arima.html')+'の金泉'];
    }
    if(mono==='pl')return ['kuro','happy','はじめから、茶色や黒です','大昔のシダや海藻が、地中で分解されてできた成分です。こいと黒く、うすいと茶色に見えるといわれています。','本物の湯: 東京の黒い湯。'+a('温泉と銭湯の違い','onsen-sento-chigai.html')+'<span class="tm-nw">で紹介しています。</span>'];
    if(mono==='yo')return k?['usucha','happy','うす茶色に、変わりました','よう素の成分が酸化すると、うす茶色に見えるそうです。','本物の湯: 千葉県の茂原地区の温泉。<span class="tm-nw">読みもの: '+a('含よう素泉とは','ganyouso-sen.html')+'</span>']:['toumei','normal','色は、まだ変わりません',YURASU,''];
    if(mono==='ke')return ['ao','happy','すんだ青色です','メタけい酸が多い、高温の温泉で見られる色です。光の反射などで、色あいが変わるようです。','本物の湯: '+a('別府温泉','../onsen-beppu.html')+'の一部'];
    if(mono==='doro')return ['hai','happy','灰色がかった白です','泥や粘土をふくむ湯は、乳白色から灰白色に見えます。','本物の湯: 熊本県の'+a('地獄温泉','../onsen-jigoku.html')];
    return ['toumei','normal','まっさらな湯です','たなのものを、湯に入れましょう。押すか、指でつまんで運べます。',''];
  }
  function kekka(k){
    if(!mono&&sei===0)return ['toumei','normal','湯が、酸性になりました','すっぱい性質の湯です。草津温泉の湯が、酸性です。たなのものも、入れてみましょう。',''];
    if(!mono&&sei===2)return ['toumei','normal','湯が、アルカリ性になりました','酸性の反対の性質です。たなのものも、入れてみましょう。',''];
    return moto(k);
  }
  /* 出典に説明がある組み合わせだけ、つまみが止まる */
  function yoi(i){return i===1||!mono||mono==='s'||(mono==='fe'&&i===0);}
  var SEI=['酸性','そのまま','アルカリ性'];
  function koma(i){tsu.style.setProperty('--t',i/2);tsu.setAttribute('aria-valuenow',i);tsu.setAttribute('aria-valuetext',SEI[i]);}
  function setSei(i){
    if(i===sei){koma(sei);return;}
    if(!yoi(i)){
      clearTimeout(timer);koma(i);kao('sad');T.textContent='まだ、分かりません';P.innerHTML=bun(SEI[i]+'にしたときの色は、出典に書かれていません。つまみを、もとにもどします。');H.innerHTML='';
      setTimeout(function(){koma(sei);},shizuka?0:520);timer=setTimeout(draw,2800);return;
    }
    sei=i;kuki=false;susumi=0;draw();
  }
  function kawaru(){var p=kekka(false),q=kekka(true);return p[0]!==q[0]||p[2]!==q[2];}
  function kao(n){el.querySelectorAll('.tm-kao').forEach(function(x){x.classList.toggle('on',x.getAttribute('data-kao')===n);});}
  function hex(h){return [parseInt(h.substr(1,2),16),parseInt(h.substr(3,2),16),parseInt(h.substr(5,2),16)];}
  /* ゆらした分だけ、色を少しずつ変える */
  function aida(t){
    var A=IRO[kekka(false)[0]],B=IRO[kekka(true)[0]],p=hex(A[0]),q=hex(B[0]),e=t*t*(3-2*t);
    yu.setAttribute('fill','rgb('+[0,1,2].map(function(i){return Math.round(p[i]+(q[i]-p[i])*e);}).join(',')+')');
    yu.setAttribute('fill-opacity',A[1]+(B[1]-A[1])*e);soko.style.opacity=A[2]+(B[2]-A[2])*e;
    if(B[3]){tsubu.setAttribute('fill',B[3]);tsubu.setAttribute('opacity',e);}
  }
  function pochan(x,y){
    if(shizuka)return;var t0=0;cancelAnimationFrame(raf);
    for(var i=0;i<wa.length;i++){wa[i].setAttribute('cx',x);wa[i].setAttribute('cy',y);}
    function f(ts){
      if(!t0)t0=ts;var t=(ts-t0)/1000;
      for(var i=0;i<wa.length;i++){var v=(t-i*.2)/.85,ok=v>0&&v<1;wa[i].setAttribute('opacity',ok?.95*(1-v):0);if(ok){wa[i].setAttribute('rx',6+30*v);wa[i].setAttribute('ry',1.5+7*v);}}
      if(t<1.2)raf=requestAnimationFrame(f);
    }
    raf=requestAnimationFrame(f);
  }
  function bun(t){return t.split('。').filter(Boolean).map(function(x){return '<span class="tm-bun">'+nw(x+'。')+'</span>';}).join('');}
  function kaku(k){T.textContent=k[2];P.innerHTML=bun(k[3]);H.innerHTML=k[4];H.querySelectorAll('a').forEach(function(x){x.href=x.getAttribute('data-u');});kao(k[1]);}
  function draw(){
    var k=kekka(kuki),c=IRO[k[0]];clearTimeout(timer);
    el.querySelectorAll('[data-mono]').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.mono===mono?'true':'false');});
    koma(sei);
    el.classList.remove('te');
    yu.setAttribute('fill',c[0]);yu.setAttribute('fill-opacity',c[1]);soko.style.opacity=c[2];
    tsubu.setAttribute('opacity',c[3]?1:0);if(c[3])tsubu.setAttribute('fill',c[3]);
    kaku(k);el.classList.toggle('yureru',!!mono&&!kuki&&kawaru());
  }
  /* 湯の中の、しぶきを上げる場所（図の中の位置）を、画面の位置になおす */
  function gamen(x,y){var r=zu.getBoundingClientRect();return [r.left+x/360*r.width,r.top+(y-56)/214*r.height];}
  function ireru(b,dx,dy,pt){
    var ic=b.querySelector('.tm-e'),r=zu.getBoundingClientRect();
    ic.style.transform='';var q=ic.getBoundingClientRect(),bx=q.left+q.width/2,by=q.top+q.height/2;
    var sx=pt?Math.max(78,Math.min(282,(pt.x-r.left)/r.width*360)):((hidari=!hidari)?92:268),sy=Math.abs(sx-180)<82?224:206,g=gamen(sx,sy),tx=g[0]-bx,ty=g[1]-by;
    function owaru(){
      ic.style.transform='';
      mono=b.dataset.mono;if(!yoi(sei))sei=1;
      kuki=false;susumi=0;pochan(sx,sy);draw();
    }
    if(shizuka||!ic.animate){owaru();return;}
    b.classList.add('tsukami');
    var kf=pt?[{transform:'translate('+dx+'px,'+dy+'px) scale(1.12)'},{transform:'translate('+tx+'px,'+ty+'px) scale(.4)'}]:[{transform:'translate(0,0) scale(1)'},{transform:'translate('+tx*.5+'px,'+(Math.min(0,ty)-46)+'px) scale(1.15)',offset:.45},{transform:'translate('+tx+'px,'+ty+'px) scale(.4)'}];
    var an=ic.animate(kf,{duration:pt?220:520,easing:pt?'ease-in':'cubic-bezier(.4,0,.7,1)'});
    an.onfinish=function(){b.classList.remove('tsukami');owaru();};
  }
  function dasu(b){mono='';kuki=false;susumi=0;draw();}
  function naka(x,y){var r=zu.getBoundingClientRect();return x>r.left&&x<r.right&&y>r.top&&y<r.bottom;}
  [].forEach.call(el.querySelectorAll('[data-mono]'),function(b){
    var ic=b.querySelector('.tm-e'),s=null;
    ic.addEventListener('pointerdown',function(e){if(e.button||b.getAttribute('aria-pressed')==='true')return;s={x:e.clientX,y:e.clientY,id:e.pointerId,drag:false,dx:0,dy:0};try{ic.setPointerCapture(e.pointerId);}catch(_){}});
    ic.addEventListener('pointermove',function(e){
      if(!s||e.pointerId!==s.id)return;s.dx=e.clientX-s.x;s.dy=e.clientY-s.y;
      if(!s.drag&&s.dx*s.dx+s.dy*s.dy>64){s.drag=true;b.classList.add('tsukami');}
      if(s.drag)ic.style.transform='translate('+s.dx+'px,'+s.dy+'px) scale(1.12)';
    });
    function hanasu(e,yame){
      if(!s||e.pointerId!==s.id)return;var d=s;s=null;b.classList.remove('tsukami');
      if(!d.drag)return;owari=Date.now();
      if(!yame&&naka(e.clientX,e.clientY)){ireru(b,d.dx,d.dy,{x:e.clientX,y:e.clientY});return;}
      if(ic.animate&&!shizuka)ic.animate([{transform:'translate('+d.dx+'px,'+d.dy+'px) scale(1.12)'},{transform:'translate(0,0) scale(1)'}],{duration:240,easing:'ease-out'});
      ic.style.transform='';
    }
    ic.addEventListener('pointerup',function(e){hanasu(e,false);});
    ic.addEventListener('pointercancel',function(e){hanasu(e,true);});
    b.addEventListener('click',function(){if(Date.now()-owari<450)return;if(b.getAttribute('aria-pressed')==='true')dasu(b);else ireru(b,0,0,null);});
  });
  oke.addEventListener('click',function(){
    mono='';sei=1;kuki=false;susumi=0;clearTimeout(timer);el.classList.remove('te','yureru');koma(1);
    var ic=oke.querySelector('.tm-e');
    if(shizuka||!ic.animate){draw();return;}
    ic.animate([{transform:'rotate(0)'},{transform:'rotate(-28deg)',offset:.4},{transform:'rotate(0)'}],{duration:520,easing:'ease-in-out'});
    yu.setAttribute('fill-opacity',0);tsubu.setAttribute('opacity',0);soko.style.opacity=1;timer=setTimeout(draw,460);
  });
  /* ゆずかんくんを左右にゆらすと、湯が空気にふれる */
  function ugokasu(n){off=n;yure.setAttribute('transform','translate('+n.toFixed(1)+' 0)');}
  function modoru(){
    cancelAnimationFrame(raf2);var a0=off,t0=0;if(shizuka){ugokasu(0);return;}
    function f(ts){if(!t0)t0=ts;var t=(ts-t0)/1000;if(t>.9){ugokasu(0);return;}ugokasu(a0*Math.exp(-5.5*t)*Math.cos(13*t));raf2=requestAnimationFrame(f);}
    raf2=requestAnimationFrame(f);
  }
  function mazeru(d){
    var now=Date.now();if(now-waT>380&&d>0){waT=now;pochan(180+off+(off>0?82:-82),204);}
    if(!mono||kuki||!kawaru())return;
    if(!susumi){el.classList.add('te');kao('steam');T.textContent='空気にふれています…';P.textContent='';H.innerHTML='';}
    susumi=Math.min(1,susumi+d);aida(susumi);
    if(susumi>=1){kuki=true;draw();if(window.gtag)gtag('event','yu_tamesu',{mono:mono,sei:SEI[sei]});}
  }
  var tk=null;
  zu.addEventListener('pointerdown',function(e){if(e.button)return;if(e.pointerType==='mouse')e.preventDefault();cancelAnimationFrame(raf2);tk={x:e.clientX,off:off,id:e.pointerId};try{zu.setPointerCapture(e.pointerId);}catch(_){}});
  zu.addEventListener('pointermove',function(e){
    if(!tk||e.pointerId!==tk.id)return;var r=zu.getBoundingClientRect(),n=Math.max(-46,Math.min(46,tk.off+(e.clientX-tk.x)*360/r.width)),d=Math.abs(n-off);
    if(d<.2)return;ugokasu(n);mazeru(d/330);
  });
  function hanasu2(e){if(!tk||e.pointerId!==tk.id)return;tk=null;modoru();if(mono&&!kuki&&susumi>0&&susumi<1)P.textContent='もう少し、ゆらしてみましょう。';}
  zu.addEventListener('pointerup',hanasu2);zu.addEventListener('pointercancel',hanasu2);
  zu.addEventListener('dragstart',function(e){e.preventDefault();});
  zu.addEventListener('keydown',function(e){
    var k=e.key;if(k!=='ArrowLeft'&&k!=='ArrowRight'&&k!=='Enter'&&k!==' ')return;e.preventDefault();
    ugokasu(k==='ArrowLeft'?-34:34);mazeru(.34);modoru();
    if(mono&&!kuki&&susumi>0&&susumi<1)P.textContent='もう少し、ゆらしてみましょう。';
  });
  /* 湯の性質のつまみ */
  var ts=null;
  function doko(e){var r=tsu.getBoundingClientRect();return Math.max(0,Math.min(1,(e.clientX-r.left-38)/(r.width-76)));}
  tsu.addEventListener('pointerdown',function(e){if(e.button)return;if(e.pointerType==='mouse')e.preventDefault();ts={id:e.pointerId};tsu.classList.add('te');tsu.style.setProperty('--t',doko(e));try{tsu.setPointerCapture(e.pointerId);}catch(_){}});
  tsu.addEventListener('pointermove',function(e){if(!ts||e.pointerId!==ts.id)return;tsu.style.setProperty('--t',doko(e));});
  tsu.addEventListener('pointerup',function(e){if(!ts||e.pointerId!==ts.id)return;ts=null;tsu.classList.remove('te');setSei(Math.round(doko(e)*2));});
  tsu.addEventListener('pointercancel',function(e){if(!ts||e.pointerId!==ts.id)return;ts=null;tsu.classList.remove('te');koma(sei);});
  tsu.addEventListener('keydown',function(e){var d=e.key==='ArrowLeft'||e.key==='ArrowDown'?-1:e.key==='ArrowRight'||e.key==='ArrowUp'?1:0;if(!d)return;e.preventDefault();setSei(Math.max(0,Math.min(2,sei+d)));});
  draw();
})();
</script><!--/tameshi-js-->'''

p = ROOT + "/articles/hakudaku-riyu.html"
s = open(p, encoding="utf-8").read()
s = re.sub(r"\n?/\*tameshi\*/.*?/\*/tameshi\*/", "", s, flags=re.S)
s = re.sub(r"\n?<!--tameshi-->.*?<!--/tameshi-->", "", s, flags=re.S)
s = re.sub(r"\n?<!--tameshi-js-->.*?<!--/tameshi-js-->", "", s, flags=re.S)
i = s.index("</style>")
s = s[:i] + CSS + "\n" + s[i:]
key = '<section class="art-section">\n  <h2 class="art-h2">白くなりやすい湯、ならない湯</h2>'
assert s.count(key) == 1
def imgs(h, f):
    for k in KAO:
        h = h.replace("IMG:" + k, f(k))
    return h
s = s.replace(key, imgs(HTML, lambda k: f"../img/tameshi/kao-{k}.webp") + "\n" + key)
assert s.count("</body>") == 1
s = s.replace("</body>", JS + "\n</body>")
open(p, "w", encoding="utf-8").write(s)

solo = imgs(HTML, lambda k: "data:image/webp;base64," + base64.b64encode(open(ROOT + f"/img/tameshi/kao-{k}.webp", "rb").read()).decode()).replace('href="../', 'href="https://yuzukan.net/').replace('href="onsen-sento', 'href="https://yuzukan.net/articles/onsen-sento').replace('href="gantetsu', 'href="https://yuzukan.net/articles/gantetsu')
js = JS.replace("'../onsen-", "'https://yuzukan.net/onsen-").replace("'onsen-sento-chigai.html'", "'https://yuzukan.net/articles/onsen-sento-chigai.html'").replace("'ganyouso-sen.html'", "'https://yuzukan.net/articles/ganyouso-sen.html'")
open(OUT, "w", encoding="utf-8").write(f'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>湯の色を、ためしてみる（見本）</title>
<link href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@400;500;700&display=swap" rel="stylesheet">
<style>body{{margin:0;padding:28px 24px 60px;font-family:"Zen Maru Gothic",sans-serif;color:#1c1008;background:#fff;}}main{{max-width:640px;margin:0 auto;}}.art-h2{{font-size:22px;font-weight:700;margin:0 0 24px;padding-bottom:14px;border-bottom:2px solid rgba(28,16,8,.12);}}.art-p{{font-size:17px;line-height:2.1;margin:0 0 24px;}}.art-note{{font-size:15px;line-height:1.9;color:#5a3e1a;margin:20px 0 0;}}
{CSS}</style></head><body><main>{solo}</main>{js}</body></html>''')
print("ok", len(s))
