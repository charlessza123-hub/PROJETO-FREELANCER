import base64
def embed(path):return 'data:image/png;base64,'+base64.b64encode(Path('entries/'+path+'.png').read_bytes()).decode()
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=b.new_page(viewport={'width':1600,'height':1080},device_scale_factor=1.5)
 for i,(title,caption,left,right) in enumerate([
 ('Groceries, from cart to doorstep.','FreshGo   /   Customer store   +   inventory   +   delivery','01-market','07-mobile'),
 ('One order, three connected views.','Order #FG1048   /   The manager assigns Mia. She starts the trip and the customer sees the update.','04-admin','08-route'),
 ('Every delivery counts.','Driver portal   /   Completing order #FG1048 adds $5.50 to Mia’s earnings, bringing her total to $22.00.','05-driver','09-earnings')]):
  p.goto('http://127.0.0.1:3000/')
  p.wait_for_selector("article")
  p.set_content(f"""<style>
 @font-face{{font-family:display;src:url(/serif.woff2)}}
 @font-face{{font-family:dm;src:url(/sans.woff2)}}
 body{{background:#0c3d30;color:#f8fff5;font:24px dm;margin:0;padding:52px 72px}}
 h1{{font:580 70px display;letter-spacing:-3px;margin:0 0 10px}}
 p{{color:#c9ebbb;margin:0}}
 img{{border-radius:22px;position:absolute;left:72px;top:213px;width:1100px;box-shadow:0 25px 65px #00190d66}}
 img+img{{left:auto;right:72px;width:345px;border:9px solid #13271f;outline:2px solid #92a297;border-radius:44px;top:234px}}
 footer{{position:absolute;bottom:32px;font:600 16px dm;letter-spacing:3px;color:#b7d6c8}}
 </style><h1>{title}</h1><p>{caption}</p><img src="{embed(left)}"><img src="{embed(right)}"><footer>FRESHGO &nbsp; / &nbsp; WORKING DEMO &nbsp; · &nbsp; 0{i+1} OF 03</footer>""")
  p.evaluate('document.fonts.ready');p.wait_for_timeout(450)
  assert p.evaluate('Array.from(document.images).every(i=>i.naturalWidth>0)')
  p.screenshot(path=f'entries/Board-{i+1}.png')
