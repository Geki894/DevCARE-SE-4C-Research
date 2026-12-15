from common import *
from agreement import score
import zipfile
assert score([('0','0'),('1','1')])['kappa']==1
assert score([('0','1'),('1','0')])['kappa']==-1
assert score([('0','0')])['kappa'] is None
assert score([('0','1'),('0','0'),('1','1'),('1','0')])['kappa']==0
for f,d in load('frozen.json').items():assert sha(Path(f).read_bytes())==d
for link in re.findall(r'\]\(([^)]+)\)',Path('KET-LUAN.md').read_text(encoding='utf8')):
 if not link.startswith('https://'):assert Path(link).is_file(),link
labels={x['case']:x for x in read('reference.csv')}
assert len(labels)==701
files=read('files.csv')
for x in files:
 for r in rules:assert int(x[r])==int(int(x[r+'_head'])>int(x[r+'_base']) and int(x[r+'_on_added'])>0)
for k,x in labels.items():
 rows=[a for a in files if a['case']==k]
 assert len(rows)==int(x['files'])>0
 assert all(x[r]==max(y[r] for y in rows) for r in rules)
 assert x['label']==max(x[r] for r in rules)
for tag in 'AB':
 short=read('review-'+tag+'.csv');full=read('full-'+tag+'.csv')
 assert len(short)==113 and short==full[:113] and len(full)==701 and all(not x['decision'] for x in full)
 assert set(x['case'] for x in short)==set(x['case'] for x in read('audit-selection.csv'))
p=Path('DevCARE-SE-reference-v1.zip')
items=sorted(f for f in Path('.').iterdir() if f.is_file() and f.suffix in {'.py','.cjs','.md','.csv','.json','.html','.template'} and f.name not in {'install.json','agreement.json','adjudicate.csv'} and not f.name.startswith(('reviewed-','draft-')))
Path('SHA256SUMS.txt').write_text(''.join(sha(f.read_bytes())+'  '+f.name+'\n' for f in items),encoding='ascii')
with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 for f in items+[Path('SHA256SUMS.txt')]:z.write(f)
with zipfile.ZipFile(p) as z:assert z.testzip() is None
print(len(items),p.stat().st_size,sha(p.read_bytes()))
