# Turns the built static site (/home/claude/work/site) into repo/site with the new checkout wired in.
import re, os, shutil, sys
SRC='/home/claude/work/site'; OUT='/home/claude/work/repo/site'
LINKS={'bJe5kD2etb5M6L9b4w6Na00':'something-in-me-began-to-move','8x214n7yNb5M8Th4G86Na01':'sensed-before-named','28EbJ17yN3Dkd9x8Wo6Na02':'a-current',
'5kQ28r1apa1Ic5tb4w6Na03':'it-branches','4gMbJ19GV7TAd9x8Wo6Na04':'trust-the-rising-of-the-sun','28E8wPf1f8XE0mL3C46Na05':'half-of-how-living-things-grow',
'eVq7sL7yN8XE6L91tW6Na06':'planted-in-the-dark','eVq5kD6uJgq6b1p2y06Na07':'illuminations-set','6oUbJ1aKZgq6c5t3C46Na08':'prayers-in-neptune',
'bJeaEXbP36Pw8Th5Kc6Na09':'running-into-dreams','00w00j3ix5Ls2uTegI6Na0a':'signed-in-space','fZueVd06lehYd9x5Kc6Na0b':'she-comes-out-for-some-people'}
SOLD_WORD='Spoken for'
if os.path.exists(OUT): shutil.rmtree(OUT)
shutil.copytree(SRC,OUT)

AVAIL='''<script>
(function(){fetch('/api/availability').then(function(r){return r.json()}).then(function(d){var w=d.works||{};
document.querySelectorAll('a[data-work]').forEach(function(a){if(w[a.dataset.work]!=='sold')return;var s=document.createElement('span');s.textContent='%s';s.style.cssText=a.style.cssText+';color:#e3b7b0;cursor:default';a.replaceWith(s)});
document.querySelectorAll('[data-work-price]').forEach(function(e){if(w[e.dataset.workPrice]==='sold')e.innerHTML=e.textContent.replace(/\\u20ac\\d+/,'<span style="color:#e3b7b0">%s</span>')});
document.querySelectorAll('[data-work-card]').forEach(function(a){if(w[a.dataset.workCard]!=='sold')return;var s=document.createElement('span');s.textContent='%s';s.style.cssText='font-size:10px;letter-spacing:.24em;text-transform:uppercase;color:#e3b7b0';a.appendChild(s)});
}).catch(function(){})})();
</script>
''' % (SOLD_WORD,SOLD_WORD,SOLD_WORD)

NOTE_OLD=re.compile(r'Delivery is to Spain and the EU, or free collection in Palma\.<br>Outside the EU\? Write to me at (<a href="mailto:faye@phyli\.studio"[^>]*>faye@phyli\.studio</a>) and I’ll send you a personal payment link with an accurate delivery quote\.')
NOTE_NEW=r'Every painting is wrapped by me in Mallorca and sent flat, with a signed certificate to prove she’s the real thing.<br><br>I post to Spain, the UK, most of Europe, the US, Canada and Australia. Tracked delivery works itself out at checkout, once it knows where you live.<br><br>Live somewhere else? Write to me at \1. I like a challenge.<br><br>Customs may want a word, and possibly more of your money, for international orders. That part is between you and them.'
BIO_OLD=re.compile(r'<div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 8px">.*?</figure>\s*</div>',re.S)
BIO_NEW='<img src="/assets/bio-window.jpg" alt="Faye Pressly sitting in a stone window in Mallorca, eyes closed, in a white linen shirt" loading="lazy" style="display: block; width: 100%; height: auto">'
shutil.copy('/home/claude/work/bio/window.jpg',OUT+'/assets/bio-window.jpg')
COLLECT=[('Each painting is an original, made by hand and signed by me.','Each painting is an original, made by hand and signed by me. There’s only one of each.'),
 ('Once collected, it will remain here as part of the archive.','Once she’s spoken for, her picture stays here in the archive.')]
RENAME=__import__('json').load(open('/home/claude/work/illum/rename.json'))
RENAME['a7e83df377c1.mp4']='reel-voice.mp4'
for fn in os.listdir('/home/claude/work/illum/out'): shutil.copy('/home/claude/work/illum/out/'+fn,OUT+'/assets/'+fn)
shutil.copy('/home/claude/work/reel/out/reel-voice.mp4',OUT+'/assets/reel-voice.mp4')
for old in RENAME:
    if os.path.exists(OUT+'/assets/'+old): os.remove(OUT+'/assets/'+old)
count={'links':0,'note':0,'sent':0}
for root,_,files in os.walk(OUT):
    for f in files:
        if f!='index.html' and f!='404.html': continue
        p=os.path.join(root,f); s=open(p).read()
        def link(m):
            count['links']+=1; return f'href="/checkout/?work={LINKS[m.group(1)]}" data-work="{LINKS[m.group(1)]}"'
        for o,n in RENAME.items(): s=s.replace('/assets/'+o,'/assets/'+n)
        s=re.sub(r'href="https://buy\.stripe\.com/([A-Za-z0-9]+)"',link,s)
        s,n=NOTE_OLD.subn(NOTE_NEW,s); count['note']+=n
        s,n=re.subn(r'Delivery added at checkout\.','Tracked delivery calculated at checkout.',s); count['sent']+=n
        # gallery: tag price labels and cards so sold work can be marked
        for slug in set(LINKS.values()):
            s=re.sub(r'<span>(\d+ × \d+ cm · €\d+)</span>(\s*<a href="/%s/")'%slug, r'<span data-work-price="%s">\1</span>\2'%slug, s)
            s=re.sub(r'(<a href="/%s/" style="display: ?flex[^>]*)>'%slug, r'\1 data-work-card="%s">'%slug, s)
        s=re.sub(r'(data-work-card="[a-z-]+">\s*<span[^>]*><img [^>]*style="display: block; width: 100%; height: auto)"', r'\1; aspect-ratio: 5 / 7; object-fit: cover"', s)
        s=re.sub(r'(<a href="/[a-z-]+/"[^>]*) data-work-card="([a-z-]+)">((?:(?!</a>).)*?)<span style="margin: 0 5%; font-size: 12.5px; letter-spacing: 0.08em">(A3 · €\d+)</span>', r'\1>\3<span data-work-price="\2" style="margin: 0 5%; font-size: 12.5px; letter-spacing: 0.08em">\4</span>', s, flags=re.S)
        if f=='index.html' and root==OUT or f=='404.html':
            s,n=BIO_OLD.subn(BIO_NEW,s); assert n==1,('bio',p)
        if (f=='index.html' and root==OUT) or f=='404.html':
            for old,new in COLLECT:
                assert s.count(old)==1,(old,p); s=s.replace(old,new)
        assert 'buy.stripe.com' not in s and 'free collection' not in s, p
        s=s.replace('</body>',AVAIL+'</body>')
        open(p,'w').write(s)
print(count)

HEAD='''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s · Faye Pressly</title>
<meta name="robots" content="noindex">
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#40462a">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Spectral:ital,wght@0,400;1,400&display=swap" rel="stylesheet">
<style>
html,body{margin:0;background:#40462a}
.ground{min-height:100vh;background:#40462a url(/assets/134c4b7702fd.jpg);background-size:512px;color:#f2efe9;font-family:'IBM Plex Mono',monospace}
.wrap{max-width:560px;margin:0 auto;padding:0 20px 96px}
a{color:#f2efe9}a:hover{color:#e3b7b0}
.top{padding:8px 8px;display:flex;justify-content:space-between;align-items:center;font-size:11px;text-transform:uppercase}
.top a{padding:14px 0}
.serif{font-family:'Spectral',serif;font-size:16px;line-height:1.55}
.small{font-size:11.5px;line-height:1.8;letter-spacing:.06em}
.card{background:#f4f1ea;color:#2a241c;padding:18px;box-shadow:0 18px 34px rgba(0,0,0,.4)}
.sum{display:flex;gap:16px;align-items:center;margin:18px 0 22px}
.sum img{width:84px;height:auto;display:block;padding:5px 5px 8px;background:#f4f1ea;box-shadow:0 10px 24px rgba(0,0,0,.35)}
.msg{margin:28px 8px;text-align:center}
[hidden]{display:none!important}
</style>
%s
</head>
<body>
<div class="ground"><div class="wrap">
<div class="top"><a href="/" style="letter-spacing:.42em;text-decoration:none">Faye Pressly</a><a id="back" href="/" style="letter-spacing:.2em;text-underline-offset:6px">Back to the painting</a></div>
'''
CHECKOUT=HEAD%('Collect','<script src="https://js.stripe.com/endive/stripe.js"></script>')+'''
<div id="summary" class="sum" hidden>
<img id="s-img" alt="">
<div><div id="s-title" class="serif" style="font-style:italic"></div><div id="s-detail" class="small"></div><div style="font-family:'Spectral',serif;font-style:italic;font-size:14px;line-height:1.7">Unframed</div><div id="s-total" class="small" style="opacity:.85"></div></div>
</div>
<p id="msg" class="msg serif">One moment.</p>
<p id="note" class="msg small" hidden></p>
<div id="form-card" class="card" hidden><div id="checkout-form"></div></div>
<p id="foot" class="msg small" style="opacity:.85" hidden>Tracked delivery is calculated from your address. International orders may be subject to local customs charges and import taxes.</p>
</div></div>
<script>
(function(){
var $=function(i){return document.getElementById(i)}, eur=function(c){return '\\u20ac'+(c%100?(c/100).toFixed(2):c/100)};
var work=new URLSearchParams(location.search).get('work')||'', sessionId=null, deliveryReady=false, lastKey='', wantedPay=false, busy=false, pending=null, price=0;
function say(t,note){$('msg').textContent=t;$('msg').hidden=!t;$('note').innerHTML=note||'';$('note').hidden=!note}
var MAIL='<a href="mailto:faye@phyli.studio">faye@phyli.studio</a>';
$('back').addEventListener('click',function(e){ if(!sessionId)return; e.preventDefault(); var go=function(){location.href=$('back').href};
  fetch('/api/session',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({session_id:sessionId}),keepalive:true}).then(go,go); });
fetch('/api/checkout',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({work:work})}).then(function(r){return r.json().then(function(d){return {ok:r.ok,d:d}})}).then(function(res){
  var d=res.d;
  if(!res.ok){
    if(d.error==='sold') return say('This one is spoken for.','<a href="/">See the other paintings</a>');
    if(d.error==='reserved') return say('Someone is in the middle of collecting this one.','If they change their mind it will be free again within half an hour. Or write to me at '+MAIL+'.');
    return say('Something went wrong on my side.','Nothing has been charged. Please try again, or write to me at '+MAIL+'.');
  }
  sessionId=d.session_id; price=d.work.price; $('back').href=d.work.page;
  $('s-img').src=d.work.img; $('s-img').alt=d.work.title; $('s-title').textContent=d.work.title; $('s-detail').textContent=d.work.detail+' \\u00b7 '+eur(price); $('summary').hidden=false;
  return start(d);
}).catch(function(){say('Something went wrong on my side.','Nothing has been charged. Please try again, or write to me at '+MAIL+'.')});

function start(d){
  var stripe=Stripe(d.publishable_key);
  var appearance={variables:{colorPrimary:'#40462a',colorText:'#2a241c',colorBackground:'#ffffff',borderRadius:'2px',fontFamily:'IBM Plex Mono, ui-monospace, monospace',fontSizeBase:'15px'}};
  return Promise.resolve(stripe.initCheckoutFormSdk({clientSecret:d.client_secret,appearance:appearance})).then(function(checkout){
    var form;
    // Apple Pay, Google Pay and Link take the address inside the wallet and would skip the delivery calculation, so they are off.
    var tries=[{applePay:'never',googlePay:'never',link:'never',paypal:'never',amazonPay:'never',klarna:'never'},{applePay:'never',googlePay:'never',link:'never'},{applePay:'never',googlePay:'never'}];
    for(var i=0;i<tries.length&&!form;i++){try{form=checkout.createForm({expressCheckout:{paymentMethods:tries[i]}})}catch(e){console.warn('express option set '+i+' refused',e)}}
    if(!form) form=checkout.createForm();
    form.mount('#checkout-form'); say(''); $('form-card').hidden=false; $('foot').hidden=false;
    return checkout.loadActions().then(function(lr){
      if(lr.type!=='success') return say('The payment form could not load.','Please refresh the page, or write to me at '+MAIL+'.');
      var actions=lr.actions;
      function update(addr,key){
        if(busy){pending=[addr,key];return}
        busy=true; deliveryReady=false; $('s-total').textContent='Calculating delivery\\u2026'; $('note').hidden=true;
        actions.runServerUpdate(function(){
          return fetch('/api/shipping',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({checkout_session_id:actions.getSession().id,shipping_details:addr})}).then(function(r){return r.json()}).then(function(j){ if(j.type==='error') throw new Error(j.message); return j });
        }).then(function(){ deliveryReady=true; lastKey=key; total(actions); if(wantedPay){wantedPay=false;say('','Delivery has been added. Please check the total, then press Pay again.')} },function(err){ lastKey=''; $('s-total').textContent=''; say('',(err&&err.message&&err.message.indexOf('faye@')>-1)?err.message.replace('faye@phyli.studio',MAIL):'Delivery could not be calculated. Please check the address, or write to me at '+MAIL+'.'); })
        .then(function(){ busy=false; if(pending){var p=pending;pending=null;update(p[0],p[1])} });
      }
      form.on('change',function(ev){
        var st=ev.status&&ev.status.shippingAddress, v=ev.value&&ev.value.shippingAddress;
        if(!st||!st.complete||!v){ deliveryReady=false; lastKey=''; $('s-total').textContent=''; return }
        var a=v.address||v, key=[a.country,a.state,a.postal_code||a.postalCode].join('|');
        if(key!==lastKey) update(v,key);
      });
      form.on('confirm',function(ev){
        if(busy){wantedPay=true;return say('','One moment, delivery is being calculated.')}
        if(!deliveryReady) return say('','Please complete your delivery address first so delivery can be calculated.');
        $('note').hidden=true;
        Promise.resolve(actions.confirm({formConfirmEvent:ev})).catch(function(e){console.error(e)});
      });
    });
  });
}
function total(actions){
  try{ var s=actions.getSession(), o=s.shippingOptions||[], sel=(s.shipping&&s.shipping.shippingOption)||o[0];
    if(o.length===1&&sel&&typeof sel.minorUnitsAmount==='number') $('s-total').textContent='Delivery '+eur(sel.minorUnitsAmount)+' \\u00b7 Total '+eur(price+sel.minorUnitsAmount);
    else $('s-total').textContent='';
  }catch(e){$('s-total').textContent=''}
}
})();
</script>
</body>
</html>
'''
THANKS=HEAD%('Thank you','')+'''
<p id="msg" class="msg serif" style="margin-top:96px">One moment.</p>
<p id="note" class="msg small"></p>
</div></div>
<script>
(function(){
var $=function(i){return document.getElementById(i)}, id=new URLSearchParams(location.search).get('session_id')||'';
$('back').textContent='All paintings';
fetch('/api/session?session_id='+encodeURIComponent(id)).then(function(r){return r.json()}).then(function(d){
  if(d.status==='complete'&&d.payment_status==='paid'){ $('msg').textContent='Thank you, '+(d.title||'your painting')+' is officially yours 💕'; $('note').innerHTML=(d.plural?'They will be wrapped with care in Mallorca and I will write to you personally when they\u2019re on their way.':'She will be wrapped with care in Mallorca and I will write to you personally when she\u2019s on her way.')+' Your receipt is in your inbox.<br><br>Faye, with Love x'; }
  else if(d.status==='complete'){ $('msg').textContent='Thank you. Your payment is being confirmed.'; $('note').textContent='I\\u2019ll write to you as soon as it clears.'; }
  else if(d.status==='open'){ $('msg').textContent='That payment didn\\u2019t go through.'; $('note').innerHTML='Nothing has been taken. <a href="'+(d.page||'/')+'">Go back to the painting</a> to try again.'; }
  else { $('msg').textContent='This checkout has closed.'; $('note').innerHTML='Nothing has been taken. <a href="/">See the paintings</a>, or write to me at <a href="mailto:faye@phyli.studio">faye@phyli.studio</a>.'; }
}).catch(function(){ $('msg').textContent='Thank you.'; $('note').innerHTML='If you paid, your receipt is in your inbox. Any questions, write to me at <a href="mailto:faye@phyli.studio">faye@phyli.studio</a>.'; });
})();
</script>
</body>
</html>
'''
for name,page in (('checkout',CHECKOUT),('thank-you',THANKS)):
    os.makedirs(f'{OUT}/{name}',exist_ok=True); open(f'{OUT}/{name}/index.html','w').write(page)
open(f'{OUT}/_headers','a').write('/checkout/*\n  Cache-Control: no-store\n/thank-you/*\n  Cache-Control: no-store\n')
