"""Page chrome for the HTML twin of the deck: styles and the small presenter script."""

CSS = r"""
:root{--navy:#002060;--orange:#E86A16;--ink:#0F172A}
*{box-sizing:border-box}
html,body{margin:0;background:#E9ECF2;font-family:Roboto,Arial,Helvetica,sans-serif;color:#0F172A}
.topbar{position:sticky;top:0;z-index:20;display:flex;align-items:center;gap:14px;padding:8px 18px;
 background:#002060;color:#fff;box-shadow:0 2px 8px rgba(0,0,0,.2)}
.tlogo{height:44px;background:#fff;border-radius:6px;padding:3px 6px}
.ttl{display:flex;flex-direction:column;line-height:1.25;flex:1;min-width:0}
.ttl b{font-size:15px}.ttl span{font-size:12px;opacity:.82;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
nav{display:flex;gap:8px;align-items:center}
nav button{font:inherit;font-size:13px;padding:6px 12px;border-radius:6px;border:1px solid rgba(255,255,255,.45);
 background:transparent;color:#fff;cursor:pointer}
nav button:hover{background:rgba(255,255,255,.12)}
nav button.primary{background:#E86A16;border-color:#E86A16;font-weight:700}
.count{font-size:12px;opacity:.85;margin-right:4px;font-variant-numeric:tabular-nums}
#deck{max-width:1200px;margin:0 auto;padding:22px 18px 30px}
.slide{margin:0 0 26px;scroll-margin-top:72px}
.frame{position:relative;width:100%;aspect-ratio:16/9;overflow:hidden;background:#fff;border-radius:6px;
 box-shadow:0 4px 18px rgba(15,23,42,.14)}
.stage{position:absolute;left:0;top:0;width:10in;height:5.625in;transform-origin:0 0;background:#fff;
 font-family:Roboto,Arial,Helvetica,sans-serif;color:#0F172A}
.el{position:absolute;box-sizing:border-box}
.tx{display:flex;flex-direction:column;white-space:normal;overflow-wrap:break-word}
.tx p{margin:0}
.tx p.b1{padding-left:.17in;text-indent:-.15in}
.tx p.b1::before{content:"\2022";color:#E86A16;display:inline-block;width:.15in;text-indent:0}
.tx p.b2{padding-left:.34in;text-indent:-.15in}
.tx p.b2::before{content:"\2013";color:#64748B;display:inline-block;width:.15in;text-indent:0}
.tx a,.tb a{color:#1D4ED8}
table.tb{border-collapse:collapse;table-layout:fixed;line-height:1.15}
table.tb td{border:1px solid #fff;vertical-align:middle;overflow-wrap:break-word}
.bars .btitle{position:absolute;left:0;right:0;top:0;text-align:center;font-weight:700;color:#002060}
.bars .blab{position:absolute;left:0;display:flex;align-items:center;justify-content:flex-end;text-align:right;
 color:#334155;line-height:1.1}
.bars .bbar{position:absolute}
.bars .bval{position:absolute;display:flex;align-items:center;font-weight:700;color:#334155}
.bars .baxis{position:absolute;border-left:1px solid #CBD5E1}
.live .livebtn{position:absolute;right:.08in;bottom:.08in;font:700 9pt Roboto,Arial,sans-serif;background:#E86A16;
 color:#fff;border:0;border-radius:5px;padding:5px 10px;cursor:pointer;box-shadow:0 2px 6px rgba(0,0,0,.25)}
.live iframe{width:100%;height:100%;border:1px solid #CBD5E1;background:#fff}
.live .livehint{position:absolute;left:.08in;bottom:.08in;font:8pt Roboto,Arial,sans-serif;color:#64748B;
 background:rgba(255,255,255,.92);padding:3px 6px;border-radius:4px}
.vid video{display:block;width:100%;height:100%;background:#020404;border-radius:4px;
 box-shadow:0 2px 10px rgba(15,23,42,.22)}
.notes{display:none;margin-top:8px;padding:10px 14px;background:#fff;border-left:4px solid #E86A16;
 border-radius:4px;font-size:14px;line-height:1.55;color:#334155}
body.shownotes .notes{display:block}
.toc{position:fixed;top:62px;right:12px;z-index:30;display:none;flex-direction:column;max-height:calc(100vh - 84px);
 overflow:auto;width:360px;background:#fff;border-radius:8px;box-shadow:0 10px 30px rgba(0,0,0,.25);padding:8px}
.toc.open{display:flex}
.toc a{padding:5px 8px;font-size:13px;color:#0F172A;text-decoration:none;border-radius:4px}
.toc a:hover{background:#F1F5F9}
.pagefoot{text-align:center;font-size:12px;color:#64748B;padding:0 16px 26px}
body.present{background:#000;overflow:hidden}
body.present .topbar,body.present .pagefoot,body.present .toc{display:none}
body.present #deck{max-width:none;padding:0;margin:0}
body.present .slide{display:none;margin:0}
body.present .slide.cur{display:flex;align-items:center;justify-content:center;width:100vw;height:100vh;flex-direction:column}
body.present .frame{border-radius:0;box-shadow:none;flex:none}
body.present .notes{position:fixed;left:0;right:0;bottom:0;max-height:30vh;overflow:auto;margin:0;opacity:.96}
@media print{
 @page{size:10in 5.625in;margin:0}
 html,body{background:#fff}
 .topbar,.pagefoot,.toc,.notes,.livebtn{display:none!important}
 #deck{max-width:none;padding:0;margin:0}
 .slide{margin:0;break-after:page}
 .frame{width:10in!important;height:5.625in!important;border-radius:0;box-shadow:none}
 .stage{transform:none!important}
}
"""

JS = r"""
(function(){
const slides=[...document.querySelectorAll('.slide')];
const PX=960, PY=540;                       /* 10in x 5.625in at 96 px per inch */
const body=document.body, count=document.getElementById('count');
let cur=0;
function fit(){
  const present=body.classList.contains('present');
  slides.forEach(s=>{
    const f=s.querySelector('.frame'), st=s.querySelector('.stage');
    if(present){
      if(!s.classList.contains('cur')) return;
      const nh=body.classList.contains('shownotes')?Math.min(window.innerHeight*0.3,s.querySelector('.notes').offsetHeight):0;
      const sc=Math.min(window.innerWidth/PX,(window.innerHeight-nh)/PY);
      f.style.width=(PX*sc)+'px'; f.style.height=(PY*sc)+'px'; st.style.transform='scale('+sc+')';
    }else{
      f.style.width=''; f.style.height=''; st.style.transform='scale('+(f.clientWidth/PX)+')';
    }
  });
}
function label(){count.textContent=(cur+1)+' / '+slides.length;}
function show(i){
  cur=Math.max(0,Math.min(slides.length-1,i));
  slides.forEach((s,k)=>s.classList.toggle('cur',k===cur)); label();
  slides.forEach((s,k)=>{ if(k!==cur) s.querySelectorAll('video').forEach(v=>v.pause()); });
  if(body.classList.contains('present')){history.replaceState(null,'','#s'+(cur+1)); fit();}
}
function present(on){
  body.classList.toggle('present',on);
  if(on){show(cur); if(document.documentElement.requestFullscreen) document.documentElement.requestFullscreen().catch(()=>{});}
  else{ if(document.fullscreenElement) document.exitFullscreen(); slides.forEach(s=>s.classList.remove('cur')); fit(); slides[cur].scrollIntoView(); }
  fit();
}
document.getElementById('btnPresent').onclick=()=>present(true);
document.getElementById('btnNotes').onclick=()=>{body.classList.toggle('shownotes'); fit();};
document.getElementById('btnToc').onclick=()=>document.getElementById('toc').classList.toggle('open');
document.querySelectorAll('.toc a').forEach((a,i)=>a.addEventListener('click',()=>{cur=i; label(); document.getElementById('toc').classList.remove('open');}));
document.addEventListener('keydown',e=>{
  const p=body.classList.contains('present');
  if(e.key==='p'||e.key==='P'){present(!p);return;}
  if(e.key==='n'||e.key==='N'){body.classList.toggle('shownotes');fit();return;}
  if(e.key==='l'||e.key==='L'){document.getElementById('toc').classList.toggle('open');return;}
  if(!p) return;
  if(e.target.tagName==='VIDEO' && [' ','k','K'].includes(e.key)) return;   /* play/pause, not next slide */
  if(['ArrowRight','ArrowDown','PageDown',' ','Enter'].includes(e.key)){e.preventDefault();show(cur+1);}
  else if(['ArrowLeft','ArrowUp','PageUp','Backspace'].includes(e.key)){e.preventDefault();show(cur-1);}
  else if(e.key==='Home'){show(0);}
  else if(e.key==='End'){show(slides.length-1);}
  else if(e.key==='Escape'){present(false);}
});
document.addEventListener('fullscreenchange',()=>{ if(!document.fullscreenElement && body.classList.contains('present')) present(false); });
document.addEventListener('click',e=>{
  if(!body.classList.contains('present')) return;
  if(e.target.closest('a,button,iframe,video,.live,.vid,.notes')) return;
  show(cur+(e.clientX<window.innerWidth/4?-1:1));
});
const io=new IntersectionObserver(es=>es.forEach(en=>{
  if(en.isIntersecting && !body.classList.contains('present')){cur=slides.indexOf(en.target); label();}
}),{threshold:0.55});
slides.forEach(s=>io.observe(s));
function bindLive(box){
  const shot=box.innerHTML;
  box.querySelector('.livebtn').onclick=ev=>{
    ev.stopPropagation();
    box.innerHTML='<iframe src="'+box.dataset.live+'" title="Live demo of the pipeline"></iframe>'+
      '<span class="livehint">Blank? Start the app first: <b>streamlit run app.py</b> (repo root), then click again.</span>'+
      '<button class="livebtn" type="button">&#10005; Back to the recorded run</button>';
    box.querySelector('.livebtn').onclick=e2=>{e2.stopPropagation(); box.innerHTML=shot; bindLive(box);};
  };
}
document.querySelectorAll('.live').forEach(bindLive);
/* embedded video: base64 in an inert <script> -> blob: URL (seekable, no server needed) */
function loadVideos(){
  document.querySelectorAll('video[data-b64]').forEach(v=>{
    const src=document.getElementById(v.dataset.b64); if(!src) return;
    fetch('data:video/mp4;base64,'+src.textContent.trim()).then(r=>r.blob())
      .then(b=>{ v.src=URL.createObjectURL(b); v.preload='metadata'; }).catch(()=>{});
    const cc=v.dataset.cc && document.getElementById(v.dataset.cc);
    if(cc){
      const ta=document.createElement('textarea'); ta.innerHTML=cc.textContent;   /* un-escape */
      const t=document.createElement('track');
      t.kind='captions'; t.srclang='en'; t.label='English';
      t.src=URL.createObjectURL(new Blob([ta.value],{type:'text/vtt'}));
      v.appendChild(t);
    }
  });
}
window.addEventListener('load',()=>setTimeout(loadVideos,300));
window.addEventListener('resize',fit); window.addEventListener('load',fit);
if(document.fonts) document.fonts.ready.then(fit);
const m=location.hash.match(/^#s(\d+)$/); if(m){cur=+m[1]-1; label();}
fit();
})();
"""
