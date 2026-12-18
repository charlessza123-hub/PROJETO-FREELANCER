<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data: blob:; script-src 'unsafe-inline'">
<title>Vértice · Estudo de retrato 03.2</title>
<style>section{padding:0 clamp(0px,calc(4vw - 18px),32px) 6px;background:#111718}h1{padding-left:5px} 
*{box-sizing:border-box}
:root{color-scheme:dark;--c:#ff8754;--line:#384044;--sub:#c4c9c8}
body{margin:0;color:#f5f4ef;background:#111718;font:16px system-ui,sans-serif}
main{width:min(100%,1270px);margin:auto;padding:0 clamp(14px,3.2vw,44px)}
header,footer,nav,figcaption,.row{display:flex;align-items:center;justify-content:space-between;gap:10px}
header{padding:24px 0 20px}h1{display:flex;align-items:center;gap:.23em;font:bold clamp(24px,3.3vw,44px)/1 system-ui;margin:0;letter-spacing:-.06em}
h1:before{content:"";height:.76em;width:.19em;transform:skew(-18deg);background:var(--c)}
header span,b,small{font:600 clamp(10px,1.2vw,14px) ui-monospace,monospace;letter-spacing:.065em;text-transform:uppercase}
header span{color:var(--c);text-align:right}article{display:grid;grid-template-columns:1fr 1fr;gap:12px}
figure{margin:0;min-width:0}.frame{position:relative;overflow:hidden;background:#242929;aspect-ratio:5/6}img{height:100%;width:100%;object-fit:cover;display:block}
figcaption{padding:15px 0}small{color:#a7b3b3}b em{font-style:normal;color:var(--c);margin-right:10px}
footer{border-top:1px solid var(--line);padding:14px 0 21px;color:var(--sub);font-size:14px}
nav{justify-content:flex-start;flex-wrap:wrap;margin-top:4px}
button,label{appearance:none;border:1px solid #536063;color:inherit;font:600 14px system-ui;cursor:pointer;padding:11px 16px;background:#1a2224;border-radius:6px}
button[aria-pressed=true],label[aria-pressed=true]{color:#101414;background:var(--c);border-color:var(--c)}button:hover,label:hover{border-color:var(--c)}
p{color:var(--sub);line-height:1.5;font-size:14px;margin-bottom:30px}
.close img{transform-origin:50% 36%;transform:scale(1.85)}
#left[data-kind=before],#left[data-kind=ref]{object-position:50% 50%}
.close #left[data-kind=before],.close #left[data-kind=ref]{transform-origin:50% 45%;transform:scale(1.6)}
@media(max-width:650px){article{gap:6px}small{display:none}footer{font-size:11px}figcaption{padding:10px 0}b em{margin-right:4px}nav{gap:6px}button,label{font-size:13px;padding:9px}header{padding:17px 0}.close{grid-template-columns:1fr}.close .frame{aspect-ratio:1.6}.close img{object-position:50% 32%}}

#pair.body{grid-template-columns:5fr 3fr}
.body figure:first-child{order:2}
.body figure:first-child .frame{aspect-ratio:1/2}
.body #left{object-fit:contain}
.body figure:nth-child(2) b em{font-size:0}
.body figure:first-child b em{font-size:0}
.body small{font-size:11px}
button:disabled{opacity:.5;cursor:default}
@media(max-width:650px){.body small{display:none}.body figcaption b{letter-spacing:0;font-size:9px}}
</style>
<main>
<section>
<header><h1>VÉRTICE</h1><span>Fase 02 &nbsp; / &nbsp; Retrato</span></header>
<article id="pair">
<figure><div class="frame"><img id="left" src="@@SIDE@@" alt="Retrato em três quartos" data-kind="side"></div><figcaption><b><em>01</em><span id="label">Três quartos</span></b><small id="note">v03.2</small></figcaption></figure>
<figure><div class="frame"><img src="@@FRONT@@" alt="Novo retrato frontal com luz lateral"></div><figcaption><b><em>02</em>Frente</b><small>v03.2</small></figcaption></figure>
</article>
<footer><span id="caption">95 mm &nbsp; / &nbsp; f/4 &nbsp; / &nbsp; Foco nos olhos</span><span>Cycles &nbsp; · &nbsp; AgX</span></footer>
</section>
<nav aria-label="Modos de comparação">
<button id="side" aria-pressed="true">Dois ângulos</button><button id="body" aria-pressed="false">Corpo inteiro</button><button id="before" aria-pressed="false">Antes e depois</button>
<button id="ref" aria-pressed="false">Carregar Imagem 1</button><input type="file" id="pick" hidden accept="image/jpeg,image/png">
<button id="detail" aria-pressed="false">Ampliar o rosto</button></nav>
<p id="help" role="status">Use o retrato aprovado de 1199 × 1312 px para conferir os traços. Ele é lido apenas neste dispositivo. A perspectiva e o enquadramento mudaram entre as versões.</p>
</main><script>
const el=id=>document.getElementById(id),left=el('left')
const data={body:['@@BODY@@','Corpo inteiro','Estudo','Mesma câmera de 95 mm  /  Mesma luz'],side:[left.src,'Três quartos','v03.2','95 mm  /  f/4  /  Foco nos olhos'],before:['@@OLD@@','Antes','v03.1','Ortográfica  /  Perspectiva de 95 mm']}
const help=el('help').textContent
function mode(key){
 if(key==='body' && el('pair').classList.contains('close')) el('detail').click()
 el('pair').classList.toggle('body',key==='body')
 el('detail').disabled=key==='body'
 const [src,title,tag,caption]=data[key]
 left.alt=title
 left.src=src
 left.dataset.kind=key
 el('label').textContent=title
 el('note').textContent=tag
 el('caption').textContent=caption
 el('help').textContent=help
 for(const k of ['side','body','before','ref'])el(k).setAttribute('aria-pressed',String(key===k))
}
for(const k of ['side','body','before'])el(k).onclick=()=>mode(k)
el('detail').onclick=()=>{
 const close=el('pair').classList.toggle('close')
 el('detail').textContent=close?'Ver enquadramento inteiro':'Ampliar o rosto'
 el('detail').setAttribute('aria-pressed',String(close))
}
el('ref').onclick=()=>{if(data.ref&&left.dataset.kind!=='ref')mode('ref');else el('pick').click()}
el('pick').onchange=async e=>{
 const file=e.target.files[0]
 if(!file)return
 const url=URL.createObjectURL(file),pic=new Image()
 pic.src=url
 try{
  await pic.decode()
  if(pic.naturalWidth!==1199||pic.naturalHeight!==1312)throw Error()
  if(data.ref)URL.revokeObjectURL(data.ref[0])
  data.ref=[url,'Imagem 1','Referência','Referência frontal  /  Retrato 3D']
  mode('ref')
  el('ref').textContent='Imagem 1'
 }catch{URL.revokeObjectURL(url);el('help').textContent='Selecione o retrato original de 1199 × 1312 px.'}
 e.target.value=''
}
</script></html>
