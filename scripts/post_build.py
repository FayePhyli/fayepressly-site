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
BIO_NEW='<div style="width: 100%"><img width="1000" height="1330" src="/assets/bio-window.jpg" alt="Faye Pressly sitting in a stone window in Mallorca, eyes closed, in a white linen shirt" loading="lazy" style="display: block; width: 100%; height: auto; aspect-ratio: 1000 / 1330"></div>'
shutil.copy('/home/claude/work/bio/window.jpg',OUT+'/assets/bio-window.jpg')
COLLECT=[('Each painting is an original, made by hand and signed by me.','Each painting is an original, made by hand and signed by me. There’s only one of each.'),
 ('Once collected, it will remain here as part of the archive.','Once she’s spoken for, her picture stays here in the archive.')]
RENAME=__import__('json').load(open('/home/claude/work/illum/rename.json'))
RENAME['a7e83df377c1.mp4']='reel-voice.mp4'
for fn in os.listdir('/home/claude/work/illum/out'): shutil.copy('/home/claude/work/illum/out/'+fn,OUT+'/assets/'+fn)
shutil.copy('/home/claude/work/reel/out/reel-voice.mp4',OUT+'/assets/reel-voice.mp4')
for old in RENAME:
    if os.path.exists(OUT+'/assets/'+old): os.remove(OUT+'/assets/'+old)

# ── Illuminations: notebook-style texts (Faye's chosen direction, 29 Dec) ──
ILLUM={
'sensed-before-named':('Volume One · Vision','Vision','Volume I','I',['There is a particular kind of knowing that arrives without a single piece of evidence.','You can feel the shape of something coming, although you couldn’t for the life of you explain what it is. And everyone, quite reasonably, would like a plan.','I have come to trust that strange, wordless interval.','Almost everything I have loved began there.']),
'a-current':('Volume Three · Power','Power','Volume III','III',['Have you ever felt the atmosphere in a room change with the arrival of one person?','How extraordinary that something entirely invisible can rearrange the behaviour of everyone present.','Power moves like that. Between bodies, through silences, across the length of a dinner table.','Sometimes you feel it.','Sometimes you are it.']),
'it-branches':('Volume Six · Career Growth','Career Growth','Volume VI','VI',['I sometimes wonder how many perfectly beautiful lives have been mistaken for a lack of ambition.','A forest grows in every conceivable direction. Outwards, upwards, underground. Some things spend years deepening before anything remarkable happens above the surface.','There are so many ways to become more of yourself.']),
'trust-the-rising-of-the-sun':('Volume Seven · Money','Money','Volume VII','VII',['There is something faintly miraculous about the willingness of a flower to open again each morning.','No guarantee of sunshine. No particular evidence that today will be generous.','I think about this often in relation to money. How much energy I have spent chasing what I might instead have been preparing to receive.']),
'half-of-how-living-things-grow':('Volume Eleven · Letting Go','Letting Go','Volume XI','XI',['The gardener knows something I have been rather slow to learn.','That you can love a thing, have tended to it for years, have been entirely responsible for its flourishing, and still know that it is time to cut it back.','And then there is the quiet afterwards.','That takes a little faith, too.']),
'planted-in-the-dark':('Volume Twelve · Rest','Rest','Volume XII','XII',['I used to think that if I rested for long enough, I would eventually want to return to the life I had been living.','Sometimes, in the stillness, an entirely different life begins to suggest itself.','Winter has always known something about this.','It is where we plant what comes next.']),
}
QUOTE=re.compile(r'(<p style="margin: 0; font-family: \'Spectral\', serif; font-style: italic; font-size: 14\.5px; line-height: 1\.55">)(.*?)(</p>)',re.S)
def illum(slug,s):
    vol,theme,band_old,band_new,paras=ILLUM[slug]
    n=list(ILLUM).index(slug)+1
    a='From the Phyli manuscript · '+vol; assert s.count(a)==1,(slug,'label'); s=s.replace(a,theme+' · Phyli, '+band_old)
    b='Illuminations · '+band_old+'<'; assert s.count(b)==1,(slug,'band',s.count(b)); s=s.replace(b,'Illuminations Nº %02d / 06<'%n)
    for old,new in [('<div>A5</div>\n<div>One original</div>','<div>A5 · 14.8 × 21 cm / 5.8 × 8.3 in</div>\n<div>One of six original paintings in the Illuminations collection</div>'),
                    ('Sent flat and unframed, with its manuscript line and a signed certificate of authenticity.','Sent flat and unframed. Each Illumination travels with a signed certificate of authenticity and a passage from the unpublished manuscript that inspired it.')]:
        assert s.count(old)==1,(slug,old); s=s.replace(old,new)
    if slug=='trust-the-rising-of-the-sun':
        m=re.search(r'<img src="/assets/[^"]+" alt="The painting on its deckle-edged cotton rag sheet, float-mounted"',s); assert m
        hand='<div style="width: 100%"><img width="1000" height="1333" src="/assets/hand-trust.jpg" alt="The painting held in one hand against a white wall, showing its size" loading="lazy" style="display: block; width: 100%; height: auto; aspect-ratio: 1000 / 1333"></div>\n<div style="padding: 14px 28px 72px; display: flex; justify-content: space-between; align-items: baseline; gap: 16px">\n<span style="font-size: 11px; letter-spacing: 0.3em; text-transform: uppercase; white-space: nowrap">In the hand</span>\n<span style="font-family: \'Spectral\', serif; font-style: italic; font-size: 11.5px; text-align: right">A5, as it really is</span>\n</div>\n'
        s=s[:m.start()]+hand+s[m.start():]
    s,n=QUOTE.subn(lambda m:m.group(1)+'<br><br>'.join(paras)+m.group(3),s,count=1); assert n==1,(slug,'quote')
    return s
LARGE={'something-in-me-began-to-move':('<div>60 × 40 cm</div>','<div>60 × 40 cm / 23.6 × 15.7 in</div>'),'she-comes-out-for-some-people':('<div>56 × 38 cm</div>','<div>56 × 38 cm / 22 × 15 in</div>')}
OG=[('<meta property="og:title" content="Faye Pressly · Original paintings">','<meta property="og:title" content="Faye Pressly — Original Paintings">'),
    ('<meta property="og:description" content="Original paintings by Faye Francesca Pressly, made in Mallorca. One of each, sent with a signed certificate of authenticity.">','<meta property="og:description" content="What I couldn’t put into words. Selected original works from Mallorca.">'),
    ('<meta property="og:image" content="https://fayepressly.com/assets/13711de0c57d.jpg">','<meta property="og:image" content="https://fayepressly.com/assets/og-faye-pressly.jpg">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">')]
SETBLOCK="""<section style="padding: 96px 0 0; display: flex; flex-direction: column; gap: 22px">
<div style="width: 100%"><img width="1200" height="1499" src="/assets/8f5aded7e8f7.jpg" alt="All six Illuminations framed together in one sage frame, hung on a deep red wall" loading="lazy" style="display: block; width: 100%; height: auto; aspect-ratio: 1200 / 1499"></div>
<div style="padding: 6px 28px 0; display: flex; flex-direction: column; gap: 16px">
<p data-rise="0" style="margin: 0; font-family: 'Spectral', serif; font-size: 17px; line-height: 1.4">All six, together.</p>
<p style="margin: 0; font-size: 10.5px; letter-spacing: 0.22em; line-height: 1.9; text-transform: uppercase; color: #e3b7b0">Vision. Power. Growth. Money. Letting go. Rest.</p>
<p data-rise="300" style="margin: 0; font-family: 'Spectral', serif; font-style: italic; font-size: 14.5px; line-height: 1.55">Six things I have spent much of my adult life trying to understand.<br><br>I rather like the idea of them living together in someone else’s house.</p>
<p style="margin: 8px 0 0; font-size: 10.5px; letter-spacing: 0.22em; line-height: 1.8; text-transform: uppercase">The complete Illuminations collection · Six original paintings · €600</p>
<a href="/checkout/?work=illuminations-set" data-work="illuminations-set" style="align-self: flex-start; padding: 10px 0 6px; font-size: 12px; letter-spacing: 0.3em; text-transform: uppercase; color: #f2efe9; text-underline-offset: 7px">Collect the series</a>
<p style="margin: 0; font-size: 11px; line-height: 1.8; letter-spacing: 0.06em; opacity: 0.85">Offered unframed. The bespoke framing shown is a suggestion for displaying the collection.</p>
</div>
</section>

"""
GAL=[('Six reminders for founders, from the natural world.','Six things I understood differently once I started paying attention to the natural world.'),
     ('Each one began with a line from the books I’m writing on what nature can teach us about business.','At some point, I put down the manuscript and picked up a paintbrush.')]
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
        slug=os.path.basename(root)
        if f=='index.html' and slug in ILLUM: s=illum(slug,s)
        if f=='index.html' and slug in LARGE:
            assert s.count(LARGE[slug][0])==1,slug; s=s.replace(*LARGE[slug])
        if f=='index.html' and root==OUT:
            k=s.index('III · Elsewhere'); k=s.rindex('<section',0,k); s=s[:k]+SETBLOCK+s[k:]
            for old,new in OG:
                assert s.count(old)==1,old; s=s.replace(old,new)
        if (f=='index.html' and root==OUT) or f=='404.html':
            for old,new in GAL:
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
        }).then(function(){ deliveryReady=true; lastKey=key; total(actions); if(wantedPay){wantedPay=false;say('','Delivery has been added. Please check the total, then press Pay again.')} },function(err){ lastKey=''; $('s-total').textContent=''; if(err&&err.message&&err.message.indexOf('spoken for')>-1) return gone(); say('',(err&&err.message&&err.message.indexOf('faye@')>-1)?err.message.replace('faye@phyli.studio',MAIL):'Delivery could not be calculated. Please check the address, or write to me at '+MAIL+'.'); })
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
        Promise.resolve(actions.confirm({formConfirmEvent:ev})).then(function(r){ if(r&&r.type==='error') soldCheck() }).catch(function(e){console.error(e); soldCheck()});
      });
    });
  });
}
function gone(){ $('form-card').hidden=true; $('foot').hidden=true; $('s-total').textContent=''; say('This one has just been spoken for.','Nothing has been charged. <a href="/">See the other paintings</a>') }
function soldCheck(){ fetch('/api/availability').then(function(r){return r.json()}).then(function(d){ if(d.works&&d.works[work]==='sold') gone() }).catch(function(){}) }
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
