from probe import *
from urllib.parse import quote
checks=[
 ('1178852d4af844c','Manage.Booking/index.jsx','curly',86,16,'fetchDamageReportsByVehicle','if (!photos','Thêm hàm TripEventGallery có nhánh trả về thiếu khối lệnh. Bỏ một nhánh thiếu khối khi xóa hàm khác.'),
 ('378622a4d66a760','HackathonConfig.jsx','curly',145,125,'if (!currentContestId) {','if (!currentContestId) currentContestId','Bỏ khối ngoặc của điều kiện kiểm tra currentContestId. Số vi phạm trong file giảm khi xóa các nhánh xác định học kỳ.'),
 ('88e8069da56aad7','PrizeTable.tsx','curly',47,28,'if (!prize.targetTrackId)','if (Number.isNaN(amount))','Bỏ hai nhánh không dùng khối ở getPrizeScopeLabel, thêm nhánh thiếu khối trong hàm mới formatPrizeValue.'),
 ('e87e1405662296d','MentorTeamDetailPage.tsx','no-nested-ternary',51,77,'loadingDetail ?','sub.submissionStatus','Biểu thức điều kiện lồng nhau để hiển thị màu trạng thái nộp bài thay cho một vị trí trước đó xử lý tải dữ liệu.')]
def report():
 o=Reader()
 try:
  t={x['case']:x for x in load('diffs.json')}
  group=read('audit113.csv');records=[];note={}
  for k,tail,rule,old,new,a,b,why in checks:
   x=t[k];p=next(n for n in x['files'] if n.endswith(tail));q=x['files'][p]['old']
   base=o.get(x['folder'],x['base'],q).decode('utf8').split('\n')
   head=o.get(x['folder'],x['head'],p).decode('utf8').split('\n')
   assert a in base[old-1] and b in head[new-1]
   c=next(v for v in group if v['case']==k)
   assert c['swc_PR']==c['reference_PR']=='0'
   item=next(v for v in read('evidence.csv') if v['case']==k and p==v['path'] and rule==v['rule'])
   assert str(new) in item['myers'].split('|')
   root='https://github.com/'+x['repo']+'/blob/'
   records.append(dict(case=k,repo=x['repo'],pr=c['pr'],rule=rule,V1=0,before=item['old'],after=item['new'],base=root+x['base']+'/'+quote(q)+'#L'+str(old),head=root+x['head']+'/'+quote(p)+'#L'+str(new),observation=why))
   note[k]=why
  save('counterexamples.csv',records)
  # This is an additional sensitivity check, not a replacement label.
  direct={x['case'] for x in read('evidence.csv') if x['myers']}
  facts={}
  for label,rows in [('audit',group),('all',read('all701.csv'))]:
   assert all(r['case'] in direct or r['swc_PR']=='0' for r in rows)
   facts[label]=dict(any_anchor=sum(r['case'] in direct for r in rows),no_count_increase_but_anchor=sum(r['case'] in direct and r['swc_PR']=='0' for r in rows))
  dump('sensitivity.json',facts)
  save('review-log.csv',[dict(case=r['case'],project=r['repo'],pr=r['pr'],role=r['role'],files=r['files'],curly=r['swc'][0],no_nested_ternary=r['swc'][1],object_shorthand=r['swc'][2],label=r['swc_PR'],myers_histogram_match=int(r['swc']==r['histogram']),anchor_present=int(r['case'] in direct),evidence='SWC_AUTO',context_note=note.get(r['case'],'')) for r in group])
  print(facts)
 finally:o.close()
if __name__=='__main__':report()
