"""「湯の色あそび」のページ（articles/yu-no-iro.html）を作り、読みものの一覧と白くなる理由の記事に入口を置く。
もう一度走らせても同じ結果になる。2026-12-25 本人「遊べると分かりにくい。置き場所は、ひとつ上のページのほうがよい」→ 記事の中から、専用のページへ移した。"""
import base64, json, math, re, sys
ROOT, OUT = sys.argv[1], sys.argv[2]
INK = "#1c1008"

def rocks(lo, hi):
    o = ""
    for i in range(14):
        a = 2 * math.pi * i / 14 + 0.22
        x, y = 180 + 152 * math.cos(a), 178 + 70 * math.sin(a)
        if lo <= y < hi:
            rx, ry = 27 + 4 * math.sin(i * 2.3), 15 + 2 * math.cos(i * 1.7)
            o += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#d6ccbc" stroke="#5a3e1a" stroke-width="1.3"/>'
    return o

peb = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*0.55:.1f}" fill="#ddd3c3" stroke="rgba(28,16,8,.4)" stroke-width="1.5"/>'
              for x, y, r in [(96, 176, 13), (150, 214, 13), (226, 212, 12), (270, 178, 12)])
KAO = ["normal", "steam", "happy"]
kao = "".join(f'<image class="tm-kao{" on" if k == "normal" else ""}" data-kao="{k}" href="IMG:{k}" x="160" y="100" width="320" height="260" clip-path="url(#tmKubi)"/>' for k in KAO)
tsubu = "".join(f'<circle cx="{x}" cy="{y}" r="{rr}"/>' for x, y, rr in [(70, 176, 2.4), (88, 196, 1.8), (104, 214, 2.2), (132, 224, 1.7), (168, 228, 2.4), (206, 226, 1.8), (240, 218, 2.3), (272, 202, 1.8), (292, 182, 2.4), (282, 160, 1.7), (78, 158, 1.8), (254, 228, 1.6), (120, 200, 1.6), (296, 196, 1.6)])
SVG = f'''<svg class="tm-zu" viewBox="0 84 360 186" role="button" tabindex="0" aria-label="露天風呂に入る、ゆずかんくん。左右の矢印キーでゆらすと、湯が空気にふれます">
<defs><clipPath id="tmKubi"><path d="M160 100H480V306H455C400 352 240 352 185 306H160Z"/></clipPath><clipPath id="tmFuchi"><ellipse cx="180" cy="178" rx="132.5" ry="55.5"/></clipPath></defs>
{rocks(0, 178)}
<ellipse cx="180" cy="178" rx="134" ry="57" fill="#efe8dc" stroke="#5a3e1a" stroke-width="1.3"/>
<g class="tm-soko">{peb}</g>
<ellipse class="tm-yu" cx="180" cy="178" rx="132.5" ry="55.5" fill="#a8d3e6" fill-opacity=".38"/>
<g class="tm-tsubu" clip-path="url(#tmFuchi)" opacity="0">{tsubu}</g>
<g clip-path="url(#tmFuchi)"><ellipse class="tm-wa" cx="262" cy="212" rx="0" ry="0" fill="none" stroke="#fff" stroke-width="2.5" opacity="0"/><ellipse class="tm-wa" cx="262" cy="212" rx="0" ry="0" fill="none" stroke="#fff" stroke-width="2" opacity="0"/></g>
<g class="tm-yure"><g class="tm-puka"><g transform="translate(26.4 31.1) scale(.48)">{kao}
<path d="M455 306C400 352 240 352 185 306" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/>
<path d="M455 306C400 352 240 352 185 306" fill="none" stroke="#5a3e1a" stroke-width="1.4" stroke-opacity=".6" stroke-linecap="round"/>
<path d="M492 314C440 380 200 380 148 314" fill="none" stroke="#fff" stroke-width="4.5" stroke-opacity=".75" stroke-linecap="round"/></g></g></g>
<g class="tm-yaji" fill="none" stroke-linecap="round" stroke-linejoin="round"><g class="tm-yl"><path d="M74 186L64 196L74 206" stroke="#fff" stroke-width="8"/><path d="M74 186L64 196L74 206" stroke="{INK}" stroke-width="3.5"/></g><g class="tm-yr"><path d="M286 186L296 196L286 206" stroke="#fff" stroke-width="8"/><path d="M286 186L296 196L286 206" stroke="{INK}" stroke-width="3.5"/></g></g>
{rocks(178, 999)}
</svg>'''

def e(body):
    return f'<svg viewBox="0 0 52 52" aria-hidden="true" fill="none" stroke="{INK}" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round">{body}</svg>'
fern = '<path d="M26 51C26 38 27 22 30 6"/>' + "".join(f'<path fill="#5a4326" d="M{26+k*.5:.1f} {y}C{18-k} {y-9} {10} {y-8} {7+k} {y-12}C{14} {y-14} {22} {y-11} {26+k*.5:.1f} {y}Z"/><path fill="#5a4326" d="M{26.3+k*.5:.1f} {y-3}C{34+k} {y-13} {42} {y-12} {45-k} {y-16}C{38} {y-18} {31} {y-14} {26.3+k*.5:.1f} {y-3}Z"/>' for k, y in [(0, 47), (1, 37), (2, 27)])
E = {
 "s": e('<path fill="#e9d24f" d="M7 51L13 27L23 35L30 13L40 32L46 51Z"/><path stroke-width="1.4" stroke-opacity=".55" d="M23 35L26 51M30 13L33 37L40 32M33 37L36 51"/>'),
 "fe": e('<path fill="#9a5a3a" d="M6 51C4 41 9 31 19 29C25 20 38 22 41 31C48 35 49 46 46 51Z"/><path stroke-width="1.4" stroke-opacity=".55" d="M19 29C22 33 21 38 17 41M41 31C37 33 35 37 37 42"/>'),
 "pl": e(fern),
 "yo": e('<path fill="#b89466" d="M26 9C34 21 41 29 41 37A15 15 0 0 1 11 37C11 29 18 21 26 9Z"/><path stroke="#fff" stroke-width="2.4" stroke-opacity=".8" d="M18 37A8 8 0 0 0 24 45"/>'),
 "ke": e('<path fill="#8fd6ee" d="M26 7L41 27L26 51L11 27Z"/><path stroke-width="1.4" stroke-opacity=".55" d="M11 27H41M26 7L20 27L26 51M26 7L32 27L26 51"/>'),
 "doro": e('<path fill="#a39f93" d="M3 51C5 39 13 36 18 39C20 28 34 28 36 38C43 34 49 41 49 51Z"/><path stroke-width="1.6" stroke-opacity=".55" d="M16 46H17M27 42H28M38 46H39"/>'),
}
def mono(k, na, attr):
    return f'<button type="button" class="tm-mono" {attr}><span class="tm-e">{E[k]}</span><span class="tm-na">{na}</span></button>'
# 湯の上に、一列でならべる。名前は1行にそろえる（正式な名前は、結果の文と読み上げ用の名前に書く）。
# 左の3つは、ゆらすと色が変わるもの。右の3つは、入れたときから色がついているもの。
NARABI = "\n      ".join([
    mono("s", "硫黄", 'data-mono="s" aria-pressed="false"'),
    mono("fe", "鉄", 'data-mono="fe" aria-pressed="false"'),
    mono("yo", "よう素", 'data-mono="yo" aria-pressed="false"'),
    mono("pl", "植物", 'data-mono="pl" aria-pressed="false" aria-label="大昔の植物"'),
    mono("ke", "けい酸", 'data-mono="ke" aria-pressed="false" aria-label="メタけい酸"'),
    mono("doro", "泥", 'data-mono="doro" aria-pressed="false"'),
])
CSS = '''/*tameshi*/
.tm{margin:8px auto 0;max-width:460px;}
.tm-butai{background:#f7f1e8;border-radius:20px;padding:22px 8px 6px;-webkit-user-select:none;user-select:none;}
.tm-narabi{position:relative;z-index:2;display:grid;grid-template-columns:repeat(6,minmax(0,1fr));align-items:start;}
.tm-narabi .tm-mono:nth-child(1),.tm-narabi .tm-mono:nth-child(6){transform:translateY(18px);}
.tm-narabi .tm-mono:nth-child(2),.tm-narabi .tm-mono:nth-child(5){transform:translateY(6px);}
.tm-mono{font:inherit;position:relative;display:flex;flex-direction:column;align-items:center;padding:0;margin:0;border:0;background:none;color:#1c1008;cursor:pointer;-webkit-tap-highlight-color:transparent;min-width:0;}
.tm-e{display:block;width:44px;height:44px;position:relative;z-index:3;touch-action:none;cursor:grab;}
.tm-e svg{display:block;width:44px;height:44px;overflow:visible;transition:opacity .3s ease;pointer-events:none;}
.tm-mono[aria-pressed="true"] .tm-e svg{opacity:.16;}
.tm-mono.tsukami .tm-e{cursor:grabbing;z-index:5;}
.tm-na{display:block;margin-top:14px;height:21px;font-size:15px;font-weight:700;line-height:1.4;text-align:center;white-space:nowrap;}
.tm-na span{display:block;}
.tm-mono:focus-visible{outline:2px solid #1c1008;outline-offset:2px;border-radius:8px;}
.tm-zu{display:block;position:relative;z-index:1;width:100%;margin:2px auto 0;touch-action:pan-y;cursor:grab;outline:none;-webkit-tap-highlight-color:transparent;}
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
.tm-jun{list-style:none;margin:0 auto 20px;padding:0;max-width:460px;display:grid;gap:10px;}
.tm-jun li{display:flex;align-items:center;gap:12px;font-size:17px;font-weight:700;line-height:1.6;color:#1c1008;}
.tm-jun b{flex:none;display:flex;align-items:center;justify-content:center;width:30px;height:30px;border-radius:50%;background:#1c1008;color:#fff;font-size:16px;font-weight:700;}
.tm.mada .tm-narabi .tm-e svg{animation:tmPyon 3.6s ease-in-out infinite;}
.tm.mada .tm-narabi .tm-mono:nth-child(2) .tm-e svg{animation-delay:.22s;}
.tm.mada .tm-narabi .tm-mono:nth-child(3) .tm-e svg{animation-delay:.44s;}
.tm.mada .tm-narabi .tm-mono:nth-child(4) .tm-e svg{animation-delay:.66s;}
.tm.mada .tm-narabi .tm-mono:nth-child(5) .tm-e svg{animation-delay:.88s;}
.tm.mada .tm-narabi .tm-mono:nth-child(6) .tm-e svg{animation-delay:1.1s;}
@keyframes tmPyon{0%,14%,100%{transform:translateY(0);}5%{transform:translateY(-9px);}10%{transform:translateY(0);}12%{transform:translateY(-3px);}}
.tm-nw,.tm-kekka a{white-space:nowrap;}
/* まねをしない、の注意だけは、ふつうの赤い字（2026-12-25 本人指示「赤字に」「もっと普通の赤に」。色の決まりの例外。css/iro.css にも書いてある） */
.art-note .tm-dame{display:block;margin-top:6px;color:#d32f2f;font-weight:700;}
.tm-bun{display:inline-block;}
.tm-kekka{margin:14px 0 0;padding:20px 22px;background:#fff;border:1.5px solid #1c1008;border-radius:16px;min-height:176px;}
.tm-kekka h3{font-size:20px;font-weight:700;line-height:1.6;margin:0 0 8px;color:#1c1008;}
.tm-kekka p{font-size:17px;line-height:1.9;margin:0;color:#1c1008;}
.tm-kekka .tm-hon{margin-top:12px;}
.tm-kekka a{color:#1c1008;text-decoration:underline;text-underline-offset:4px;text-decoration-color:rgba(28,16,8,.45);}
@media(max-width:359px){.tm-narabi .tm-e,.tm-narabi .tm-e svg{width:38px;height:38px;}}
@media(prefers-reduced-motion:reduce){.tm-yu,.tm-soko,.tm-tsubu,.tm-e svg{transition:none;}.tm-puka,.tm-tsubu circle,.tm-yl,.tm-yr,.tm.mada .tm-narabi .tm-e svg{animation:none;}}
/*/tameshi*/'''

HTML = f'''<section class="art-section" id="tameshi" aria-label="湯の色あそび">
  <ol class="tm-jun" aria-label="あそびかた"><li><b>1</b><span>ひとつ選んで、湯に入れる</span></li><li><b>2</b><span>ゆずかんくんを、左右にゆらす</span></li></ol>
  <div class="tm mada" id="tm">
    <div class="tm-butai">
      <div class="tm-narabi" role="group" aria-label="湯に入れるもの">
      {NARABI}
      </div>
      {SVG}
    </div>
    <div class="tm-kekka" aria-live="polite"><h3 id="tmT"></h3><p id="tmP"></p><p class="tm-hon" id="tmH"></p></div>
  </div>
  <p class="art-note">図はイメージです。色の説明は、日本温泉協会「温泉の色」をもとにしています。実際の色は、源泉や浴槽によって違います。画面の中だけの実験です。<strong class="tm-dame">家で何かを混ぜて、<span class="tm-nw">まねをしないでください。</span></strong></p>
</section>'''

# 入口の札（読みものの一覧と、白くなる理由の記事に置く）。ゆずかんくんの絵は入れない（1画面に1人）
def iri(href, doko, cls=""):
    # doko: どのページの入口が押されたか（GA4 の yu_iriguchi で数える。top・yomimono・kiji）
    e = "".join(f'<span>{E[k]}</span>' for k in ["s", "fe", "yo", "pl", "ke", "doro"])
    return f'''<a class="tm-iri{cls}" href="{href}" onclick="if(window.gtag)gtag('event','yu_iriguchi',{{doko:'{doko}'}})"><span class="tm-iri-e" aria-hidden="true">{e}</span><span class="tm-iri-t">湯の色あそび</span><span class="tm-iri-d"><span>ひとつ入れて、ゆらすと、</span><span>湯の色が変わります。</span></span><span class="tm-iri-b">あそんでみる　→</span></a>'''
IRI_CSS = '''/*tameshi*/
.tm-iri{display:flex;flex-direction:column;align-items:center;gap:10px;margin:8px auto 0;max-width:460px;padding:28px 20px 30px;background:#f7f1e8;border-radius:20px;color:#1c1008;text-decoration:none;text-align:center;}
.tm-iri-e{display:flex;justify-content:center;gap:10px;}
.tm-iri-e span{display:block;width:36px;height:36px;}
.tm-iri-e svg{display:block;width:36px;height:36px;overflow:visible;}
.tm-iri-t{font-size:22px;font-weight:700;line-height:1.5;margin-top:4px;}
.tm-iri-d{font-size:17px;line-height:1.8;}
.tm-iri-d span{display:inline-block;}
.tm-iri-b{display:flex;align-items:center;justify-content:center;min-width:240px;min-height:56px;margin-top:10px;padding:0 24px;background:#1c1008;color:#fff;border-radius:999px;font-size:17px;font-weight:700;box-sizing:border-box;}
.tm-iri.shiro{background:#fff;border:1.5px solid rgba(28,16,8,.12);}
.tm-iri:hover .tm-iri-b{opacity:.85;}
.tm-iri:focus-visible{outline:2px solid #1c1008;outline-offset:3px;}
@media(max-width:359px){.tm-iri-e{gap:6px;}.tm-iri-e span,.tm-iri-e svg{width:32px;height:32px;}}
/*/tameshi*/'''

JS = r'''<!--tameshi-js--><script>
/* 湯の色をためす。色の説明は、日本温泉協会「温泉の色」に書いてあることだけを使う。書いていない組み合わせは「まだ分かりません」と出す */
(function(){
  var el=document.getElementById('tm');if(!el)return;
  var zu=el.querySelector('.tm-zu'),yu=el.querySelector('.tm-yu'),soko=el.querySelector('.tm-soko'),tsubu=el.querySelector('.tm-tsubu'),yure=el.querySelector('.tm-yure'),wa=el.querySelectorAll('.tm-wa');
  var T=document.getElementById('tmT'),P=document.getElementById('tmP'),H=document.getElementById('tmH');
  var mono='',kuki=false,susumi=0,off=0,raf=0,raf2=0,timer=0,hidari=false,owari=0,waT=0;
  var shizuka=window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches;
  /* 色, こさ, 底の石の見え方, 粒の色 */
  var IRO={toumei:['#a8d3e6',.38,1,''],shiro:['#f1f4f0',.86,0,'#d3d7d0'],aka:['#ab5229',.93,0,'#7f3a1b'],kuro:['#3b2616',.93,.1,''],usucha:['#c9a877',.6,.8,''],ao:['#57b9de',.58,1,''],hai:['#cdcbc2',.96,0,'#a7a498']};
  var YURASU='ゆずかんくんを左右にゆらして、空気にふれさせてみましょう。';
  function nw(t){return t.length>9?t.slice(0,-8)+'<span class="tm-nw">'+t.slice(-8)+'</span>':t;}
  function a(t,u){return '<a data-u="'+u+'">'+t+'</a>';}
  function moto(k){
    if(mono==='s'){
      if(!k)return ['toumei','normal','まだ、すきとおっています','わき出したときは透明でも、あとから色がつく湯があります。'+YURASU,''];
      return ['shiro','happy','白く、にごりました','硫黄の成分が空気にふれて変わり、細かい粒になって湯に浮かぶため、と考えられています。酸性が強く、硫黄の成分がこいほど、にごりやすいようです。','本物の湯: '+a('白骨温泉','../onsen-shirahone.html')+'、'+a('草津温泉','../onsen-kusatsu.html')];
    }
    if(mono==='fe'){
      if(!k)return ['toumei','normal','まだ、すきとおっています','鉄をふくむ湯は、わき出したときは無色透明に近いそうです。'+YURASU,''];
      return ['aka','happy','赤茶色に、変わりました','鉄の成分が空気にふれて変わり、赤褐色の細かい粒ができます。酸性が強い湯では、この粒はできないそうです。','本物の湯: '+a('有馬温泉','../onsen-arima.html')+'の金泉'];
    }
    if(mono==='pl')return ['kuro','happy','はじめから、茶色や黒です','大昔のシダや海藻が、地中で分解されてできた成分です。こいと黒く、うすいと茶色に見えるといわれています。','本物の湯: 東京の黒い湯。'+a('温泉と銭湯の違い','onsen-sento-chigai.html')+'<span class="tm-nw">で紹介しています。</span>'];
    if(mono==='yo')return k?['usucha','happy','うす茶色に、変わりました','よう素の成分が酸化すると、うす茶色に見えるそうです。','本物の湯: 千葉県の茂原地区の温泉。<span class="tm-nw">読みもの: '+a('含よう素泉とは','ganyouso-sen.html')+'</span>']:['toumei','normal','色は、まだ変わりません',YURASU,''];
    if(mono==='ke')return ['ao','happy','すんだ青色です','メタけい酸が多い、高温の温泉で見られる色です。光の反射などで、色あいが変わるようです。','本物の湯: '+a('別府温泉','../onsen-beppu.html')+'の一部'];
    if(mono==='doro')return ['hai','happy','灰色がかった白です','泥や粘土をふくむ湯は、乳白色から灰白色に見えます。','本物の湯: 熊本県の'+a('地獄温泉','../onsen-jigoku.html')];
    return ['toumei','normal','まっさらな湯です','ひとつ選んで、湯へどうぞ。押すか、つまんで運べます。',''];
  }
  function kekka(k){return moto(k);}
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
  function bun(t){return t.split('。').filter(Boolean).map(function(x){return '<span class="tm-bun">'+nw(x+'。').replace(/([ぁ-ん、])(?=[一-龥ァ-ヶ])/g,function(m,c,i,z){return z[i-1]==='、'||/[おご]/.test(c)?m:m+'<wbr>';})+'</span>';}).join('');}
  function kaku(k){T.textContent=k[2];P.innerHTML=bun(k[3]);H.innerHTML=k[4];H.querySelectorAll('a').forEach(function(x){x.href=x.getAttribute('data-u');});kao(k[1]);}
  function draw(){
    var k=kekka(kuki),c=IRO[k[0]];clearTimeout(timer);
    el.querySelectorAll('[data-mono]').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.mono===mono?'true':'false');});
    el.classList.remove('te');
    yu.setAttribute('fill',c[0]);yu.setAttribute('fill-opacity',c[1]);soko.style.opacity=c[2];
    tsubu.setAttribute('opacity',c[3]?1:0);if(c[3])tsubu.setAttribute('fill',c[3]);
    kaku(k);el.classList.toggle('yureru',!!mono&&!kuki&&kawaru());
  }
  /* 湯の中の、しぶきを上げる場所（図の中の位置）を、画面の位置になおす */
  function gamen(x,y){var r=zu.getBoundingClientRect();return [r.left+x/360*r.width,r.top+(y-84)/186*r.height];}
  function ireru(b,dx,dy,pt){
    var ic=b.querySelector('.tm-e'),r=zu.getBoundingClientRect();el.classList.remove('mada');
    ic.style.transform='';var q=ic.getBoundingClientRect(),bx=q.left+q.width/2,by=q.top+q.height/2;
    var sx=pt?Math.max(78,Math.min(282,(pt.x-r.left)/r.width*360)):((hidari=!hidari)?92:268),sy=Math.abs(sx-180)<66?224:206,g=gamen(sx,sy),tx=g[0]-bx,ty=g[1]-by;
    function owaru(){
      ic.style.transform='';
      mono=b.dataset.mono;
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
    ic.addEventListener('pointerdown',function(e){el.classList.remove('mada');if(e.button||b.getAttribute('aria-pressed')==='true')return;s={x:e.clientX,y:e.clientY,id:e.pointerId,drag:false,dx:0,dy:0};try{ic.setPointerCapture(e.pointerId);}catch(_){}});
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
  /* ゆずかんくんを左右にゆらすと、湯が空気にふれる */
  function ugokasu(n){off=n;yure.setAttribute('transform','translate('+n.toFixed(1)+' 0)');}
  function modoru(){
    cancelAnimationFrame(raf2);var a0=off,t0=0;if(shizuka){ugokasu(0);return;}
    function f(ts){if(!t0)t0=ts;var t=(ts-t0)/1000;if(t>.9){ugokasu(0);return;}ugokasu(a0*Math.exp(-5.5*t)*Math.cos(13*t));raf2=requestAnimationFrame(f);}
    raf2=requestAnimationFrame(f);
  }
  function mazeru(d){
    var now=Date.now();if(now-waT>380&&d>0){waT=now;pochan(180+off+(off>0?66:-66),204);}
    if(!mono||kuki||!kawaru())return;
    if(!susumi){el.classList.add('te');kao('steam');T.textContent='空気にふれています…';P.textContent='';H.innerHTML='';}
    susumi=Math.min(1,susumi+d);aida(susumi);
    if(susumi>=1){kuki=true;draw();if(window.gtag)gtag('event','yu_tamesu',{mono:mono});}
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
  draw();
})();
</script><!--/tameshi-js-->'''

def imgs(h, f):
    for k in KAO:
        h = h.replace("IMG:" + k, f(k))
    return h
def nuku(s):
    s = re.sub(r"\n?/\*tameshi\*/.*?/\*/tameshi\*/", "", s, flags=re.S)
    s = re.sub(r"\n?<!--tameshi-->.*?<!--/tameshi-->", "", s, flags=re.S)
    return re.sub(r"\n?<!--tameshi-js-->.*?<!--/tameshi-js-->", "", s, flags=re.S)
def css_ireru(s, css):
    i = s.index("</style>")
    return s[:i] + css + "\n" + s[i:]

# 1) 白くなる理由の記事: あそびの本体は外して、入口の札を置く（消さずに、専用のページへ移した）
p = ROOT + "/articles/hakudaku-riyu.html"
s = css_ireru(nuku(open(p, encoding="utf-8").read()), IRI_CSS)
key = '<section class="art-section">\n  <h2 class="art-h2">白くなりやすい湯、ならない湯</h2>'
assert s.count(key) == 1
s = s.replace(key, f"""<!--tameshi-->
<section class="art-section" id="tameshi">
  <h2 class="art-h2">湯の色を、ためしてみる</h2>
  {iri("yu-no-iro.html", "kiji")}
</section>
<!--/tameshi-->
""" + key)
open(p, "w", encoding="utf-8").write(s)
kiji = s

# 2) 読みものの一覧: 泉質の解説の上に、入口の札を置く
p = ROOT + "/articles/index.html"
s = css_ireru(nuku(open(p, encoding="utf-8").read()), IRI_CSS)
key = "<!--yz:senlist-->"
assert s.count(key) == 1
s = s.replace(key, f"""<!--tameshi-->
<section class="art-body" id="asobi" style="padding-bottom:0;">{iri("yu-no-iro.html", "yomimono")}</section>
<!--/tameshi-->
""" + key)
open(p, "w", encoding="utf-8").write(s)

# 2b) トップ: 「泉質から読む」のすぐ上に、入口の札を置く（2026-12-25 本人が絵を見て決定。白い地なので、札は白に細い枠）
p = ROOT + "/index.html"
s = css_ireru(nuku(open(p, encoding="utf-8").read()), IRI_CSS)
key = '    <div class="sec-head"><h2>泉質から読む</h2>'
assert s.count(key) == 1
s = s.replace(key, f"""    <!--tameshi-->
    <div id="asobi" style="margin:0 0 36px;">{iri("articles/yu-no-iro.html", "top", " shiro")}</div>
    <!--/tameshi-->
""" + key)
open(p, "w", encoding="utf-8").write(s)

# 3) あそびのページ。頭・上の帯・下の帯は、白くなる理由の記事と同じものを使う
def toru(a, b):
    i = kiji.index(a); j = kiji.index(b, i) + len(b)
    return kiji[i:j]
TITLE = "湯の色あそび — 入れて、ゆらして、温泉の色が変わる | ゆずかん"
DESC = "まっさらな湯に、硫黄や鉄などをひとつ入れて、ゆずかんくんをゆらすと、湯の色が変わります。白、赤茶、黒、青。温泉の色が変わるしくみを、日本温泉協会の解説をもとに、画面の中でためせます。"
URL = "https://yuzukan.net/articles/yu-no-iro.html"
ld = lambda d: '<script type="application/ld+json">\n' + json.dumps(d, ensure_ascii=False, indent=1) + "\n</script>"
head = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{TITLE}</title>
<meta name="description" content="{DESC}">
<link rel="canonical" href="{URL}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="ゆずかん">
<meta property="og:url" content="{URL}">
<meta property="og:title" content="{TITLE}">
<meta property="og:description" content="ひとつ入れて、ゆらすと、湯の色が変わります。">
<meta property="og:image" content="https://yuzukan.net/img/ogp.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="192x192" href="/favicon.png">
<link rel="apple-touch-icon" href="/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@400;500;700&display=swap" rel="stylesheet">
<style>
/* このページは _tools/tameshi/build.py が作る。手で直さない */
/* 開いてすぐ遊べるように、題名まわりの余白をほかの読みものより詰める（クイズと同じ） */
body .art-hero{{padding-top:3vh;padding-bottom:3vh;}}
body .art-hero-title{{margin-bottom:12px;}}
body .art-body{{padding-top:28px;}}
{CSS}
</style>
{ld({"@context": "https://schema.org", "@type": "WebPage", "name": "湯の色あそび", "description": DESC, "url": URL, "image": "https://yuzukan.net/img/ogp.jpg", "datePublished": "2026-12-25", "publisher": {"@type": "Organization", "name": "ゆずかん"}})}
{ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "トップ", "item": "https://yuzukan.net/"}, {"@type": "ListItem", "position": 2, "name": "読みもの", "item": "https://yuzukan.net/articles/"}, {"@type": "ListItem", "position": 3, "name": "湯の色あそび", "item": URL}]})}
{toru('<script async src="https://www.googletagmanager.com/gtag/js', "</head>")}
<body>
{toru('<header class="art-hdr">', "</header>")}
{toru('<div class="disclaimer-bar">', "</div>")}
<nav class="art-bread" aria-label="パンくず"><a href="../index.html">トップ</a><span>/</span><a href="./">読みもの</a><span>/</span>湯の色あそび</nav>
<section class="art-hero">
  <div class="art-hero-in">
    <h1 class="art-hero-title"><b class="ph">湯の色あそび</b></h1>
    <p class="art-hero-lead"><span>ひとつ入れて、ゆらすと、</span><span>湯の色が変わります。</span></p>
  </div>
</section>
<main class="art-body">
{imgs(HTML, lambda k: f"../img/tameshi/kao-{k}.webp")}
</main>

<nav class="art-related">
  <div class="art-related-in">
    <p class="art-related-label">しくみを読む</p>
    <div class="art-related-links">
      <a class="art-related-link" href="hakudaku-riyu.html">温泉が白くなる理由<span class="art-related-link-arrow">→</span></a>
      <a class="art-related-link" href="gantetsu-sen.html">含鉄泉とは<span class="art-related-link-arrow">→</span></a>
      <a class="art-related-link" href="ganyouso-sen.html">含よう素泉とは<span class="art-related-link-arrow">→</span></a>
      <a class="art-related-link" href="./#senshitsu">泉質の解説<span class="art-related-link-arrow">→</span></a>
      <a class="art-related-link" href="../quiz.html">温泉クイズ<span class="art-related-link-arrow">→</span></a>
    </div>
  </div>
</nav>

<section class="art-refs">
  <div class="art-refs-in">
    <p class="art-refs-label">参考・出典</p>
    <ul class="art-refs-list">
      <li><a href="https://www.spa.or.jp/onsen/3977/" target="_blank" rel="noopener">一般社団法人 日本温泉協会「温泉の色」</a>（2020年2月21日公開）</li>
      <li><a href="https://www.spa.or.jp/onsen/501/" target="_blank" rel="noopener">一般社団法人 日本温泉協会「温泉の泉質のいろいろ」</a></li>
    </ul>
  </div>
</section>
{toru('<div class="art-notice">', "</div>")}

{toru('<footer class="art-footer">', "</footer>")}
{toru("<script>\n(function(){\n  var t=document.getElementById('navToggle');", "</script>")}
{JS}
</body>
</html>
"""
open(ROOT + "/articles/yu-no-iro.html", "w", encoding="utf-8").write(head)

# スマホで見るための単体（サイトの外でも開ける。確認用）
solo = imgs(HTML, lambda k: "data:image/webp;base64," + base64.b64encode(open(ROOT + f"/img/tameshi/kao-{k}.webp", "rb").read()).decode())
js = JS.replace("'../onsen-", "'https://yuzukan.net/onsen-").replace("'onsen-sento-chigai.html'", "'https://yuzukan.net/articles/onsen-sento-chigai.html'").replace("'ganyouso-sen.html'", "'https://yuzukan.net/articles/ganyouso-sen.html'")
open(OUT, "w", encoding="utf-8").write(f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>湯の色あそび（見本）</title>
<link href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@400;500;700&display=swap" rel="stylesheet">
<style>body{{margin:0;padding:28px 24px 60px;font-family:"Zen Maru Gothic",sans-serif;color:#1c1008;background:#fff;}}main{{max-width:640px;margin:0 auto;}}h1{{font-size:28px;margin:0 0 20px;}}.art-h2{{font-size:20px;font-weight:700;margin:0 0 20px;}}.art-note{{font-size:15px;line-height:1.9;color:#5a3e1a;margin:20px 0 0;}}
{CSS}</style></head><body><main><h1>湯の色あそび</h1>{solo}</main>{js}</body></html>""")
print("ok", len(head))
