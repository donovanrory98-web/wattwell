(function(){var t=new Date();t.setHours(0,0,0,0);document.querySelectorAll('[data-days]').forEach(function(el){var n=Math.round((new Date(el.getAttribute('data-days')+'T00:00:00')-t)/864e5);
if(n>=0){el.innerHTML=n+'<i>'+(n===1?'day':'days')+' left</i>';el.setAttribute('aria-label',n+' days left')}else{el.textContent='Ended'}});})();(function(){var f=document.getElementById('chk');if(!f)return;var out=document.getElementById('res');
function v(n){var x=f.querySelector('input[name="'+n+'"]:checked');return x?x.value:''}
function days(){var t=new Date();t.setHours(0,0,0,0);return Math.round((new Date('2027-03-31T00:00:00')-t)/864e5)}
function run(){var tech=v('tech'),where=v('where'),fuel=v('fuel'),d=days(),open=d>=0;
f.querySelector('[data-for="hp"]').hidden=tech!=='hp';
var big='',lines=[];
if(tech==='hp'){if(where!=='ew'){big='No Boiler Upgrade grant';lines.push('The £7,500 Boiler Upgrade Scheme covers England and Wales only. Scotland and Northern Ireland have their own schemes.')}
else if(fuel==='oil'&&open){big='Up to £9,000 off';lines.push('Homes on oil or LPG can get £9,000 off an air or ground source heat pump until 31 March 2027, instead of the usual £7,500.')}
else{big='Up to £7,500 off';lines.push('The Boiler Upgrade Scheme takes £7,500 off an air, ground or water source heat pump. Your installer applies and takes it off the quote.')}}
else{big='No grant, but no VAT';lines.push((tech==='solar'?'Solar panels':'A home battery')+' fitted in a home has no national grant, but the VAT relief below applies.')}
if(open){lines.push('VAT: 0% if fitted by 31 March 2027 ('+d+(d===1?' day':' days')+' left). From 1 April the reduced rate applies.')}else{lines.push('VAT: the reduced rate now applies.')}
lines.push('You’ll need an MCS-certified installer'+(tech==='hp'?' for the grant.':' for most export payments.'));
out.innerHTML='<b>'+big+'</b><ul>'+lines.map(function(l){return '<li>'+l+'</li>'}).join('')+'</ul><a class="btn" href="'+(tech==='hp'?'/guides/boiler-upgrade-scheme':tech==='solar'?'/guides/solar-panels':'/guides/home-batteries')+'">Read the full rules</a>'}
f.addEventListener('change',run);run()})();
