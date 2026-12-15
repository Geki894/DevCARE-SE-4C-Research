from independent import inspect
from oxc import *
tests=[
('plain','if(x)y();',[1,0,0]),
('else if','if(x){}else if(z){}else foo();',[1,0,0]),
('else, both','if(x)f();else g();',[2,0,0]),
('loops','for(const x of a) send(x); for(let i in a) print(i); while(x) break; do f();while(false);for(;;) break;',[5,0,0]),
('comment','if(x) /*x*/ {f()} else {g()} // if(z) a();',[0,0,0]),
('nested right','const n=x?y:z?k:0;',[0,1,0]),
('nested left','const n=x?(y?a:b):0;',[0,1,0]),
('test only','const n=(x?a:b)?7:8;',[0,0,0]),
('nested x3','const n=x?y:z?k:q?p:0;',[0,2,0]),
('two children','const n=x?(y?a:b):(z?i:j);',[0,1,0]),
('ordinary shorthand','const n={x:x,y,z:q};',[0,0,1]),
('quoted key','const n={"x":x};',[0,0,1]),
('computed','const n={[x]:x,x:obj.x,method(){}};',[0,0,0]),
('destructure','const {x:x}=z;',[0,0,0]),
('string','const n="if(x) q(); const n={x:x};";',[0,0,0]),
('multiline','if (b)\n  t();\nconst y={a:a,b:b};',[1,0,2]),
('JSX','const y = <i>{z?1:v?2:3}</i>;',[0,1,0]),
('TypeScript','type P={x:string}; const v:P={x:x};',[0,0,1])]
if __name__=='__main__':
 comp=TS();ox=OXC();result=[]
 try:
  for k,code,expected in tests:
   fn='t.tsx' if k=='TypeScript' else 't.jsx'
   for name,fun in [('compiler',comp),('oxc',ox),('tree',inspect)]:
    val=fun(fn,code.encode())
    actual=[sum(h[0]==j for h in val.get('hits',[])) for j in range(3)]
    assert 'errors' not in val and actual==expected,(name,k,val,expected)
    result.append(dict(test=k,parser=name,expected=expected,observed=actual))
 finally:comp.close();ox.close()
 write('controls.json',result);print(len(result))
