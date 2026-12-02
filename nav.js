/* Amana Aktien – gemeinsame Hauptnavigation */
(function(){
'use strict';
document.documentElement.setAttribute('data-theme','light');
const groups=[
 {label:'Halal Aktien',links:[['halal-aktien-liste.html','Halal Aktien Liste','Aktienübersicht und Screening-Rechner'],['aktien-analysen.html','Schriftliche Aktienanalysen','Ausführliche Artikel lesen'],['video-analysen.html','Videoanalysen','Direkt auf YouTube ansehen'],['watchlist.html','Aktien-Watchlist','Aktien und Kennzahlen entdecken'],['suche.html','Aktien suchen','Unternehmen und Analysen finden']]},
 {label:'Halal ETFs',links:[['halal-etf-liste.html','ETF-Vergleich','Islamische ETFs und ETCs im Überblick'],['vergleich.html','Eigener ETF-Vergleich','Kennzahlen selbst gegenüberstellen'],['halal-etfs.html','ETF-Grundlagen','So funktionieren Halal ETFs'],['sukuk-erklaert.html','Sukuk','Islamische Anlageinstrumente verstehen']]},
 {label:'Finanzwissen',links:[['blog.html','Blog & Ratgeber','Artikel und Grundlagen'],['halal-investieren-anfaenger.html','Für Anfänger','Schritt für Schritt einsteigen'],['ist-aktien-investieren-halal.html','Ist Investieren halal?','Islamische Grundlagen'],['aaoifi-standard-erklaert.html','AAOIFI & Screening','Standards im Vergleich'],['purification-erklaert.html','Purification','Bereinigung verstehen'],['lexikon.html','Islamic Finance Lexikon','Begriffe nachschlagen']]},
 {label:'Rechner',links:[['rechner.html#purification','Purification-Rechner','Bereinigungsbetrag berechnen'],['rechner.html#zakat','Zakat-Rechner','Zakat-Beispielrechnung'],['rechner.html#sparplan','Sparplanrechner','Vermögensentwicklung simulieren']]},
 {label:'Amana Aktien',links:[['ueber-mich.html','Über mich','Youssef Chafi und seine Motivation'],['methodik.html','Analysemethodik','Quellen und redaktionelle Standards'],['mitwirken.html','Mitwirken','Eigene Analysen und Artikel einreichen']]}
];
const page=location.pathname.split('/').pop()||'index.html';
const isCurrent=href=>href.split('#')[0]===page && (!href.includes('#')||location.hash==='#'+href.split('#')[1]);
const style=document.createElement('style');
style.textContent=`
#aa-nav .aa-brand-copy{padding-top:12px}#aa-nav .aa-brand-stock{position:relative;display:inline-block}#aa-nav .aa-etf-badge{position:absolute;right:0;top:-15px;background:#0859d7;color:#fff;font:700 10px/1.1 Arial,sans-serif;padding:3px 5px;border-radius:3px;white-space:nowrap;transform:rotate(-4deg);letter-spacing:0}
:root,[data-theme="light"]{--bg:#F8F6F1;--bg2:#fff;--bg3:#F0EDE6;--text:#1A1814;--text2:#444;--muted:#625b50;--border:rgba(160,120,48,.25);--gold:#805b20;--gold-glow:rgba(160,120,48,.1);--nav-bg:#fff}
body{background:var(--bg)!important;color:var(--text)!important}
#aa-nav,#aa-nav *{box-sizing:border-box}
#aa-nav{position:sticky;top:0;z-index:500;background:#fff;border-bottom:1px solid #e6dece;padding:0 24px;font-family:'DM Sans',system-ui,sans-serif;line-height:1.4;color:#1a1814}
#aa-nav .aa-nav-inner{max-width:1360px;margin:auto;display:flex;align-items:center;justify-content:space-between;min-height:76px;gap:24px}
#aa-nav a{text-decoration:none}
#aa-nav .aa-nav-brand{display:flex;align-items:center;gap:10px;flex-shrink:0;color:#1a1814}
#aa-nav .aa-nav-logo{width:42px;height:42px;display:grid;place-items:center;background:#a07830;color:#fff;border-radius:8px;font-size:23px}
#aa-nav .aa-brand-title{font:700 22px/1.15 'Playfair Display',Georgia,serif;white-space:nowrap}
#aa-nav .aa-brand-sub{font-size:10px;font-weight:700;letter-spacing:.16em;color:#805b20;text-transform:uppercase;margin-top:3px}
#aa-nav .aa-nav-links{display:flex;align-items:stretch;gap:4px;list-style:none;padding:0;margin:0;min-height:76px}
#aa-nav .aa-nav-group{position:relative;display:flex;align-items:stretch;margin:0;padding:0}
#aa-nav .aa-group-btn{font:600 16px/1.4 'DM Sans',system-ui,sans-serif;display:flex;align-items:center;gap:8px;padding:0 13px;border:0;border-bottom:3px solid transparent;background:transparent;color:#27241f;cursor:pointer;white-space:nowrap}
#aa-nav .aa-chevron{width:8px;height:8px;border-right:1.8px solid currentColor;border-bottom:1.8px solid currentColor;transform:rotate(45deg);margin-top:-4px;transition:transform .15s}
#aa-nav .aa-nav-group.open>.aa-group-btn,#aa-nav .aa-group-btn:hover,#aa-nav .aa-group-btn:focus-visible,#aa-nav .aa-group-btn.aa-nav-active{color:#805b20;background:#f8f4eb;border-bottom-color:#a07830}
#aa-nav .aa-nav-group.open .aa-chevron{transform:rotate(225deg);margin-top:4px}
#aa-nav .aa-dropdown{display:none;position:absolute;top:100%;left:0;min-width:290px;max-width:360px;background:#fff;border:1px solid #e6dece;border-top:3px solid #a07830;border-radius:0 0 10px 10px;box-shadow:0 12px 30px #2921121a;padding:8px;list-style:none;margin:0}
#aa-nav .aa-nav-group.open>.aa-dropdown{display:block}
#aa-nav .aa-nav-group:last-child>.aa-dropdown{left:auto;right:0}
#aa-nav .aa-dropdown li{margin:0;padding:0}
#aa-nav .aa-dropdown a{display:block;padding:11px 13px;border-radius:6px;color:#27241f;font-size:15px;white-space:normal}
#aa-nav .aa-dropdown a strong{display:block;font-weight:650;font-size:16px}
#aa-nav .aa-dropdown a small{display:block;font-size:12px;color:#625b50;margin-top:3px;line-height:1.45}
#aa-nav .aa-dropdown a:hover,#aa-nav .aa-dropdown a:focus-visible,#aa-nav .aa-dropdown a[aria-current="page"]{background:#f4ecdb;color:#805b20}
#aa-nav .aa-nav-right{display:flex;gap:12px;align-items:center;flex-shrink:0}
#aa-nav .aa-nav-cta{font-size:15px;font-weight:700;padding:10px 15px;border-radius:7px;background:#805b20;color:white;white-space:nowrap;transition:background .15s}
#aa-nav .aa-nav-cta:hover{background:#604318;color:white}
#aa-nav .aa-search{display:grid;place-items:center;color:#27241f;width:36px;height:36px;border-radius:6px}
#aa-nav .aa-search:hover{color:#805b20;background:#f4ecdb}
#aa-nav .aa-hamburger{display:none;cursor:pointer;background:#fff;border:1px solid #d9cdb7;border-radius:6px;color:#27241f;padding:9px;font-size:20px;line-height:1}
#aa-nav :focus-visible{outline:2px solid #805b20;outline-offset:3px}
#aa-mobileNav{position:absolute;top:100%;left:0;right:0;max-height:calc(100dvh - 76px);overflow:auto;background:white;border-bottom:1px solid #e6dece;box-shadow:0 12px 24px #29211215;padding:12px 20px 24px;font-family:'DM Sans',system-ui,sans-serif}
#aa-mobileNav[hidden]{display:none!important}
#aa-mobileNav details{margin:0;border:0;border-bottom:1px solid #e6dece;border-radius:0;background:white;padding:0}
#aa-mobileNav summary{font-size:18px;font-weight:650;color:#27241f;cursor:pointer;padding:15px 4px;list-style:none;display:flex;align-items:center;justify-content:space-between}
#aa-mobileNav summary::-webkit-details-marker{display:none}
#aa-mobileNav summary::after{content:'+';color:#805b20;font-size:22px}
#aa-mobileNav details[open] summary::after{content:'−'}
#aa-mobileNav a{display:block;font-size:16px;color:#27241f;padding:11px 12px;border-radius:5px;text-decoration:none}
#aa-mobileNav a small{display:block;font-size:12px;color:#625b50}
#aa-mobileNav a:hover,#aa-mobileNav a[aria-current="page"]{background:#f4ecdb;color:#805b20}
#aa-mobileNav .aa-nav-cta{margin-top:12px;color:white;text-align:center}
@media(min-width:1101px){#aa-mobileNav{display:none!important}}
@media(max-width:1100px){#aa-nav .aa-nav-links,#aa-nav .aa-desktop-cta{display:none}#aa-nav .aa-hamburger{display:block}#aa-nav .aa-nav-inner{min-height:68px}#aa-mobileNav{max-height:calc(100dvh - 68px)}}
@media(min-width:1101px) and (max-width:1250px){#aa-nav{padding:0 16px}#aa-nav .aa-nav-inner{gap:12px}#aa-nav .aa-group-btn{padding:0 8px;font-size:15px}#aa-nav .aa-brand-title{font-size:19px}#aa-nav .aa-nav-cta{font-size:14px;padding:9px 10px}}
@media(max-width:480px){#aa-nav{padding:0 14px}#aa-nav .aa-brand-title{font-size:20px}#aa-nav .aa-nav-inner{gap:8px}#aa-nav .aa-nav-right{gap:6px}}
`;
document.head.appendChild(style);
if(!document.querySelector('link[rel="icon"][href="favicon.svg"]')){document.querySelectorAll('link[rel="icon"],link[rel="shortcut icon"]').forEach(x=>x.remove());const icon=document.createElement('link');icon.rel='icon';icon.type='image/svg+xml';icon.href='favicon.svg';document.head.appendChild(icon);}
const link=([href,label,desc])=>`<a href="${href}"${isCurrent(href)?' aria-current="page"':''}><strong>${label}</strong><small>${desc}</small></a>`;
const navHTML=`<nav id="aa-nav" aria-label="Hauptnavigation"><div class="aa-nav-inner"><a href="index.html" class="aa-nav-brand" aria-label="Amana Aktien und ETFs – Startseite"><div class="aa-nav-logo" aria-hidden="true">☪</div><div class="aa-brand-copy"><div class="aa-brand-title">Amana <span class="aa-brand-stock">Aktien<span class="aa-etf-badge">+ ETFs</span></span></div><div class="aa-brand-sub">Halal Investieren</div></div></a><ul class="aa-nav-links">${groups.map((g,i)=>`<li class="aa-nav-group"><button type="button" class="aa-group-btn${g.links.some(x=>x[0].split('#')[0]===page)?' aa-nav-active':''}" aria-expanded="false" aria-controls="aa-drop-${i}">${g.label}<span class="aa-chevron" aria-hidden="true"></span></button><ul id="aa-drop-${i}" class="aa-dropdown">${g.links.map(x=>'<li>'+link(x)+'</li>').join('')}</ul></li>`).join('')}</ul><div class="aa-nav-right"><a class="aa-search" href="suche.html" aria-label="Suche"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/></svg></a><a href="beratung.html" class="aa-nav-cta aa-desktop-cta"${page==='beratung.html'?' aria-current="page"':''}>Bildungsgespräch</a><button type="button" class="aa-hamburger" id="aa-hamburgerBtn" aria-label="Menü öffnen" aria-expanded="false" aria-controls="aa-mobileNav">☰</button></div></div><div id="aa-mobileNav" hidden><a href="index.html">Startseite</a>${groups.map(g=>`<details${g.links.some(x=>x[0].split('#')[0]===page)?' open':''}><summary>${g.label}</summary>${g.links.map(link).join('')}</details>`).join('')}<a href="beratung.html" class="aa-nav-cta">Bildungsgespräch</a></div></nav>`;

function installSiteExtras(){
const labels={"aktien-analysen.html":"Schriftliche Aktienanalysen","video-analysen.html":"Videoanalysen","watchlist.html":"Aktien-Watchlist","halal-etf-liste.html":"Halal ETFs","halal-etfs.html":"ETF-Grundlagen","vergleich.html":"ETF-Vergleich","blog.html":"Finanzwissen","lexikon.html":"Islamic Finance Lexikon","aaoifi-standard-erklaert.html":"AAOIFI und Screening","purification-erklaert.html":"Purification","sukuk-erklaert.html":"Sukuk","ist-aktien-investieren-halal.html":"Ist Investieren halal?","halal-investieren-anfaenger.html":"Halal investieren für Anfänger","rechner.html":"Rechner","suche.html":"Suche","ueber-mich.html":"Über mich","mitwirken.html":"Mitwirken","methodik.html":"Analysemethodik","beratung.html":"Bildungsgespräch","impressum.html":"Impressum","datenschutz.html":"Datenschutz","disclaimer.html":"Haftungsausschluss","links.html":"Unsere Kanäle","ferrari-aktie-halal-oder-haram.html":"Ferrari","kimberly-clark-aktie-halal-oder-haram.html":"Kimberly-Clark"},parents={"ferrari-aktie-halal-oder-haram.html":"aktien-analysen.html","kimberly-clark-aktie-halal-oder-haram.html":"aktien-analysen.html","halal-etfs.html":"halal-etf-liste.html","vergleich.html":"halal-etf-liste.html","lexikon.html":"blog.html","aaoifi-standard-erklaert.html":"blog.html","purification-erklaert.html":"blog.html","sukuk-erklaert.html":"blog.html","ist-aktien-investieren-halal.html":"blog.html","halal-investieren-anfaenger.html":"blog.html"};
if(page!=='index.html'&&labels[page]&&!document.querySelector('.aa-breadcrumb')){document.querySelectorAll('.breadcrumb, .breadcrumbs').forEach(e=>e.hidden=true);const bar=document.createElement('nav');bar.className='aa-breadcrumb';bar.setAttribute('aria-label','Brotkrumennavigation');const items=[['index.html','Startseite']];if(parents[page])items.push([parents[page],labels[parents[page]]]);items.push([page,labels[page]]);items.forEach(([href,label],i)=>{if(i){const sep=document.createElement('span');sep.textContent='›';sep.setAttribute('aria-hidden','true');bar.append(sep)}const el=document.createElement(i===items.length-1?'span':'a');el.textContent=label;if(i===items.length-1)el.setAttribute('aria-current','page');else el.href=href;bar.append(el)});document.getElementById('aa-nav').after(bar);}
if(document.getElementById('aa-privacy-settings'))return;
const key='aa_privacy_v3',id='G-VBKDTGTEV9';
let consent=null,loaded=false;
try{const saved=JSON.parse(localStorage.getItem(key));if(saved&&typeof saved.analytics==='boolean'&&typeof saved.external==='boolean')consent=saved}catch{}
const settings=document.createElement('div');settings.id='aa-privacy-settings';
settings.innerHTML='<div class="aa-privacy-panel" hidden role="region" aria-label="Datenschutzeinstellungen"><strong>Datenschutzeinstellungen</strong><p>Notwendige lokale Einstellungen ermöglichen die Funktionen dieser Website. Freiwillig kannst du Google Analytics zur Reichweitenmessung und externe YouTube-Videos erlauben. Beide Optionen sind standardmäßig ausgeschaltet.</p><fieldset><legend>Optionale Dienste</legend><label><input type="checkbox" id="aa-consent-analytics"> Google Analytics – Besucherstatistik</label><label><input type="checkbox" id="aa-consent-video"> Externe YouTube-Videos</label></fieldset><p><a href="datenschutz.html">Informationen zur Datenverarbeitung und zum Widerruf</a></p><div class="aa-privacy-actions"><button type="button" data-choice="necessary">Nur notwendige</button><button type="button" data-choice="custom">Auswahl speichern</button><button type="button" data-choice="all">Alle erlauben</button></div></div><button type="button" class="aa-privacy-open" aria-expanded="false">Datenschutzeinstellungen</button>';
document.body.append(settings);
const panel=settings.querySelector('.aa-privacy-panel'),toggle=settings.querySelector('.aa-privacy-open'),analytics=settings.querySelector('#aa-consent-analytics'),video=settings.querySelector('#aa-consent-video');
function show(open){panel.hidden=!open;toggle.setAttribute('aria-expanded',String(open));if(open){analytics.checked=!!consent?.analytics;video.checked=!!consent?.external}}
function clearCookies(){for(const part of document.cookie.split(';')){const name=part.split('=')[0].trim();if(!/^_ga(?:_|$)/.test(name))continue;for(const domain of ['',location.hostname,'.amanaaktien.de'])document.cookie=name+'=; Max-Age=0; Path=/; SameSite=Lax'+(domain?'; Domain='+domain:'')}}
function applyAnalytics(allowed){window['ga-disable-'+id]=!allowed;if(!allowed){if(loaded&&window.gtag)window.gtag('consent','update',{analytics_storage:'denied',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});clearCookies();return}if(loaded)return;if(location.hostname!=='amanaaktien.de'&&location.hostname!=='www.amanaaktien.de')return;loaded=true;window.dataLayer=window.dataLayer||[];window.gtag=function(){window.dataLayer.push(arguments)};gtag('consent','default',{analytics_storage:'denied',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});gtag('consent','update',{analytics_storage:'granted'});gtag('js',new Date());gtag('config',id,{allow_google_signals:false,allow_ad_personalization_signals:false,send_page_view:false});const cleanUrl=location.origin+location.pathname;gtag('event','page_view',{page_location:cleanUrl,page_referrer:document.referrer.split(/[?#]/)[0],page_title:document.title});const script=document.createElement('script');script.async=true;script.src='https://www.googletagmanager.com/gtag/js?id='+id;document.head.append(script)}
function save(next){const revoke=!!consent?.analytics&&!next.analytics;consent=next;try{localStorage.setItem(key,JSON.stringify(next));localStorage.setItem('aa_privacy_v2',next.external?'external':'necessary')}catch{};applyAnalytics(next.analytics);show(false);window.dispatchEvent(new CustomEvent('aa-privacy-change',{detail:next.external?'external':'necessary'}));if(!next.external)document.querySelectorAll('iframe[data-aa-loaded]').forEach(f=>{const box=document.createElement('div');box.className='aa-video-consent';const p=document.createElement('p');p.textContent='YouTube-Video: Beim Laden wird eine Verbindung zu Google hergestellt.';const btn=document.createElement('button');btn.type='button';btn.dataset.aaVideo=f.dataset.aaLoaded;btn.textContent='Video laden';box.append(p,btn);f.replaceWith(box)});if(revoke&&loaded)location.reload()}
show(!consent);applyAnalytics(!!consent?.analytics);
toggle.onclick=()=>show(panel.hidden);
settings.querySelectorAll('[data-choice]').forEach(btn=>btn.onclick=()=>{const v=btn.dataset.choice;save(v==='all'?{analytics:true,external:true}:v==='necessary'?{analytics:false,external:false}:{analytics:analytics.checked,external:video.checked})});
window.addEventListener('storage',e=>{if(e.key===key)location.reload()});
document.addEventListener('click',e=>{if(!consent?.analytics||!loaded||!window.gtag)return;const a=e.target.closest('a[href]');if(!a)return;let u;try{u=new URL(a.href)}catch{return}let category='';if(['youtube.com','www.youtube.com','youtu.be'].includes(u.hostname))category='youtube';else if(u.origin===location.origin&&u.pathname.endsWith('aktie-halal-oder-haram.html'))category='stock_analysis';else if(u.origin===location.origin&&['/halal-etf-liste.html','/halal-etfs.html','/vergleich.html'].includes(u.pathname))category='etf';else if(u.origin===location.origin&&u.pathname==='/rechner.html')category='calculator';else if(u.origin===location.origin&&u.pathname==='/beratung.html')category='education';if(category)gtag('event','content_click',{content_category:category,page_location:location.origin+location.pathname})});

}

function injectNav(){
if(document.getElementById('aa-nav'))return;
const placeholder=document.getElementById('site-nav');if(placeholder)placeholder.outerHTML=navHTML;else document.body.insertAdjacentHTML('afterbegin',navHTML);
const nav=document.getElementById('aa-nav'),nodes=[...nav.querySelectorAll('.aa-nav-group')],mobile=document.getElementById('aa-mobileNav'),toggle=document.getElementById('aa-hamburgerBtn');
const close=el=>{el.classList.remove('open');el.querySelector('button').setAttribute('aria-expanded','false')};
const open=el=>{nodes.forEach(n=>{if(n!==el)close(n)});el.classList.add('open');el.querySelector('button').setAttribute('aria-expanded','true')};
const closeAll=()=>nodes.forEach(close);
function mobileState(state){mobile.hidden=!state;toggle.setAttribute('aria-expanded',String(state));toggle.setAttribute('aria-label',state?'Menü schließen':'Menü öffnen');toggle.textContent=state?'×':'☰'}
nodes.forEach(el=>{const btn=el.querySelector('button');el.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse')open(el)});el.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse'&&!el.contains(document.activeElement))close(el)});btn.addEventListener('click',e=>{if(e.detail!==0&&matchMedia('(hover:hover) and (pointer:fine)').matches){open(el);return}el.classList.contains('open')?close(el):open(el)});btn.addEventListener('keydown',e=>{if(e.key==='ArrowDown'){e.preventDefault();open(el);el.querySelector('.aa-dropdown a').focus()}});el.addEventListener('focusout',e=>{if(!el.contains(e.relatedTarget))close(el)})});
toggle.addEventListener('click',()=>mobileState(mobile.hidden));mobile.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>mobileState(false)));
document.addEventListener('pointerdown',e=>{if(!nav.contains(e.target)){closeAll();mobileState(false)}});
document.addEventListener('keydown',e=>{if(e.key==='Escape'){const active=nodes.find(n=>n.classList.contains('open'));closeAll();if(active)active.querySelector('button').focus();if(!mobile.hidden){mobileState(false);toggle.focus()}}});
matchMedia('(min-width:1101px)').addEventListener('change',()=>{mobileState(false);closeAll()});installSiteExtras();
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',injectNav);else injectNav();
})();
