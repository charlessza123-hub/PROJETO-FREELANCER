"""Diagrama os três renders no Chromium, sem rede e sem alterar a geometria."""
from playwright.sync_api import sync_playwright
from pathlib import Path
from base64 import b64encode
html="""<!DOCTYPE html><meta charset=utf-8><style>
*{box-sizing:border-box}body{margin:0;background:#eaeae5;color:#243136;font:22px 'DejaVu Sans Mono',monospace}
header{background:#1c272d;color:#fff;display:flex;height:156px;padding:0 66px;align-items:center;justify-content:space-between}
h1{font: bold 80px 'DejaVu Sans';letter-spacing:-5px;margin:0}i{display:inline-block;width:20px;height:55px;background:#ff7539;transform:skew(-19deg);margin-right:24px}
header div{text-align:right;line-height:1.6;letter-spacing:2px}b{color:#ff8a4a}main{height:1280px;position:relative}
figure{margin:0;position:absolute;top:0;width:640px;height:1280px}img{width:100%}
figure:before{content:'';position:absolute;bottom:48px;left:140px;width:360px;height:20px;background:#2228;filter:blur(10px);border-radius:50%;z-index:-1}
figure:nth-of-type(2):before{width:240px;left:200px}
hr{border:none;height:1px;background:#a5acaa;position:absolute;left:134px;right:66px;margin:0}
small{position:absolute;left:28px;font:20px monospace;color:#526060;transform:translateY(-50%)}
footer{display:flex;align-items:center;height:80px;margin:0 66px;border-top:1px solid #abb3af;justify-content:space-between;font-size:21px}
footer span{font-weight:bold;letter-spacing:2px}div.sub{background:#d6dcd9;color:#2b3c3e;padding:22px 66px;display:flex;justify-content:space-between;font:22px 'DejaVu Sans'}
</style><header><h1><i></i>VÉRTICE</h1><div><b>FASE 01 &nbsp; / &nbsp; V02</b><br>OPERADOR DE RESGATE &nbsp; · &nbsp; SILHUETA</div></header><main>"""
for h in [1.82,1.5,1,.5,0]:
 y=640+(0.91-h)*640
 html+=f'<hr style="top:{y}px"><small style="top:{y}px">{h:.2f} m</small>'.replace(f'{h:.2f} m',f'{h:.2f} m'.replace('.',','))
for x,n in zip([90,665,1215],['Frente','Perfil','Costas']):
 data=b64encode(Path(n+'.png').read_bytes()).decode()
 html+=f'<figure style="left:{x}px"><img src="data:image/png;base64,{data}"></figure>'
html+='</main><footer><span>01 &nbsp; / &nbsp; FRENTE</span><span>02 &nbsp; / &nbsp; PERFIL</span><span>03 &nbsp; / &nbsp; COSTAS</span></footer><div class="sub"><span>Estudo de proporções • Cabeça e materiais provisórios</span><span>Blender 4.3.2 &nbsp; / &nbsp; Projeção ortográfica</span></div>'
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':1920,'height':1500})
 page.set_content(html)
 page.screenshot(path='Vertice_v02.jpg',quality=94,full_page=True)
