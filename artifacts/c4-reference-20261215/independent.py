from common import *
sys.path.insert(0,'.deps')
from tree_sitter import Language,Parser,Query,QueryCursor
import tree_sitter_javascript as js,tree_sitter_typescript as ts,ast
def init(capsule):
 lang=Language(capsule)
 query=Query(lang,'''[(if_statement) (do_statement) (while_statement) (for_statement) (for_in_statement) (ternary_expression) (pair)] @item''')
 return Parser(lang),query
parsers={'ts':init(ts.language_typescript()),'tsx':init(ts.language_tsx()),'js':init(js.language())}
def ungroup(x):
 while x.type=='parenthesized_expression':
  sub=[a for a in x.named_children if not a.is_extra]
  if len(sub)!=1:break
  x=sub[0]
 return x
def inspect(name,b):
 parser,q=parsers.get(name.lower().split('.')[-1],parsers['js'])
 root=parser.parse(b).root_node
 if root.has_error:
  stack=[root];e=[]
  while stack:
   x=stack.pop()
   if x.is_error or x.is_missing:e.append([x.type,x.start_point.row+1])
   stack.extend(c for c in x.children if c.has_error)
  return dict(errors=e or [['unknown',1]])
 hits=[]
 def add(j,x):
  line=x.start_point.row+1;col=x.start_point.column
  pos=b[x.start_byte-col:x.start_byte]
  hits.append([j,line,len(pos.decode('utf8').encode('utf-16-le'))//2+1,x.end_point.row+1,sha(re.sub(r'\s+','',x.text.decode('utf8')).encode())[:24]])
 def body(x):
  if x is not None and x.type!='statement_block':add(0,x)
 for x in QueryCursor(q).captures(root).get('item',[]):
  field=x.child_by_field_name
  if x.type=='pair':
   k=field('key');v=ungroup(field('value'))
   if v.type!='identifier' or k.type not in ('property_identifier','string'):continue
   key=k.text.decode('utf8')
   if k.type=='string':
    try:key=ast.literal_eval(key)
    except Exception:continue
   if key==v.text.decode('utf8'):add(2,x)
  elif x.type=='ternary_expression':
   if any(ungroup(field(y)).type=='ternary_expression' for y in ('consequence','alternative')):add(1,x)
  elif x.type=='if_statement':
   body(field('consequence'))
   other=field('alternative')
   if other is not None:
    clause=next((y for y in other.named_children if not y.is_extra),None)
    if clause is not None and clause.type!='if_statement':body(clause)
  else:body(field('body'))
 return dict(hits=sorted(hits))
if __name__=='__main__':parse(inspect,'tree.json')
