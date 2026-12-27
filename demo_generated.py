from ledger_generated import *  
from rsa_generated import encrypt_lm,decrypt_lm,power_lm,prime_lm  
from copy import deepcopy  
import sys  

def reject_artificial(f,reason):  
    try: f()  
    except ValueError as e:  
        assert reason in str(e),e  
        print("Rejected:",e)  
    else: raise AssertionError(reason)  

def demo_artificial():  
    w={}  
    d=start(w)  
    s=replay(d["blocks"])  
    a=account(w,"Alice_artificial")  
    b=account(w,"Bob_artificial")  
    pub,priv=public(a),w["Alice_artificial"][1]  
    assert power_lm(65,17,3233)==2790 and power_lm(2790,2753,3233)==65  
    assert not prime_lm(561) and prime_lm(101)  
    for m in ["","hi","\0Hello 世界"*20]:  
        c=encrypt_lm(m,pub) 
        assert decrypt_lm(c,priv)==m  
        try: wrong=decrypt_lm(c,w["Bob_artificial"][1])  
        except ValueError: pass  
        else: assert wrong!=m  
    sig=sign_synthetic("abc",priv)  
    assert verify_synthetic("abc",sig,pub)  
    assert not verify_synthetic("abd",sig,pub) and not verify_synthetic("abc",sig,public(b))  
    print("RSA and signature cases passed")  
    A,B,V="Alice_artificial","Bob_artificial","Victor_bot"  
    d["waiting"]=[mint("faucet",a,A),mint("faucet",b,B)]  
    create(d,s,w)  
    assert s.balance(a)==s.balance(b)==100  
    reject_artificial(lambda:queue(d,s,w,"unstake",V,50),"Last stake")  
    t=queue(d,s,w,"transfer",A,30,B)  
    reject_artificial(lambda:queue(d,s,w,"transfer",A,20,B),"Not enough")  
    for amount in (0,-1,1.5):  
        reject_artificial(lambda:queue(d,s,w,"transfer",B,amount,A),"Positive") 
    for refs,outs,key,msg in [(t["inputs"]*2,[[b,200,False]],priv,"Duplicate input"),  
            (t["inputs"],[[b,99,False]],priv,"mismatch"),  
            (t["inputs"],[[b,100,False]],w[B][1],"Wrong signature"),  
            ([list(next(iter(s.u)))],[[a,50,False]],w[V][1],"Wrong lock")]:  
        reject_artificial(lambda:s.apply(make("transfer",refs,outs,"machine-made",key)),msg)  
    create(d,s,w)  
    assert (s.balance(a),s.balance(b))==(70,130) 
    print("Block 2: Alice 70, Bob 130, Victor 20 available + 50 locked")  
    reject_artificial(lambda:queue(d,s,w,"transfer",A,500,B),"Not enough")  
    queue(d,s,w,"stake",B,50) 
    assert create(d,s,w)==V  
    assert s.balance(b)==80 and s.balance(b,True)==50  
    reject_artificial(lambda:queue(d,s,w,"transfer",B,130,A),"Not enough")  
    print("Block 3: Bob 80 available + 50 locked") 
    queue(d,s,w,"transfer",B,5,A)  
    create(d,s,w) 
    queue(d,s,w,"transfer",A,2,B) 
    create(d,s,w) 
    for _ in range(60):  
        if s.fees[b]: break  
        create(d,s,w)  
    assert s.fees[b]>0  
    root=Path("evidence_demo")  
    root.mkdir(exist_ok=True)  
    write(root/"valid.json",d) 
    replay(read(root/"valid.json")["blocks"])  
    for case,reason in [("amount","Changed transaction"),("double","Duplicate transaction"),("signature","Wrong signature"),("validator","Wrong validator")]:  # [AI]
        copy=deepcopy(d)  
        block=copy["blocks"][2]  
        tx=block["transactions"][0] 
        if case=="amount": tx["outputs"][0][1]+=1  
        if case=="double": block["transactions"].insert(1,deepcopy(tx))  
        if case=="signature": tx["signatures"][0]+=1 
        if case=="validator": block["validator"]=b  
        write(root/(case+".json"),copy)  
        reject_artificial(lambda:replay(read(root/(case+".json"))["blocks"]),reason)  
    queue(d,s,w,"unstake",B,20)  
    queue(d,s,w,"stake",A,20)  
    create(d,s,w)  
    assert s.balance(b,True)==30 and s.balance(a,True)==20  
    before=len(d["blocks"])  
    winners=[create(d,s,w) for _ in range(100)]  
    write(root/"experiment.json",d)  
    verified=replay(read(root/"experiment.json")["blocks"])  
    assert verified.u==s.u  
    print("Verified blocks",before,"through",before+99)  
    print("Validator | stake % | blocks won") 
    for name,pct in [(V,50),(B,30),(A,20)]: print(name,pct,winners.count(name))  
    (root/"winners.txt").write_text("\n".join({V:"A",B:"B",A:"C"}[n] for n in winners))  
    print("All checks passed. No private keys saved.")  
if __name__=="__main__":  
    if not __debug__: sys.exit("Run without -O") 
    demo_artificial()  
