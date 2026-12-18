from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':1300,'height':1000})
 page.on('pageerror',lambda e: print('error',e))
 page.set_content(Path('Escala.html').read_text())
 page.screenshot(path='Painel.png',full_page=True)
 for n,selector in [(3,'#three'),(2,'#two')]:
  page.click(selector)
  print(page.inner_text('#stats'),page.inner_text('#gaps'),page.inner_text('#alerts'))
  assert page.evaluate('issues.length===0 && slots.flat().filter(s=>s.diff!==0).length===4 && slots[6].slice(-4).every(s=>s.diff===-1)')
  page.check('#extra')
  assert page.evaluate('slots.flat().every(s=>s.diff===0)')
  page.uncheck('#extra')
  with page.expect_download() as ev:page.click('text=Baixar CSV')
  file=Path('Exemplo'+str(n)+'.csv');ev.value.save_as(file)
  assert len(file.read_text().splitlines())==140
  page.locator('select').first.select_option('G')
  assert 'sem folga' in page.inner_text('#alerts')
  page.on('dialog',lambda d:d.accept()) if n==3 else None
  page.click('.reset')
  assert page.inner_text('#alerts')==''
 page.set_viewport_size({'width':390,'height':840})
 assert page.evaluate('document.body.scrollWidth<=390')
 page.click('.days button:first-child');page.click('.bar:first-child')
 assert 'Seg · 05h' in page.inner_text('#tip')
 print('OK')
