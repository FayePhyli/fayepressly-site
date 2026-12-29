import json, sys
from playwright.sync_api import sync_playwright
B='http://localhost:8788'
# A stand-in for Stripe's script that follows the documented shape: initCheckoutFormSdk → createForm/mount/on, loadActions → runServerUpdate/getSession/confirm
FAKE='''window.__opts=null;window.Stripe=function(pk){window.__pk=pk;return {initCheckoutFormSdk:function(o){window.__sdk=o;var h={};var sid=o.clientSecret.replace('_secret','');
 var session={id:sid,shippingOptions:[],shipping:null};
 window.__emit=function(n,e){return h[n]&&h[n](e)};
 return Promise.resolve({createForm:function(opts){window.__opts=opts||null;return {mount:function(sel){document.querySelector(sel).innerHTML='<div id="fake">[Stripe form]</div>'},on:function(n,f){h[n]=f}}},
  loadActions:function(){return Promise.resolve({type:'success',actions:{getSession:function(){return session},
   runServerUpdate:function(fn){return fn().then(function(r){return fetch('/__session?id='+sid).then(function(x){return x.json()}).then(function(s){session.shippingOptions=Object.values(s.shipping_options).map(function(o){return {displayName:o.shipping_rate_data.display_name,minorUnitsAmount:Number(o.shipping_rate_data.fixed_amount.amount)}});session.shipping={shippingOption:session.shippingOptions[0]};return r})})},
   confirm:function(a){window.__confirmed=(window.__confirmed||0)+1;return Promise.resolve({type:'success'})}}})}})}}};'''
errs=[]
def page_for(ctx):
    p=ctx.new_page(); p.on('pageerror',lambda e:errs.append(str(e))); p.on('console',lambda m: errs.append(m.text) if m.type=='error' and 'favicon' not in m.text and 'fonts.g' not in m.text and 'ERR_' not in m.text else None); return p
def addr(p,a,complete=True): p.evaluate("([a,c])=>window.__emit('change',{status:{shippingAddress:{complete:c}},value:{shippingAddress:{name:'T',address:a}}})",[a,complete]); p.wait_for_timeout(1300)
with sync_playwright() as pw:
    b=pw.chromium.launch(); ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2)
    ctx.route('https://js.stripe.com/**',lambda r:r.fulfill(body=FAKE,content_type='application/javascript'))
    ctx.route('https://fonts.googleapis.com/**',lambda r:r.abort()); ctx.route('https://fonts.gstatic.com/**',lambda r:r.abort())
    p=page_for(ctx)
    # painting page → Collect this work → checkout
    p.goto(B+'/a-current/'); p.wait_for_timeout(800)
    href=p.eval_on_selector('a[data-work="a-current"]','a=>a.getAttribute("href")'); assert href=='/checkout/?work=a-current',href
    p.goto(B+href); p.wait_for_selector('#fake',timeout=8000)
    assert p.text_content('#s-title')=='A Current'; assert '€125' in p.text_content('#s-detail')
    assert p.evaluate('window.__pk')=='pk_test_x'; assert p.evaluate('window.__opts.expressCheckout.paymentMethods.applePay')=='never'
    # pay pressed before an address → refused
    p.evaluate("window.__emit('confirm',{})"); assert not p.evaluate('window.__confirmed'); assert 'delivery address' in p.text_content('#note')
    addr(p,{'country':'ES','postal_code':'28001'}); assert p.text_content('#s-total')=='Delivery €15 · Total €140',p.text_content('#s-total')
    addr(p,{'country':'GB','postal_code':'SW1A 1AA'}); assert p.text_content('#s-total')=='Delivery €29 · Total €154'   # address changed
    addr(p,{'country':'US','state':'CA','postal_code':'90001'}); assert p.text_content('#s-total')=='Delivery €35 · Total €160'
    addr(p,{'country':'ES','postal_code':'35001'}); assert 'faye@phyli.studio' in p.text_content('#note') and p.text_content('#s-total')==''  # Canary Islands
    p.evaluate("window.__emit('confirm',{})"); assert not p.evaluate('window.__confirmed')
    addr(p,{'country':'AU','postal_code':'2000'}); assert p.text_content('#s-total')=='Delivery €42 · Total €167'
    p.screenshot(path='/home/claude/work/repo/tests/checkout.png',full_page=True)
    sid=p.evaluate("window.__sdk.clientSecret.replace('_secret','')")
    # second and third visitors can look at the same painting and the set at the same time
    q=page_for(ctx); q.goto(B+'/checkout/?work=a-current'); q.wait_for_selector('#fake',timeout=8000)
    r=page_for(ctx); r.goto(B+'/checkout/?work=illuminations-set'); r.wait_for_selector('#fake',timeout=8000)
    # first visitor pays
    p.evaluate("window.__emit('confirm',{})"); assert p.evaluate('window.__confirmed')==1
    p.goto(B+'/__pay?id='+sid+'&a='+json.dumps({'country':'AU','postal_code':'2000'})); p.goto(B+'/thank-you/?session_id='+sid); p.wait_for_timeout(1200)
    assert p.text_content('#msg').startswith('Thank you, A Current is officially yours') and 'She will be wrapped' in p.text_content('#note'),p.text_content('#msg'); p.screenshot(path='/home/claude/work/repo/tests/thanks.png')
    # the lookers are stopped: typing an address now says it's gone, and the form is taken away
    addr(q,{'country':'ES','postal_code':'28001'}); assert 'just been spoken for' in q.text_content('#msg') and q.locator('#form-card').is_hidden(), q.text_content('#msg')
    addr(r,{'country':'ES','postal_code':'28001'}); assert 'just been spoken for' in r.text_content('#msg')
    # sold everywhere
    q.goto(B+'/checkout/?work=a-current'); q.wait_for_timeout(1200); assert 'is spoken for' in q.text_content('#msg')
    q.goto(B+'/a-current/'); q.wait_for_timeout(1200); assert q.locator('a[data-work]').count()==0 and q.get_by_text('Spoken for',exact=True).count()==3
    q.goto(B+'/it-branches/'); q.wait_for_timeout(1200); assert q.locator('a[data-work="it-branches"]').count()==2 and q.locator('a[data-work="illuminations-set"]').count()==0   # single still for sale, set gone
    q.goto(B+'/'); q.wait_for_timeout(1500); assert q.locator('[data-work-card="a-current"]').text_content().strip().endswith('Spoken for')
    # abandoned: open then press back → free again
    q.goto(B+'/checkout/?work=prayers-in-neptune'); q.wait_for_selector('#fake'); q.click('#back'); q.wait_for_url('**/prayers-in-neptune/'); q.goto(B+'/checkout/?work=prayers-in-neptune'); q.wait_for_selector('#fake',timeout=8000)
    # unknown work / failed-payment return page
    q.goto(B+'/checkout/?work=nope'); q.wait_for_timeout(1000); assert 'went wrong' in q.text_content('#msg')
    b.close()
print('errors:',errs); print('browser checks passed' if not errs else 'CONSOLE ERRORS')
