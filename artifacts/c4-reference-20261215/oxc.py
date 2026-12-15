from common import *
class OXC(TS):
 def __init__(self):
  self.p=subprocess.Popen(['node','oxc.cjs'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
if __name__=='__main__':
 engine=OXC()
 try:parse(engine,'oxc.json')
 finally:engine.close()
