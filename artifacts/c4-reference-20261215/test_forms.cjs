const {JSDOM}=require('../../DevCare_FE/node_modules/jsdom'),fs=require('node:fs'),assert=require('node:assert/strict');
const sets=[];
for(let tag of ['A','B']){
 const src=fs.readFileSync('Reviewer-'+tag+'.html','utf8');
 const dom=new JSDOM(src,{url:'https://example.invalid/',runScripts:'dangerously'});
 const w=dom.window,$=n=>w.document.getElementById(n);
 const rows=w.eval('data'),n=Number($('limit').value);sets.push(rows.slice(0,n).map(x=>x[0]).sort());
 assert.equal(rows.length,701);assert.equal(n,113);assert.equal(rows.reduce((s,v)=>s+v[4].length,0),4023);
 assert(!src.includes('MACHINE_REFERENCE')&&!src.includes('D_single')&&!src.includes('possible_replacement'));
 let output='';w.eval('download=(name,s)=>window.saved=s');
 for(let j=0;j<n;j++){
  ['q0','q1','q2'].forEach((id,k)=>$(id).value=k===0&&j%2?'1':'0');
  $('q3').value='FULL';$('note').value='UI test';$('save').click();
 }
 $('export').click();assert.equal(w.saved.split('\r\n').length,n+1);
 $('limit').value='701';$('limit').onchange();$('pending').click();assert.equal(Number($('jump').value),n+1);
 assert.equal($('bar').value,n);assert.equal($('bar').max,701);assert($('diff').href.startsWith('https://github.com/'));
 w.close();
}
assert.deepEqual(Array.from(sets[0]),Array.from(sets[1]));console.log('A/B browser simulation passed. Only simulated DOM state used.')
