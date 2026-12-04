// Prueba de ejecución de los dos scripts con DOM simulado y API real.
// Ejecutar con Node 18+ contra una copia nueva del servidor.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const base = process.argv[2] || 'http://localhost:8080';
const app = {innerHTML:''};
const storage = () => {
  const data = new Map();
  return {getItem:k=>data.get(k)||null,setItem:(k,v)=>data.set(k,String(v)),removeItem:k=>data.delete(k)};
};
const ctx = vm.createContext({
  localStorage:storage(),sessionStorage:storage(),structuredClone,console,
  URLSearchParams, FormData:class {constructor(target){return new Map(Object.entries(target));}},
  fetch:(path,opts)=>fetch(base+path,opts),
  document:{querySelector:s=>s==='#app'?app:null,querySelectorAll:()=>[],createElement:()=>({}),head:{append(){}},body:{append(){}},activeElement:null},
  window:{scrollTo(){}},setTimeout(){},setInterval(){}
});
const run = code => vm.runInContext(code,ctx);
const event = data => ({preventDefault(){},target:data});
ctx.evt = event;
const wait = async () => {for(let i=0;i<100;i++){if(!run('pending'))return;await new Promise(r=>setTimeout(r,25));}throw Error('Acción no terminó');};
async function main(){
  const html = fs.readFileSync(__dirname+'/web/index.html','utf8');
  run(html.split('<script>')[1].split('</script>')[0]);
  run(fs.readFileSync(__dirname+'/web/app.js','utf8'));
  assert.match(app.innerHTML,/Iniciar sesión/);
  await run("submitLogin(evt({email:'estudiante@uas.cl',password:'Campus123'}))");
  assert.match(app.innerHTML,/Menú del día/);
  run("fav(1)"); await wait();
  assert.equal(run('db.favorites.includes(1)'),true);
  run("go('favorites')"); assert.match(app.innerHTML,/Mis favoritos/);
  run("add(1,1);go('cart')"); assert.match(app.innerHTML,/Confirmar y pagar/);
  run("reserve()"); await wait(); assert.match(app.innerHTML,/Confirmar pago/);
  run("method='Webpay';pay()"); await wait(); assert.match(app.innerHTML,/Ticket de retiro/);
  const id=run('selected');
  run("logout();authMode='admin';render()");
  await run("submitLogin(evt({email:'admin@uas.cl',password:'Admin123'}))");
  assert.match(app.innerHTML,/Selecciona tu lugar de trabajo/);
  run("saveWorkplace(evt({id:1}))"); await wait();
  assert.match(app.innerHTML,/Panel de cocina/);
  for(let i=0;i<3;i++){run("advance("+id+")");await wait();}
  assert.equal(run("db.orders.find(o=>o.id==="+id+").status"),'ENTREGADO');
  run("go('points')"); assert.match(app.innerHTML,/Sedes y puntos de venta/);
  run("go('catalog')"); assert.match(app.innerHTML,/Catálogo y stock/);
  run("go('reports')"); assert.match(app.innerHTML,/Reportes/);
  console.log('OK: arranque, login, favoritos, carrito, pago, cocina, sedes, catálogo y reportes.');
}
main().catch(e=>{console.error(e);process.exitCode=1;});
