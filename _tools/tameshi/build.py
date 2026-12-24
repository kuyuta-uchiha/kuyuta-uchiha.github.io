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
SVG = f'''<svg class="tm-zu" viewBox="0 56 360 214" role="img" aria-labelledby="tmZuT"><title id="tmZuT">岩の露天風呂に入る、ゆずかんくん。湯の色が変わります</title>
<defs><clipPath id="tmKubi"><path d="M160 100H480V306H455C400 352 240 352 185 306H160Z"/></clipPath><clipPath id="tmFuchi"><ellipse cx="180" cy="178" rx="132.5" ry="55.5"/></clipPath></defs>
{rocks(0, 178)}
<ellipse cx="180" cy="178" rx="134" ry="57" fill="#efe8dc" stroke="{INK}" stroke-width="2.5"/>
<g class="tm-soko">{peb}</g>
<ellipse class="tm-yu" cx="180" cy="178" rx="132.5" ry="55.5" fill="#a8d3e6" fill-opacity=".38"/>
<g class="tm-tsubu" clip-path="url(#tmFuchi)" opacity="0">{tsubu}</g>
<g clip-path="url(#tmFuchi)"><ellipse class="tm-wa" cx="262" cy="212" rx="0" ry="0" fill="none" stroke="#fff" stroke-width="2.5" opacity="0"/><ellipse class="tm-wa" cx="262" cy="212" rx="0" ry="0" fill="none" stroke="#fff" stroke-width="2" opacity="0"/></g>
<g class="tm-puka"><g transform="translate(-18.4 -13.7) scale(.62)">{kao}
<path d="M455 306C400 352 240 352 185 306" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/>
<path d="M455 306C400 352 240 352 185 306" fill="none" stroke="{INK}" stroke-width="2.5" stroke-opacity=".5" stroke-linecap="round"/>
<path d="M492 314C440 380 200 380 148 314" fill="none" stroke="#fff" stroke-width="4.5" stroke-opacity=".75" stroke-linecap="round"/></g></g>
<circle class="tm-shizuku" cx="262" cy="78" r="6.5" fill="#fff" stroke="{INK}" stroke-width="2" opacity="0"/>
{rocks(178, 999)}
</svg>'''

CSS = '''/*tameshi*/
.tm{margin:8px auto 0;max-width:460px;}
.tm-zu{display:block;width:100%;margin:0 auto 12px;}
.tm-yu,.tm-soko{transition:fill 2.4s ease,fill-opacity 2.4s ease,opacity 2.4s ease;}
.tm-tsubu{transition:opacity 2.4s ease;}
.tm.sugu .tm-yu,.tm.sugu .tm-soko,.tm.sugu .tm-tsubu{transition-duration:.5s;}
.tm-kao{opacity:0;}.tm-kao.on{opacity:1;}
.tm-puka{animation:tmPuka 3.4s ease-in-out infinite alternate;}
@keyframes tmPuka{from{transform:translateY(0);}to{transform:translateY(2.4px);}}
.tm-tsubu circle{animation:tmYura 4.6s ease-in-out infinite alternate;}
.tm-tsubu circle:nth-child(3n){animation-duration:5.8s;animation-delay:-2s;}
.tm-tsubu circle:nth-child(3n+1){animation-duration:3.9s;animation-delay:-1s;}
@keyframes tmYura{from{transform:translate(0,0);}to{transform:translate(6px,-2.5px);}}
.tm-dan{font-size:17px;font-weight:700;color:var(--ink,#1c1008);margin:22px 0 12px;display:flex;align-items:center;gap:10px;}
.tm-dan i{font-style:normal;flex:none;width:30px;height:30px;border-radius:50%;background:#1c1008;color:#fff;font-size:16px;display:flex;align-items:center;justify-content:center;}
.tm-row{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;}
.tm-row.tm-san{grid-template-columns:repeat(2,minmax(0,1fr));}
.tm-setsu{font-size:16px;line-height:1.85;margin:0 0 12px;color:#1c1008;}
.tm-b span{display:inline-block;}
.tm-nw,.tm-kekka a{white-space:nowrap;}
.tm-b{font:inherit;font-size:17px;font-weight:700;min-height:54px;padding:4px 6px;line-height:1.35;border-radius:999px;border:1.5px solid #1c1008;background:#fff;color:#1c1008;cursor:pointer;-webkit-tap-highlight-color:transparent;}
.tm-b[aria-pressed="true"]{background:#1c1008;color:#fff;}
.tm-go{display:block;width:100%;min-height:58px;background:#1c1008;color:#fff;font-size:18px;}
.tm-go:disabled{opacity:.3;cursor:default;}
.tm-kekka{margin:24px 0 0;padding:22px 24px;background:#f7f1e8;border-radius:16px;min-height:168px;}
.tm-kekka h3{font-size:20px;font-weight:700;line-height:1.6;margin:0 0 8px;color:#1c1008;}
.tm-kekka p{font-size:17px;line-height:1.9;margin:0;color:#1c1008;}
.tm-kekka .tm-hon{margin-top:12px;}
.tm-kekka a{color:#1c1008;text-decoration:underline;text-underline-offset:4px;text-decoration-color:rgba(28,16,8,.45);}
.tm-modosu{font:inherit;font-size:16px;margin:16px 0 0;padding:8px 0;background:none;border:0;color:#1c1008;text-decoration:underline;text-underline-offset:4px;cursor:pointer;}
@media(prefers-reduced-motion:reduce){.tm-yu,.tm-soko,.tm-tsubu{transition:none;}.tm-puka,.tm-tsubu circle{animation:none;}}
/*/tameshi*/'''

HTML = f'''<!--tameshi-->
<section class="art-section" id="tameshi">
  <h2 class="art-h2">湯の色を、ためしてみる</h2>
  <p class="art-p">まっさらな湯に、ゆずかんくんが入っています。地中で湯にとけるものをえらんで、空気にふれさせて<span class="tm-nw">みてください。</span></p>
  <div class="tm" id="tm">
    {SVG}
    <p class="tm-dan"><i>1</i>湯にとけているものを、えらぶ</p>
    <div class="tm-row">
      <button type="button" class="tm-b" data-mono="s" aria-pressed="false">硫黄</button>
      <button type="button" class="tm-b" data-mono="fe" aria-pressed="false">鉄</button>
      <button type="button" class="tm-b" data-mono="pl" aria-pressed="false"><span>大昔の</span><span>植物</span></button>
      <button type="button" class="tm-b" data-mono="yo" aria-pressed="false">よう素</button>
      <button type="button" class="tm-b" data-mono="ke" aria-pressed="false"><span>メタ</span><span>けい酸</span></button>
      <button type="button" class="tm-b" data-mono="doro" aria-pressed="false">泥</button>
    </div>
    <p class="tm-dan"><i>2</i>湯の性質を、えらぶ</p>
    <p class="tm-setsu">酸性は、すっぱい性質のことで、草津温泉の湯がそうです。同じものがとけていても、酸性かどうかで、色が<span class="tm-nw">変わることがあります。</span></p>
    <div class="tm-row tm-san">
      <button type="button" class="tm-b" id="tmSanNo" aria-pressed="true">酸性でない湯</button>
      <button type="button" class="tm-b" id="tmSan" aria-pressed="false">酸性の湯</button>
    </div>
    <p class="tm-dan"><i>3</i>時間を、すすめる</p>
    <button type="button" class="tm-b tm-go" id="tmGo" disabled>空気にふれさせる</button>
    <div class="tm-kekka" aria-live="polite"><h3 id="tmT"></h3><p id="tmP"></p><p class="tm-hon" id="tmH"></p></div>
    <button type="button" class="tm-modosu" id="tmModosu">はじめにもどす</button>
  </div>
  <p class="art-note">図はイメージです。色の説明は、日本温泉協会「温泉の色」をもとにしています。実際の色は、源泉や浴槽によって違います。画面の中だけの実験です。家で何かを混ぜて、<span class="tm-nw">まねをしないでください。</span></p>
</section>
<!--/tameshi-->'''

JS = r'''<!--tameshi-js--><script>
/* 湯の色をためす。色の説明は、日本温泉協会「温泉の色」に書いてあることだけを使う。書いていない組み合わせは「まだ分かりません」と出す */
(function(){
  var el=document.getElementById('tm');if(!el)return;
  var yu=el.querySelector('.tm-yu'),soko=el.querySelector('.tm-soko'),tsubu=el.querySelector('.tm-tsubu'),go=document.getElementById('tmGo'),san=document.getElementById('tmSan'),sanNo=document.getElementById('tmSanNo');
  var shizuku=el.querySelector('.tm-shizuku'),wa=el.querySelectorAll('.tm-wa');
  var T=document.getElementById('tmT'),P=document.getElementById('tmP'),H=document.getElementById('tmH');
  var mono='',sansei=false,kuki=false,timer=0,timer2=0,raf=0;
  var shizuka=window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches;
  /* 色, こさ, 底の石の見え方, 粒の色 */
  var IRO={toumei:['#a8d3e6',.38,1,''],shiro:['#f1f4f0',.86,0,'#d3d7d0'],shiroKoi:['#f6f7f3',.97,0,'#d3d7d0'],aka:['#ab5229',.93,0,'#7f3a1b'],midori:['#b7d9a4',.5,1,''],kuro:['#3b2616',.93,.1,''],usucha:['#c9a877',.6,.8,''],ao:['#57b9de',.58,1,''],hai:['#cdcbc2',.96,0,'#a7a498']};
  var SHIZUKU={s:'#e6cf4a',fe:'#9a5a3a',pl:'#3b2616',yo:'#b89466',ke:'#7fd0ea',doro:'#a39f93',san:'#ffffff'};
  var OSU='「空気にふれさせる」を押してください。';
  function nw(t){return t.length>9?t.slice(0,-8)+'<span class="tm-nw">'+t.slice(-8)+'</span>':t;}
  function a(t,u){return '<a data-u="'+u+'">'+t+'</a>';}
  function moto(){
    if(mono==='s'){
      if(!kuki)return ['toumei','normal','まだ、すきとおっています','わき出したときは透明でも、あとから色がつく湯があります。'+OSU,''];
      if(sansei)return ['shiroKoi','happy','白く、にごりました','酸性が強く、硫黄の成分がこいほど、にごりが出やすいようです。','本物の湯: '+a('草津温泉','../onsen-kusatsu.html')+'、'+a('万座温泉','../onsen-manza.html')+'、'+a('酸ヶ湯温泉','../onsen-sukayu.html')];
      return ['shiro','happy','白く、にごりました','硫黄の成分が空気にふれて変わり、細かい粒になって湯に浮かぶため、と考えられています。酸性でない湯では、黄緑色になる場合もあるようです。','本物の湯: '+a('白骨温泉','../onsen-shirahone.html')+'、<span class="tm-nw">緑色の'+a('月岡温泉','../onsen-tsukioka.html')+'</span>'];
    }
    if(mono==='fe'){
      if(sansei)return kuki?['midori','normal','赤くなりません','酸性が強いと、鉄の赤い粒はできないそうです。','']:['midori','happy','うすい緑色です','酸性で鉄をふくむ湯は、すきとおった、うすい緑色をしているようです。'+OSU,''];
      if(!kuki)return ['toumei','normal','まだ、すきとおっています','鉄をふくむ湯は、わき出したときは無色透明に近いそうです。'+OSU,''];
      return ['aka','happy','赤茶色に、変わりました','鉄の成分が空気にふれて変わり、赤褐色の細かい粒ができます。','本物の湯: '+a('有馬温泉','../onsen-arima.html')+'の金泉'];
    }
    if(mono==='pl')return ['kuro','happy','はじめから、茶色や黒です','大昔のシダや海藻が、地中で分解されてできた成分です。こいと黒く、うすいと茶色に見えるといわれています。'+(kuki?'わき出したときから色がついている場合が多い湯です。':''),'本物の湯: 東京の黒い湯。'+a('温泉と銭湯の違い','onsen-sento-chigai.html')+'<span class="tm-nw">で紹介しています。</span>'];
    if(mono==='yo')return kuki?['usucha','happy','うす茶色に、変わりました','よう素の成分が酸化すると、うす茶色に見えるそうです。','本物の湯: 千葉県の茂原地区の温泉。<span class="tm-nw">読みもの: '+a('含よう素泉とは','ganyouso-sen.html')+'</span>']:['toumei','normal','色は、まだ変わりません',OSU,''];
    if(mono==='ke')return ['ao','happy','すんだ青色です','メタけい酸が多い、高温の温泉で見られる色です。光の反射などで、色あいが変わるようです。','本物の湯: '+a('別府温泉','../onsen-beppu.html')+'の一部'];
    if(mono==='doro')return ['hai','happy','灰色がかった白です','泥や粘土をふくむ湯は、乳白色から灰白色に見えます。','本物の湯: 熊本県の'+a('地獄温泉','../onsen-jigoku.html')];
    return ['toumei','normal','まっさらな湯です','1のボタンから、とけているものを、ひとつえらんでください。',''];
  }
  function kekka(){
    var k=moto();
    if(sansei&&!mono)return ['toumei','normal','酸性の湯になりました','色は、まだ変わりません。1のボタンから、とけているものも、ひとつえらんでください。',''];
    if(sansei&&mono!=='s'&&mono!=='fe')return [k[0],'sad','まだ、分かりません','この組み合わせの説明は、出典に見つかっていません。図は、酸性でないときの色のままです。',''];
    return k;
  }
  function kao(n){el.querySelectorAll('.tm-kao').forEach(function(x){x.classList.toggle('on',x.getAttribute('data-kao')===n);});}
  function pochan(col){
    var t0=0;cancelAnimationFrame(raf);shizuku.setAttribute('fill',col);
    function f(ts){
      if(!t0)t0=ts;var t=(ts-t0)/1000,u=t/.36;
      shizuku.setAttribute('opacity',u<1?1:0);if(u<1)shizuku.setAttribute('cy',78+134*u*u);
      for(var i=0;i<wa.length;i++){var v=(t-.36-i*.2)/.85,ok=v>0&&v<1;wa[i].setAttribute('opacity',ok?.95*(1-v):0);if(ok){wa[i].setAttribute('rx',6+30*v);wa[i].setAttribute('ry',1.5+7*v);}}
      if(t<1.6)raf=requestAnimationFrame(f);
    }
    raf=requestAnimationFrame(f);
  }
  function draw(yukkuri,shizukuIro){
    var k=kekka(),c=IRO[k[0]];
    el.querySelectorAll('[data-mono]').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.mono===mono?'true':'false');});
    san.setAttribute('aria-pressed',sansei?'true':'false');sanNo.setAttribute('aria-pressed',sansei?'false':'true');
    go.disabled=!mono||kuki;
    clearTimeout(timer);clearTimeout(timer2);
    var nuru=function(){
      el.classList.toggle('sugu',!yukkuri);
      yu.setAttribute('fill',c[0]);yu.setAttribute('fill-opacity',c[1]);soko.style.opacity=c[2];
      tsubu.setAttribute('opacity',c[3]?1:0);if(c[3])tsubu.setAttribute('fill',c[3]);
    };
    var kaku=function(){T.textContent=k[2];P.innerHTML=nw(k[3]);H.innerHTML=k[4];H.querySelectorAll('a').forEach(function(x){x.href=x.getAttribute('data-u');});kao(k[1]);};
    if(shizuka){nuru();kaku();return;}
    if(yukkuri){nuru();kao('steam');T.textContent='空気にふれています…';P.textContent='';H.innerHTML='';timer=setTimeout(kaku,2300);return;}
    if(shizukuIro){pochan(shizukuIro);timer2=setTimeout(nuru,360);timer=setTimeout(kaku,360);return;}
    nuru();kaku();
  }
  el.querySelectorAll('[data-mono]').forEach(function(b){b.addEventListener('click',function(){var on=mono!==b.dataset.mono;mono=on?b.dataset.mono:'';kuki=false;draw(false,on?SHIZUKU[mono]:'');});});
  san.addEventListener('click',function(){if(sansei)return;sansei=true;kuki=false;draw(false,SHIZUKU.san);});
  sanNo.addEventListener('click',function(){if(!sansei)return;sansei=false;kuki=false;draw(false,'');});
  go.addEventListener('click',function(){kuki=true;draw(true,'');if(window.gtag)gtag('event','yu_tamesu',{mono:mono,sansei:sansei?1:0});});
  document.getElementById('tmModosu').addEventListener('click',function(){mono='';sansei=false;kuki=false;draw(false,'');});
  draw(false,'');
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
