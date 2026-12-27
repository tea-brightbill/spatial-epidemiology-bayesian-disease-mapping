// Run only on locally generated reports, with a browser and Playwright available.
const {chromium}=require('playwright'), fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),assert=require('assert/strict');
const url=f=>pathToFileURL(path.resolve(f)).href, read=f=>JSON.parse(fs.readFileSync('results/'+f+'.json','utf8'));
(async()=>{
const b=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking']})
try{
for(const width of [1366,390]){
const context=await b.newContext({viewport:{width,height:900},offline:true})
const p=await context.newPage(),errors=[]
p.on('pageerror',e=>errors.push(e.message));p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())})
p.setDefaultTimeout(15000)
if(process.argv.includes('--report')){
 await p.goto(url('report/Study.html'))
 const state=await p.evaluate(()=>[document.querySelectorAll('section').length,
 [...document.querySelectorAll('nav a')].every(a=>document.getElementById(a.hash.slice(1))),
 [...document.images].filter(i=>i.complete&&i.naturalWidth>500).length,document.body.scrollWidth<=innerWidth+1])
 assert.deepEqual(state,[22,true,10,true]);console.log('Report',width,state)
}
await p.goto(url('atlas/index.html'))
await p.waitForSelector('path.chosen')
const active=()=>p.evaluate(()=>document.activeElement.id)
const key=k=>p.keyboard.press(k)
await key('Tab');await key('Tab');assert.equal(await active(),'metric')
await key('ArrowDown');assert.equal(await p.locator('#metric').inputValue(),'width')
await key('Tab');assert.equal(await active(),'county')
await key('ArrowDown');assert.equal(await p.locator('h2').innerText(),'Alexander')
await key('Tab');await key('Enter');assert.equal(await active(),'detail')
await p.locator('#county').focus();await key('Tab');await key('Tab')
assert.equal(await active(),'reset')
await key('Enter');assert.equal(await p.locator('#metric').inputValue(),'bym')
assert.equal(await p.locator('h2').innerText(),'Alamance')
await p.locator('summary').focus();await key('Enter')
assert.equal(await p.locator('details').evaluate(e=>e.open),true);await key('Enter')
await p.locator('#metric').focus();await key('Home')
await p.evaluate(()=>{document.activeElement.blur();scrollTo(0,0)})
const test=await p.evaluate(()=>{
 const $=name=>document.getElementById(name), paths=[...document.querySelectorAll('path')]
 const eq=(a,b)=>{if(a!==b)throw Error(JSON.stringify([a,b]))}
 const num=(x,d)=>x.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d})
 const gold=new Map(rows.map(r=>[r.fips,r]))
 const expected={bym:[0,7],width:[0,6],p:[0,1],arate:[0,10],brate:[0,10],abirths:[0,22000],apearson:[-7,7],bpearson:[-7,7],alocal:[-5,5],blocal:[-5,5],eb:[0,7],iid:[0,7],score:[-2,2]}
 let n=0
 for(const o of $('metric').options){
  $('metric').value=o.value;$('metric').dispatchEvent(new Event('change'))
  const [min,max]=expected[o.value],dec=o.value==='abirths'?0:2
  const ticks=[...$('ticks').children].map(q=>q.textContent)
  eq(ticks.length,5)
  ticks.forEach((v,i)=>eq(v,num(min+i*(max-min)/4,dec)))
  if(!$('ramp').style.background.includes('linear-gradient')||!$('unit').textContent.length||!$('interpret').textContent.length||!$('explain').textContent.length)throw Error('Legend '+o.value)
  if(rows.some(r=>r[o.value]<min || r[o.value]>max))throw Error('Color range '+o.value)
  const colors=new Set(paths.map(path=>path.getAttribute('fill')))
  if(colors.size<12)throw Error('Color variation '+o.value)
  for(const path of paths){
   const r=gold.get(path.dataset.fips)
   path.dispatchEvent(new MouseEvent('click'))
   eq($('county').value,r.fips);eq(document.querySelector('h2').textContent,r.name)
   eq($('value').textContent.trim(),num(r[o.value],dec))
   if(!path.classList.contains('chosen')||!path.getAttribute('fill').startsWith('rgb(')||/NaN|undefined/.test($('detail').textContent))throw Error(o.text)
   const tr=$('detail').querySelectorAll('table.precision tr')
   eq(tr[1].cells[1].textContent,num(r.aholm,5));eq(tr[1].cells[2].textContent,num(r.bholm,5))
   eq(tr[2].cells[1].textContent,num(r.anew_holm,5));eq(tr[2].cells[2].textContent,num(r.bnew_holm,5))
   for (let v of [r.anew_holm_lo,r.anew_holm_hi,r.bnew_holm_lo,r.bnew_holm_hi])
     if(!$('detail').querySelector('.bands').textContent.includes(num(v,5)))throw Error('Band')
   n++
  }
 }
 return [n,paths.length,$('county').length,document.body.scrollWidth<=innerWidth+1]
})
assert.deepEqual(test,[1300,100,100,true])
await p.selectOption('#metric','alocal')
await p.selectOption('#county',{label:'Northampton'})
assert.equal(await p.locator('h2').innerText(),'Northampton')
await p.screenshot({path:'private/pages/atlas'+width+'.png',fullPage:true})
await p.locator('path[data-fips="37155"]').click({force:true})
assert.equal(await p.locator('h2').innerText(),'Robeson')
await p.click('#reset')
assert.equal(await p.locator('#metric').inputValue(),'bym')
if(process.argv.includes('--report')){
 await p.locator('.guide a').click()
 assert.ok(p.url().endsWith('Study.html#p20'))
 await p.goto(url('atlas/index.html'))
 await p.locator('header a').click();assert.ok(p.url().endsWith('Study.html'))
}
assert.deepEqual(errors,[])
console.log('Atlas',width,test,'keyboard, legends, selection, values and reset passed')
await context.close()
}
}finally{await b.close()}
})().catch(e=>{console.error(e.stack);process.exitCode=1})
