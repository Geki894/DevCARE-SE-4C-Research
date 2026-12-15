const fs=require('node:fs'),assert=require('node:assert/strict')
const {JSDOM,VirtualConsole}=require('../../DevCare_FE/node_modules/jsdom')
const issues=[]
const vc=new VirtualConsole()
vc.on('jsdomError',e=>issues.push(e.message))
const dom=new JSDOM(fs.readFileSync('4C.html','utf8'),{runScripts:'dangerously',virtualConsole:vc})
const doc=dom.window.document,$=id=>doc.getElementById(id)
for(const [id,text] of [['good','đưa PR dương lên trước'],['equal','đưa PR dương lên trước'],['harm','đưa PR âm lên trước']]){
 $(id).click();assert($('verdict').textContent.includes(text))
}
let n=0
for(const [s,base,full,h] of [['repo','0,8932','0,9072','63/69'],['time','0,8509','0,8569','19/23'],['extra','0,5852','0,5740','5/12']]){
 $('split').value=s;$('split').onchange()
 for(const x of [base,full,h])assert($('stats').textContent.includes(x),x)
 for(const g of $('repo').options){
  $('repo').value=g.value;$('repo').onchange()
  for(const v of $('left').options){
    $('left').value=v.value;$('left').onchange()
    assert(!/undefined|NaN/.test($('cards').textContent))
    assert.equal($('cards').querySelectorAll('article').length,2)
    n++
  }
 }
}
assert.deepEqual(issues,[]);assert.equal(n,923);console.log('OK',n)
dom.window.close()
