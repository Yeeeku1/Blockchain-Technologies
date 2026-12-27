from pathlib import Path  
from subprocess import Popen,PIPE,STDOUT  
import sys,tempfile  
script=Path('console_generated.py').resolve()  
from uuid import uuid4  
d=Path('practice-'+uuid4().hex); d.mkdir()  
if True:  
 def launch(wallet):  
    return Popen([sys.executable,'-uB',str(script),'chain2.json',wallet],cwd=d,stdin=PIPE,stdout=PIPE,stderr=STDOUT,text=True)  # [AI]
 a,b=launch("wallet1.json"),launch("wallet2.json")  
 def get(p):  
    s=''  
    while not s.endswith('> '):  
        c=p.stdout.read(1)  
        if not c: raise Exception(s)  
        s+=c  
    return s  
 get(a);get(b)  
 try:  
    for proc,cmd,expected in [(a,"init","Genesis created"),(a,"new Alice","Waiting"),(b,"new Bob","Waiting"),(b,"create","Next validator"),(a,"create","Victor_bot"),(a,"send Alice Bob 30","Waiting"),(b,"list","waiting transfer"),(a,"create","Victor_bot"),(b,"accounts","available 130"),(a,"send Alice Bob 500","Not enough"),(b,"stake Bob 50","Waiting"),(a,"create","Victor_bot"),(b,"send Bob Alice 130","Not enough"),(b,"history Bob","confirmed block 3"),(b,"verify","Valid chain")]:  # [AI]
        proc.stdin.write(cmd+'\n');proc.stdin.flush() 
        out=get(proc)  
        print('Client',1 if proc is a else 2,cmd,expected in out)  
        assert expected in out,out  
 finally:  
    for p in (a,b): p.communicate("quit\n")  


