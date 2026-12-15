const {JSDOM}=require('../../DevCare_FE/node_modules/jsdom'),fs=require('node:fs'),assert=require('node:assert/strict')
const dom=new JSDOM(fs.readFileSync('review-4C.html','utf8'),{runScripts:'dangerously'})
const doc=dom.window.document,form=doc.querySelector('#item'),group=doc.querySelector('#group'),content=doc.querySelector('#content')
assert.equal(form.value,'5ae60ce20dd3c67')
for(const t of ['0,687063','201 dòng','24 điểm rẽ nhánh','17 vị trí','dòng 73'])assert(content.textContent.includes(t),t)
let all=0,k=0,hits=0,pos=0
for(const g of group.options){
  group.value=g.value;group.onchange()
  let r=0,last=1
  for(const p of form.options){
    ++all;r++;form.value=p.value;form.onchange()
    assert(content.textContent.includes('Hạng '+r+' / '+form.options.length))
    assert(!/undefined|NaN/.test(content.textContent))
    let score=Number(content.querySelector('.lead .n').textContent.replace(',','.'))
    assert(score>=0&&score<=last);last=score
    const y=Number(content.textContent.includes('Có mức tăng vi phạm'))
    pos+=y
    if(r<=Math.ceil(form.options.length/10)){k++;hits+=y}
  }
}
assert.deepEqual([all,k,hits,pos],[629,69,63,269]);console.log('OK',all,k,hits,pos)
dom.window.close()
