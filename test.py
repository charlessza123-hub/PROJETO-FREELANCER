from playwright.sync_api import sync_playwright
import re
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=b.new_page(viewport={'width':1440,'height':1024},device_scale_factor=1.5)
 p.set_default_timeout(3500)
 p.on('pageerror',lambda e:print(e))
 p.goto('http://127.0.0.1:3000')
 p.wait_for_selector('article')
 def snap(n):
  p.wait_for_timeout(450);assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');p.screenshot(path='entries/'+n+'.png')
 def click(x):p.get_by_role('button',name=x,exact=True).first.click()
 def state():return p.evaluate('fetch("/api").then(r=>r.json())')
 snap('01-market')
 for a in ['Sweet Strawberries','Whole Milk','Red Apples','Free Range Eggs','Beef Steak']:click('Add '+a)
 p.evaluate('scrollTo(0,0)');p.locator('header .green').click();snap('02-cart')
 click('Checkout');p.fill('[name=customer]','Jamie Taylor');p.fill('[name=address]','132 Oak Street, Portland, OR 97204');snap('03-checkout')
 p.locator('form .green').click();p.wait_for_selector('.order')
 assert state()['products'][0]['stock']==25
 click('Admin');snap('04-admin')
 p.locator('.order select').first.select_option(label='Mia');p.wait_for_selector('.order .s1');p.wait_for_timeout(400)
 click('Driver');snap('05-driver')
 click('Start delivery');p.wait_for_selector('.s2')
 click('Shop');click('Orders');snap('06-tracking')
 p.set_viewport_size({'width':390,'height':844})
 click('Shop');snap('07-mobile');click('Driver');snap('08-route')
 click('Confirm cash received & deliver');p.wait_for_timeout(500);click('Earnings');snap('09-earnings')
 assert state()['orders'][0]['status']=='Delivered'
 click('Admin');click('Products');click('Edit product');p.fill('[name=stock]','10');click('Save product');p.wait_for_timeout(400)
 assert state()['products'][0]['stock']==10
 p.reload();p.wait_for_selector('article');assert state()['orders'][0]['id']==1048
 for width in [320,375,430,768,1024,1440]:
  p.set_viewport_size({'width':width,'height':900})
  for role in ['Driver','Admin','Shop']:
   click(role);assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,role)
  assert p.evaluate('Array.from(document.querySelectorAll(".cats button")).every(x=>x.scrollWidth<=x.clientWidth+1)'),width
 print('passed')
