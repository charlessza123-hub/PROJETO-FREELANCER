<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data: blob:; script-src 'unsafe-inline'">
<title>Vértice • Fase 02</title>
<style>
body{margin:0;background:#192329;color:#f8f7f3;font:15px system-ui}main{max-width:1400px;margin:auto;padding:2vw 4vw}header,footer,nav{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px}header{margin-bottom:18px}h1{font:bold clamp(26px,4vw,64px) system-ui;letter-spacing:-.055em;margin:0}h1:before{display:inline-block;content:'';width:.21em;height:.72em;background:#ff7337;transform:skew(-20deg);margin-right:.35em}b,figcaption{font:bold clamp(11px,1.35vw,18px) monospace;letter-spacing:.06em}b{color:#ffa574}article{display:grid;grid-template-columns:1fr 1fr;gap:1vw}figure{margin:0;position:relative}img{width:100%;display:block;aspect-ratio:1199/1312;object-fit:contain}figcaption{padding:13px 0}footer{padding-top:15px;border-top:1px solid #687377;color:#e3e8e9;font-size:14px}nav{justify-content:start;margin-top:30px}label,button{cursor:pointer;font:inherit;font-weight:600;padding:9px 14px;color:white;border-radius:4px;background:#38474d;border:none}label{background:#ff8d54;color:#17262b}button:hover,label:hover{filter:brightness(1.1)}
.linhas figure:after{content:'';position:absolute;inset:0 0 auto;aspect-ratio:1199/1312;pointer-events:none;background:linear-gradient(transparent 39.95%,#48ede1 40%,transparent 40.2%,transparent 55.9%,#48ede1 56%,transparent 56.2%,transparent 63.75%,#48ede1 63.85%,transparent 64.05%,transparent 80.35%,#48ede1 80.45%,transparent 80.65%)}
</style>
<main><header><h1>VÉRTICE</h1><b>02 &nbsp; / &nbsp; CABEÇA &nbsp; + &nbsp; CABELO</b></header><article id="pair"><figure><img id="left" src="THREE" alt="Três quartos"><figcaption id="caption">01 &nbsp; / &nbsp; TRÊS QUARTOS</figcaption></figure><figure><img src="FRONT" alt="Render de frente"><figcaption>02 &nbsp; / &nbsp; BLENDER · V03.1</figcaption></figure></article>
<footer><span id="status">Duas vistas da mesma malha · Cores provisórias</span><span>Blender 4.3.2 &nbsp; / &nbsp; Cycles</span></footer>
<nav><button id="before">Antes e depois</button><label for="file">Carregar retrato aprovado</label><input hidden accept="image/png,image/jpeg" id="file" type="file"><button id="toggle">Linhas de comparação</button><button onclick="window.location.reload()">Restaurar vistas</button></nav>
<p>A referência é lida apenas no seu dispositivo. Selecione o retrato frontal de 1199 × 1312 px para compará-lo com a vista frontal.</p></main>
<script>
const $=id=>document.getElementById(id)
$('before').onclick=()=>{
 $('left').src='PREVIOUS'
 $('left').alt='Versão anterior de frente'
 $('caption').textContent='01  /  ANTES · V03'
 $('status').textContent='Mesma câmera e luz · Revisão da cabeça'
 $('file').value=''
}
$('file').onchange=e=>{const f=e.target.files[0];if(!f)return;const url=URL.createObjectURL(f),i=new Image();i.onload=()=>{if(i.width!==1199||i.height!==1312){$('status').textContent='Selecione o retrato original de 1199 × 1312 px.';URL.revokeObjectURL(url);return}
$('left').src=url;$('left').alt='Referência aprovada';$('caption').textContent='01  /  IMAGEM 1 · REFERÊNCIA';$('status').textContent='Comparação frontal · Cores e figurino provisórios'}
i.src=url}
$('toggle').onclick=()=>$('pair').classList.toggle('linhas')
</script></html>
