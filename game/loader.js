// the website fetches its big files side by side, and shows how much has arrived
window.LD=(function(){
var A=@@FIRST@@,B=@@LATER@@,L={f:{},d:0,n:0,b:0},t=0;
function pull(id,count){var q=(A[id]||B[id]),got=0,n=0;
 function again(e){if(count)L.d-=got;got=0;if(++n>4)throw Error('The game could not be downloaded. Please check the internet and open the page again.');return new Promise(function(r){setTimeout(r,900*n)}).then(run)}
 function run(){return fetch(q[0]).then(function(r){if(!r.ok)throw Error(r.status);if(!r.body||!count)return r.arrayBuffer().then(function(b){return new Uint8Array(b)});
  var u=new Uint8Array(q[1]),g=r.body.getReader();function step(){return g.read().then(function(s){if(s.done){if(got!=q[1])throw Error('short');return u}if(got+s.value.length>q[1])throw Error('long');u.set(s.value,got);got+=s.value.length;L.d+=s.value.length;draw();return step()})}return step()}).catch(again)}
 return run()}
function draw(){var p=Math.min(99,Math.round(60*L.d/L.n+40*Math.min(1,L.b)));if(p<=t)return;t=p;var b=document.getElementById('lbar'),c=document.getElementById('lpc');if(b)b.style.width=p+'%';if(c)c.textContent='Loading '+p+'%'}
L.people=function(){return L.pp||(L.pp=pull('ppl',false))};L.show=function(b){L.b=b;draw()};L.get=function(id){return pull(id,false)};L.first=Object.keys(A).map(function(k){return A[k][0]});
for(var k in A)L.n+=A[k][1];
// the map comes first: the town is already being built while the rest arrives
var W=Promise.all(['data','areas'].map(function(k){return L.f[k]=pull(k,true)}));W.catch(function(){});
Object.keys(A).forEach(function(k){if(!L.f[k]){L.f[k]=W.then(function(){return pull(k,true)});L.f[k].catch(function(){})}});
// then the fine pictures, while the town is being built
var h=window.matchMedia&&matchMedia('(pointer:coarse)').matches?'texmd':'texhi';
Promise.all(Object.keys(A).map(function(k){return L.f[k]})).then(L.people).then(function(){L.hi=[h,pull(h,false)];L.hi[1].catch(function(){L.hi=null})}).catch(function(){});
return L})();
