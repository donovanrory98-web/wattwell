(function(){
var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
function daysTo(iso){var t=new Date();t.setHours(0,0,0,0);return Math.round((new Date(iso+'T00:00:00')-t)/864e5)}

/* days-left badges used on guides */
document.querySelectorAll('[data-days]').forEach(function(el){var n=daysTo(el.getAttribute('data-days'));
if(n>=0){el.innerHTML=n+'<i>'+(n===1?'day':'days')+' left</i>';el.setAttribute('aria-label',n+' days left')}else{el.textContent='Ended'}});

/* reveal on scroll */
var rev=document.querySelectorAll('[data-reveal]');
if('IntersectionObserver' in window&&!reduce){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px'});rev.forEach(function(el){io.observe(el)})}
else{rev.forEach(function(el){el.classList.add('in')})}

/* big countdown with count-up */
document.querySelectorAll('[data-count]').forEach(function(el){var n=daysTo(el.getAttribute('data-count')),lab=el.querySelector('small');
var txt=lab?lab.outerHTML:'';if(n<0){el.innerHTML='0'+txt;return}
if(lab)lab.textContent=n===1?'day left':'days left';txt=lab?lab.outerHTML:'';
function set(v){el.innerHTML=v+txt}
if(reduce||!('IntersectionObserver' in window)){set(n);return}
set(0);var o=new IntersectionObserver(function(es){if(!es[0].isIntersecting)return;o.disconnect();var s=null;
function step(ts){if(!s)s=ts;var p=Math.min(1,(ts-s)/1100),e=1-Math.pow(1-p,3);set(Math.round(n*e));if(p<1)requestAnimationFrame(step)}requestAnimationFrame(step)});o.observe(el)});

/* snow (Christmas only) */
var cv=document.getElementById('snow');
if(cv&&document.documentElement.classList.contains('xmas')&&!reduce){var cx=cv.getContext('2d'),fl=[],W,H;
function size(){W=cv.width=cv.offsetWidth;H=cv.height=cv.offsetHeight}size();addEventListener('resize',size);
for(var i=0;i<90;i++)fl.push({x:Math.random(),y:Math.random(),r:Math.random()*2.6+.8,s:Math.random()*.6+.25,w:Math.random()*Math.PI*2});
(function loop(){cx.clearRect(0,0,W,H);cx.fillStyle='rgba(255,255,255,.9)';fl.forEach(function(f){f.y+=f.s/H*2.2;f.w+=.012;if(f.y>1){f.y=-.02;f.x=Math.random()}
cx.beginPath();cx.arc(f.x*W+Math.sin(f.w)*14,f.y*H,f.r,0,6.283);cx.fill()});requestAnimationFrame(loop)})()}

/* grant and VAT checker */
var f=document.getElementById('chk');
if(f){var out=document.getElementById('res');
function v(n){var x=f.querySelector('input[name="'+n+'"]:checked');return x?x.value:''}
function run(anim){var tech=v('tech'),where=v('where'),fuel=v('fuel'),d=daysTo('2027-03-31'),open=d>=0;
f.querySelector('[data-for="hp"]').hidden=tech!=='hp';
var big='',lines=[];
if(tech==='hp'){if(where!=='ew'){big='No Boiler Upgrade grant';lines.push('The £7,500 Boiler Upgrade Scheme covers England and Wales only. Scotland and Northern Ireland have their own schemes.')}
else if(fuel==='oil'&&open){big='Up to £9,000 off';lines.push('Homes on oil or LPG can get £9,000 off an air or ground source heat pump until 31 March 2027, instead of the usual £7,500.')}
else{big='Up to £7,500 off';lines.push('The Boiler Upgrade Scheme takes £7,500 off an air, ground or water source heat pump. Your installer applies and takes it off the quote.')}}
else{big='No grant, but no VAT';lines.push((tech==='solar'?'Solar panels':'A home battery')+' fitted in a home has no national grant, but the VAT relief below applies.')}
lines.push(open?'VAT: 0% if fitted by 31 March 2027 ('+d+(d===1?' day':' days')+' left). From 1 April the reduced rate applies.':'VAT: the reduced rate now applies.');
lines.push('You’ll need an MCS-certified installer'+(tech==='hp'?' for the grant.':' for most export payments.'));
out.innerHTML='<b>'+big+'</b><ul>'+lines.map(function(l){return '<li>'+l+'</li>'}).join('')+'</ul><a class="btn" href="'+(tech==='hp'?'/guides/boiler-upgrade-scheme':tech==='solar'?'/guides/solar-panels':'/guides/home-batteries')+'">Read the full rules</a>';
if(anim){out.classList.remove('pop');void out.offsetWidth;out.classList.add('pop')}}
f.addEventListener('change',function(){run(true)});run(false)}

/* map of towns covered */
var mapEl=document.getElementById('map'),list=document.getElementById('towns');
if(mapEl){var T=[
['Brighton',50.8225,-0.1372,'s','Brighton & Hove'],['Lewes',50.8739,0.0087,'s','East Sussex'],['Eastbourne',50.7684,0.2905,'s','East Sussex'],['Hastings',50.8543,0.5735,'s','East Sussex'],
['Uckfield',50.9697,0.0961,'s','East Sussex'],['Crowborough',51.0606,0.1638,'s','East Sussex'],['Rye',50.9504,0.7337,'s','East Sussex'],['Chichester',50.8365,-0.7792,'s','West Sussex'],
['Worthing',50.8179,-0.3729,'s','West Sussex'],['Horsham',51.0629,-0.3259,'s','West Sussex'],['Crawley',51.1092,-0.1872,'s','West Sussex'],['Haywards Heath',51.0005,-0.1025,'s','West Sussex'],
['Midhurst',50.9862,-0.7378,'s','West Sussex'],['Maidstone',51.2720,0.5290,'k','Kent'],['Canterbury',51.2802,1.0789,'k','Kent'],['Ashford',51.1465,0.8750,'k','Kent'],
['Tunbridge Wells',51.1324,0.2637,'k','Kent'],['Tonbridge',51.1953,0.2763,'k','Kent'],['Sevenoaks',51.2724,0.1909,'k','Kent'],['Folkestone',51.0814,1.1695,'k','Kent'],
['Dover',51.1279,1.3134,'k','Kent'],['Margate',51.3813,1.3862,'k','Kent'],['Faversham',51.3157,0.8913,'k','Kent'],['Tenterden',51.0697,0.6893,'k','Kent'],['Rochester',51.3880,0.5055,'k','Medway']];
var map=null,marks={};
if(list){T.forEach(function(t){var b=document.createElement('button');b.type='button';b.textContent=t[0];b.addEventListener('click',function(){go(t[0]);list.querySelectorAll('button').forEach(function(x){x.classList.toggle('on',x===b)})});list.appendChild(b)})}
function popup(t){return '<b>'+t[0]+'</b><br>'+t[4]+'<br>We’re checking installers here now. Listings open in March 2027.<br><a href="/guides/heat-pumps">Start with the guides</a>'}
function init(){if(map||!window.L)return;
map=L.map(mapEl,{scrollWheelZoom:false,zoomSnap:.25}).fitBounds([[50.72,-0.95],[51.45,1.45]]);
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:14,attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'}).addTo(map);
T.forEach(function(t,i){var m=L.marker([t[1],t[2]],{icon:L.divIcon({className:'',html:'<div class="pin '+t[3]+'" style="animation-delay:'+(i*.1)+'s"></div>',iconSize:[22,22],iconAnchor:[11,11]}),title:t[0]}).addTo(map).bindPopup(popup(t));marks[t[0]]=m})}
function go(n){if(!map)init();var m=marks[n];if(!m)return;map.flyTo(m.getLatLng(),11,{duration:reduce?0:.9});setTimeout(function(){m.openPopup()},reduce?0:900)}
function load(){if(window.L){init();return}var s=document.createElement('script');s.src='/assets/vendor/leaflet.js';s.onload=init;document.head.appendChild(s)}
if('IntersectionObserver' in window){var mo=new IntersectionObserver(function(es){if(es[0].isIntersecting){mo.disconnect();load()}},{rootMargin:'300px'});mo.observe(mapEl)}else load()}
})();
(function(){var e=document.querySelector('.epc');if(!e)return;if(!('IntersectionObserver' in window)){e.classList.add('in');return}
var o=new IntersectionObserver(function(x){x.forEach(function(i){if(i.isIntersecting){e.classList.add('in');o.disconnect()}})},{threshold:.5});o.observe(e)})();
