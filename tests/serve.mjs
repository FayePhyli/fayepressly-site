// Local stand-in: serves site/ and runs the real functions against the simulated Stripe from test world.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
process.env.STRIPE_SECRET_KEY='rk_test_x'; process.env.STRIPE_PUBLISHABLE_KEY='pk_test_x';
const products={},sessions={};let n=0;
const parse=(body)=>{const o={};for(const [k,v] of new URLSearchParams(body)){const p=k.replace(/\]/g,'').split('[');let c=o;p.forEach((s,i)=>{if(i===p.length-1)c[s]=v;else c=c[s]??={}})}return o};
const realFetch=globalThis.fetch;
globalThis.fetch=async(url,init)=>{const u=new URL(url);if(u.host!=='api.stripe.com')return realFetch(url,init);const p=u.pathname.replace('/v1',''),m=init.method,b=init.body?parse(init.body):{};
 const ok=(d)=>new Response(JSON.stringify(d),{status:200}),err=(s,c)=>new Response(JSON.stringify({error:{code:c,message:c}}),{status:s});let x;
 if(m==='GET'&&p==='/products'){const ids=[...u.searchParams].filter(([k])=>k.startsWith('ids')).map(([,v])=>v);return ok({data:ids.map(i=>products[i]).filter(Boolean)})}
 if(m==='POST'&&p==='/products'){if(products[b.id])return err(400,'resource_already_exists');products[b.id]={id:b.id,metadata:b.metadata||{}};return ok(products[b.id])}
 if((x=p.match(/^\/products\/(\w+)$/))){const pr=products[x[1]];if(!pr)return err(404,'x');if(m==='POST')for(const [k,v] of Object.entries(b.metadata||{}))v===''?delete pr.metadata[k]:(pr.metadata[k]=v);return ok(pr)}
 if(m==='GET'&&p==='/checkout/sessions'){return ok({data:Object.values(sessions).filter((s)=>s.status==='open')})}
 if(m==='POST'&&p==='/checkout/sessions'){const id='cs_test_'+ ++n;sessions[id]={id,status:'open',payment_status:'unpaid',client_secret:id+'_secret',metadata:b.metadata,shipping_options:b.shipping_options,payment_intent:'pi_'+n};return ok(sessions[id])}
 if((x=p.match(/^\/checkout\/sessions\/(\w+)\/expire$/))){sessions[x[1]].status='expired';return ok(sessions[x[1]])}
 if((x=p.match(/^\/checkout\/sessions\/(\w+)$/))){const s=sessions[x[1]];if(!s)return err(404,'x');if(m==='POST')s.shipping_options=b.shipping_options;return ok(s)}
 if(p.startsWith('/payment_intents/'))return ok({});throw new Error('unmocked '+p)};
const fns={};for(const f of ['checkout','shipping','availability','session','webhook']){const mod=await import('../netlify/functions/'+f+'.mjs');fns[mod.config.path]=mod.default}
const types={'.html':'text/html','.jpg':'image/jpeg','.png':'image/png','.mp4':'video/mp4','.woff2':'font/woff2'};
http.createServer(async(req,res)=>{const u=new URL(req.url,'http://localhost:8788');
 if(u.pathname==='/__pay'){const s=sessions[u.searchParams.get('id')];s.status='complete';s.payment_status='paid';const a=JSON.parse(u.searchParams.get('a'));s.collected_information={shipping_details:{address:a}};s.shipping_cost={amount_total:Number(Object.values(s.shipping_options)[0].shipping_rate_data.fixed_amount.amount)};res.end('ok');return}
 if(u.pathname==='/__session'){res.end(JSON.stringify(sessions[u.searchParams.get('id')]));return}
 if(fns[u.pathname]){const chunks=[];for await(const c of req)chunks.push(c);const r=await fns[u.pathname](new Request(u,{method:req.method,headers:req.headers,body:req.method==='GET'?undefined:Buffer.concat(chunks)}));res.writeHead(r.status,Object.fromEntries(r.headers));res.end(await r.text());return}
 let f=path.join('site',decodeURIComponent(u.pathname));if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');
 if(!fs.existsSync(f)){res.writeHead(404);res.end(fs.readFileSync('site/404.html'));return}
 res.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});res.end(fs.readFileSync(f))}).listen(8788,()=>console.log('up'));
