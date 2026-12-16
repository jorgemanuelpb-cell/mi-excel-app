import re,json,shutil,subprocess,os
W=os.environ['W'];T=os.environ['T']
from PIL import Image,ImageDraw,ImageFont
O=os.environ['OUT'].rstrip('/')+'/';os.makedirs(O,exist_ok=True)
t=open(T+'/tpl.html').read()
t=t.replace('<script type="application/json" id="d-wb">__WB__</script>','<script type="application/json" id="d-wb"></script>')
t=t.replace('<script type="application/json" id="d-budget">__BUDGET__</script>','<script type="application/json" id="d-budget"></script>')
t=t.replace('__ESFN__',open(T+'/esfn.json').read())
i=t.rindex('<script>\n{')
t=t[:i]+'<script type="text/plain" id="main-code">'+t[i+8:]
head='''<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#00a862">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Tesorería">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<link rel="apple-touch-icon" href="icon-180.png">
<link rel="icon" href="icon-192.png">
<style>#lock{position:fixed;inset:0;z-index:99;background:#00a862;color:#fff;display:grid;place-items:center;padding:24px}#lock form{max-width:360px;width:100%}#lock h1{font-size:36px;margin-bottom:8px}#lock input[type=password]{width:100%;font-size:18px;padding:12px;border-radius:8px;border:0;margin:14px 0 8px;color:#0b0b10;background:#fff}#lock button{width:100%;background:#0b0b10;color:#fff;border:0;font-weight:600}#lock label{display:flex;gap:8px;align-items:center;margin:8px 0 14px}#lock-m{min-height:1.5em}</style>
</head>'''
t=t.replace('</head>',head,1)
t=t.replace('<body>','<body>\n<div id="lock"><form id="lock-f"><h1>Mi Excel</h1><p>Tus datos están cifrados. Escribe la contraseña para abrirlos.</p><input id="lock-p" type="password" autocomplete="current-password" aria-label="Contraseña"><label><input type="checkbox" id="lock-r" checked> Recordar en este móvil</label><button>Abrir</button><p id="lock-m"></p></form></div>',1)
boot=r'''<script>
{
const ENC=__ENC__;
const b64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
async function open(pw){
 const k0=await crypto.subtle.importKey('raw',new TextEncoder().encode(pw),'PBKDF2',false,['deriveKey']);
 const k=await crypto.subtle.deriveKey({name:'PBKDF2',salt:b64(ENC.salt),iterations:ENC.it,hash:'SHA-256'},k0,{name:'AES-GCM',length:256},false,['decrypt']);
 const raw=await crypto.subtle.decrypt({name:'AES-GCM',iv:b64(ENC.iv)},k,b64(ENC.ct));
 const d=JSON.parse(new TextDecoder().decode(raw));
 document.getElementById('d-wb').textContent=JSON.stringify(d.wb);
 document.getElementById('d-budget').textContent=JSON.stringify(d.budget);
 const s=document.createElement('script');s.textContent=document.getElementById('main-code').textContent;document.body.appendChild(s);
 document.getElementById('lock').remove();
}
const f=document.getElementById('lock-f'),m=document.getElementById('lock-m');
f.addEventListener('submit',async e=>{e.preventDefault();const pw=document.getElementById('lock-p').value;m.textContent='Abriendo…';
 try{await open(pw);try{if(document.getElementById('lock-r')?.checked!==false)localStorage.setItem('miexcel-pw',pw)}catch(x){}}catch(x){m.textContent='Contraseña incorrecta.'}});
let saved=null;try{saved=localStorage.getItem('miexcel-pw')}catch(x){}
if(saved)open(saved).catch(()=>{try{localStorage.removeItem('miexcel-pw')}catch(x){}});
if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
}
</script>
</body>'''
enc=subprocess.run(['node',T+'/enc.js'],capture_output=True,text=True,check=True).stdout.strip()
t=t.replace('\n</body>','\n'+boot.replace('__ENC__',enc),1) if t.count('</body>')==1 else None
open(O+'index.html','w').write(t)
shutil.copy(T+'/node_modules/hyperformula/dist/hyperformula.full.min.js',O)
json.dump({"name":"Mi Excel · Tesorería","short_name":"Tesorería","start_url":"./","scope":"./","display":"standalone","background_color":"#ffffff","theme_color":"#00a862","lang":"es","icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]},open(O+'manifest.webmanifest','w'),ensure_ascii=False)
open(O+'sw.js','w').write('''const C='miexcel-v1';const F=['./','index.html','hyperformula.full.min.js','manifest.webmanifest','icon-192.png','icon-512.png','icon-180.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(F)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;e.respondWith(fetch(e.request).then(r=>{const cp=r.clone();caches.open(C).then(c=>c.put(e.request,cp));return r}).catch(()=>caches.match(e.request,{ignoreSearch:true}).then(r=>r||caches.match('index.html'))))});
''')
for s in (192,512,180):
    im=Image.new('RGB',(s,s),'#00a862');d=ImageDraw.Draw(im)
    # rising bars
    bw=s*0.13;base=s*0.78
    for k,h in enumerate((0.25,0.38,0.52)):
        x=s*0.2+k*s*0.21;d.rounded_rectangle([x,base-s*h,x+bw,base],radius=int(s*0.025),fill='#ffffff')
    d.line([(s*0.18,s*0.45),(s*0.45,s*0.32),(s*0.82,s*0.18)],fill='#0b0b10',width=max(3,int(s*0.035)),joint='curve')
    im.save(O+f'icon-{s}.png')
print('ok')
