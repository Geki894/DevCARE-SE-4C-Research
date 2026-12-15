from pathlib import Path
import json,csv,math
prev=Path('../devcare-four-20261215')
def read(p):
    with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
orig=(prev/'review-4C.html').read_text(encoding='utf8')
prefix=orig[:orig.index('<div class="dim">')]
data=json.loads(orig.split('const data=',1)[1].split(';\nconst $=',1)[0])
records={r['case']:r for r in read('decision.csv') if r['split']=='repo'}
hist={(r['case'],r['rule']):r for r in read('history.csv')}
rules=['curly','no-nested-ternary','object-shorthand']
assert len(records)==len(data)==629
for x in data:
    r=records[x['id']]
    assert x['rank']==int(r['old_rank']) and x['score']==float(r['score_old'])
    x.update(oldrank=x['rank'],old=x['score'],rank=int(r['rank']),score=float(r['score']),pool=float(r['score_pool']),poolrank=int(r['pool_rank']),k=int(r['K10']))
    x['historyPool']=[[int(hist[x['id'],rule][key]) for key in ['repo_positive','repo_sites']] for rule in rules]
    assert len(x['history'])==3
    m=[sum(len(f[3][j]) for f in x['files']) for j in range(3)]
    for who,score in [('history','score'),('historyPool','pool')]:
        L=math.fsum(s*(k+1)/(n+2) for s,(k,n) in zip(m,x[who]))
        z=sum(float(r['term'+str(j)]) for j in (1,2,3))+.26*L/(1+L)
        assert abs(z-x[score])<=.000000501
def pack(d):return json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
ui=(prev/'ui.txt').read_text(encoding='utf8')
ui=ui.replace('Bản thử nghiệm 4C','C4 theo lịch sử tác giả').replace('/*DATA*/',pack(data))
ui=ui.replace('cs.push(1-rates.reduce((a,p,j)=>a*(1-p)**sites[j],1))',"""const expected=rs=>rs.reduce((v,p,j)=>v+sites[j]*p,0)
 const L=expected(rates),repoRates=x.historyPool.map(([k,n])=>(k+1)/(n+2)),poolL=expected(repoRates)
 const old=1-rates.reduce((a,p,j)=>a*(1-p)**sites[j],1)
 cs.push(L/(1+L))""")
ui=ui.replace('content.replaceChildren(lead,',"""const compare=el('article');compare.style.marginTop='16px'
 compare.append(el('h2','Điều gì thay đổi khi biết tác giả?'))
 for(const [label,score,rank,c4] of [['Tác giả',x.score,x.rank,cs[3]],['Cả kho',x.pool,x.poolrank,poolL/(1+poolL)],['Công thức tích cũ',x.old,x.oldrank,old]]){
 const p=el('p',label+' · C4 = '+fmt(c4)+' · Tổng '+fmt(score)+' · Hạng '+rank+'/'+x.size+(rank<=x.k?' · Được chọn':' · Ngoài danh sách'))
 compare.append(p)}
 compare.append(el('small','Giữ nguyên C1–C3. Với ngân sách 10%, kho này chọn '+x.k+' PR. Điểm hòa ưu tiên mở sớm rồi số PR nhỏ hơn.'))
 content.replaceChildren(lead,compare,""")
ui=ui.replace("box.append(el('p','C4 = 1 − tích (1 − tần suất đã làm trơn) mũ số vị trí.'))","""box.append(el('p','L = tổng số vị trí từng loại nhân tần suất lịch sử tương ứng. L của tác giả = '+fmt(L)+'. L của kho = '+fmt(poolL)+'.'))
     box.append(el('p','C4 = '+fmt(L)+' / (1 + '+fmt(L)+') = '+fmt(cs[3])))""")
ui=ui.replace("+' + 2) = '+fmt(rates[k])+'.'))","""+' + 2) = '+fmt(rates[k])+'. Đóng góp vào L = '+fmt(sites[k]*rates[k])+'. Cả kho có '+x.historyPool[k].join('/')+' vị trí dương, sau làm trơn = '+fmt(repoRates[k])+'.'))""")
ui=ui.replace("group.value='F04';setup();item.value='5ae60ce20dd3c67'","group.value='F09';setup();item.value='7dd5e22beac6cc3'")
ui=ui.replace('Cả kho có ','Cả kho có ')
Path('C4.html').write_text(prefix+ui,encoding='utf8')
print(len(data))
