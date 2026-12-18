"""Monta e testa o comparador local. Grava no disco apenas a prancha de renders."""
from playwright.sync_api import sync_playwright
from pathlib import Path
from base64 import b64encode
import os
html=Path('comparador.tpl').read_text()
for key,n in [('THREE','Tres_quartos'),('FRONT','Frente')]:
 html=html.replace(key,'data:image/jpeg;base64,'+b64encode(Path(n+'.jpg').read_bytes()).decode())
Path('Comparar.html').write_text(html)
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':1200,'height':1100},device_scale_factor=1.55)
 page.set_content(html)
 assert page.evaluate('Array.from(document.images).every(im=>im.naturalWidth>900)')
 def capture():
  h=page.locator('footer').bounding_box()
  return page.screenshot(type='jpeg',quality=93,clip=dict(x=0,y=0,width=1200,height=h['y']+h['height']+21))
 Path('Vertice_v03.jpg').write_bytes(capture())
 if os.getenv('RETRATO'):
  page.set_viewport_size({'width':820,'height':920})
  page.locator('#file').set_input_files(os.environ['RETRATO'])
  page.get_by_text('01  /  IMAGEM 1 · REFERÊNCIA').wait_for(timeout=4000)
  page.locator('#left').evaluate('img=>img.decode()')
  page.locator('#toggle').click()
  assert page.locator('.linhas').count()==1
  page.locator('#toggle').click()
  print(b64encode(capture()).decode())
