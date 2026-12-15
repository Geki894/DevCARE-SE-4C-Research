from probe import *
import zipfile
for f,h in load('sealed.json').items():assert digest(f)==h,f
Path('PROTOCOL.md').write_bytes((v1/'PROTOCOL.md').read_bytes())
for r in ('A','B'):
 assert all(x['decision']=='' for x in read(v1/('review-'+r+'.csv')))
s=read('review-log.csv')
assert len(s)==len({x['case'] for x in s})==113
assert len(read('controls.csv'))==339
assert set(x['case'] for x in read('controls.csv'))==set(x['case'] for x in s)
assert len(read('counterexamples.csv'))==4
assert len(read('all701.csv'))==701
for link in re.findall(r'\]\(([^)]+)\)',Path('KET-LUAN.md').read_text(encoding='utf8')):
 if not link.startswith('https:'):assert Path(link).is_file(),link
items=sorted(p for p in Path('.').iterdir() if p.is_file() and p.suffix in ('.md','.csv','.json','.py','.cjs'))
Path('SHA256SUMS.txt').write_text(''.join(digest(p)+'  '+p.name+'\n' for p in items),encoding='ascii')
p=Path('DevCARE-SE-audit-113.zip')
with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED) as z:
 for f in items+[Path('SHA256SUMS.txt')]:z.write(f)
with zipfile.ZipFile(p) as z:assert z.testzip()==None
print(p,p.stat().st_size,len(items),digest(p))
