from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/google-chrome')
 for width,height in [(390,844),(1440,900)]:
  p=b.new_page(has_touch=True,viewport={'width':width,'height':height})
  errors=[]
  p.on('pageerror',lambda e: errors.append(str(e)))
  p.set_default_timeout(7000)
  p.goto(Path('index.html').resolve().as_uri())
  print(width, 'load ms', p.evaluate("performance.getEntriesByType('navigation')[0].duration"))
  assert p.locator('#list button:disabled').count()==7
  assert p.locator('a[href*="amazon.com/s?"]').count()==0
  for item in p.evaluate("products.map(({id,name}) => ({id,name}))"):
   hot=p.locator('#'+item['id'])
   hot.scroll_into_view_if_needed()
   hot.focus()
   hot.press('Enter')
   assert p.locator('#card').is_visible()
   assert p.locator('#name').inner_text()==item['name']
   assert p.locator('#buy button:disabled').count()==1
   assert hot.get_attribute('aria-expanded')=='true'
   p.keyboard.press('Escape')
   assert p.locator('#card').is_hidden()
   assert hot.get_attribute('aria-expanded')=='false'
  p.reload()
  p.screenshot(path=f'Kitchen-{width}.png')
  p.goto(p.url+'#edit')
  p.locator('input[type=url]').first.fill('https://example.org/test?tag=sample')
  p.on('dialog',lambda d:d.accept())
  with p.expect_download(timeout=5000) as d:
   p.locator('button',has_text='Download HTML').click()
  d.value.save_as('tmp-test.html')
  external=[]
  p.on('request',lambda req:external.append(req.url) if req.url.startswith(('https:', 'http:')) else None)
  p.context.set_offline(True)
  p.goto(Path('tmp-test.html').resolve().as_uri())
  assert p.locator('#list button:disabled').count()==6
  assert p.locator('#list a.action').get_attribute('href')=='https://example.org/test?tag=sample'
  link=p.locator('#list a.action')
  assert link.count()==1 and link.get_attribute('target')=='_blank'
  assert {'sponsored','noopener','noreferrer'} <= set(link.get_attribute('rel').split())
  for i,item in enumerate(p.evaluate("products.map(({id,name}) => ({id,name}))")):
   # Clipped <use> spans the entire photo. Tap the visible SVG marker.
   p.locator('#'+item['id']+' .dot').tap()
   p.locator('#card').wait_for(state='visible')
   assert p.locator('#name').inner_text()==item['name']
   if i==0:
    assert p.locator('#buy a').get_attribute('href')==link.get_attribute('href')
   p.keyboard.press('Escape')
   p.locator('#card').wait_for(state='hidden')
  print(width,'PASS offline touch')
  assert not external,external
  assert not errors,errors
  p.close()
  print(width,'PASS')
 b.close()
