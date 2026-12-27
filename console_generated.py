from ledger_generated import *  # assistant
from contextlib import contextmanager  # assistant
from shlex import split  # assistant
import sys  # assistant

@contextmanager  # assistant
def guard_artificial(path):  # assistant
    lock=path.with_suffix(".lock")  # assistant
    try: lock.mkdir()  # assistant
    except FileExistsError: raise ValueError("Another writer is active. Retry.")  # assistant
    try: yield  # assistant
    finally: lock.rmdir()  # assistant

def va_history(d,s,query=None,name=None):  # assistant
    addr=next((a for a,n in s.names.items() if n==name),None)  # assistant
    if name: require(addr,"Unknown name")  # assistant
    index={}  # assistant
    found=False  # assistant
    for h,txs in [(b["number"],b["transactions"]) for b in d["blocks"]]+[("waiting",d["waiting"])]:  # assistant
        for t in txs:  # assistant
            ins=[index[i,j] for i,j in t["inputs"]]  # assistant
            for j,o in enumerate(t["outputs"]): index[t["id"],j]=o  # assistant
            if query and not t["id"].startswith(query): continue  # assistant
            if name and not any(o[0]==addr for o in ins+t["outputs"]): continue  # assistant
            print("waiting" if h=="waiting" else f"confirmed block {h}",t["type"],t["id"])  # assistant
            print("From",[(s.names.get(a,a),v) for a,v,l in ins],"To",[(s.names.get(a,a),v,"locked" if l else "free") for a,v,l in t["outputs"]])  # assistant
            if query: print(json.dumps(t,indent=2))  # assistant
            found=True  # assistant
    if not found: print("No matching records")  # assistant

def va_command(path,wp,args):  # assistant
    cmd,*p=args  # assistant
    w=read(wp) if wp.exists() else {}  # assistant
    if cmd=="init":  # assistant
        require(not path.exists() and not w,"Use a fresh chain and wallet")  # assistant
        d=start(w)  # assistant
        write(wp,w)  # assistant
        write(path,d)  # assistant
        print("Genesis created. Victor_bot: 50 locked")  # assistant
        return  # assistant
    require(path.exists(),"Run init once in the first client")  # assistant
    d=read(path)  # assistant
    s=replay(d["blocks"])  # assistant
    trial=pending(d,s)  # assistant
    if cmd=="new":  # assistant
        name=p[0]  # assistant
        require(name not in trial.names.values(),"Name exists")  # assistant
        a=account(w,name)  # assistant
        d["waiting"].append(mint("faucet",a,name))  # assistant
        write(wp,w)  # assistant
        print("Waiting for faucet:",name,a)  # assistant
    elif cmd in ("send","stake","unstake"):  # assistant
        t=queue(d,s,w,"transfer" if cmd=="send" else cmd,p[0],int(p[2] if cmd=="send" else p[1]),p[1] if cmd=="send" else None," ".join(p[3:]) or "machine-made")  # assistant
        print("Waiting:",t["id"])  # assistant
    elif cmd=="create": print("Block",len(d["blocks"]),"by",create(d,s,w))  # assistant
    elif cmd=="verify": print("Valid chain and pending queue. Blocks:",len(d["blocks"]))  # assistant
    elif cmd=="accounts":  # assistant
        for a,n in s.names.items():  # assistant
            print(n,a[1:10],"available",s.balance(a),"locked",s.balance(a,True),"rewards",10*s.fees[a],"local" if n in w else "")  # assistant
        print("Next:",s.names[s.choose_bot(d["blocks"][-1]["hash"],len(d["blocks"]))],"Waiting:",len(d["waiting"]))  # assistant
    elif cmd=="summary":  # assistant
        for arg in p:  # assistant
            b=d["blocks"][int(arg)]  # assistant
            print("Block",b["number"]," | ",s.names.get(b["validator"],"genesis")," | time",b["time"])  # assistant
            print("Hash  ",b["hash"])  # assistant
            print("Prev  ",b["previous_hash"])  # assistant
            print("Root  ",b["merkle_root"])  # assistant
            for t in b["transactions"]:  # assistant
                print(" ",t["type"],t["id"][:12],[(s.names[a],v) for a,v,l in t["outputs"]])  # assistant
    elif cmd=="block": print(json.dumps(d["blocks"][int(p[0])],indent=2))  # assistant
    elif cmd=="tx": va_history(d,s,query=p[0])  # assistant
    elif cmd=="history": va_history(d,s,name=p[0])  # assistant
    elif cmd=="list": va_history(d,s)  # assistant
    else: raise ValueError("Unknown command")  # assistant
    if cmd in ("new","send","stake","unstake","create"): write(path,d)  # assistant

if __name__=="__main__":  # assistant
    path=Path(sys.argv[1] if len(sys.argv)>1 else "chain2.json").resolve()  # assistant
    wp=Path(sys.argv[2] if len(sys.argv)>2 else "wallet.json").resolve()  # assistant
    require(path!=wp and path.with_suffix(".tmp")!=wp and wp.with_suffix(".tmp")!=path,"Separate wallet and chain paths required")  # assistant
    print("Codex study version | init | new NAME | accounts | send FROM TO AMOUNT [NOTE]")  # assistant
    print("stake NAME AMOUNT | unstake NAME AMOUNT | create | verify | block N | list | tx ID | history NAME | quit")  # assistant
    while True:  # assistant
        print("View: virtual assistant")  # assistant
        try:  # assistant
            args=split(input("> "))  # assistant
            if not args: continue  # assistant
            if args[0] in ("quit","exit","0"): break  # assistant
            with guard_artificial(path): va_command(path,wp,args)  # assistant
        except (EOFError,KeyboardInterrupt): break  # assistant
        except (ValueError,TypeError,IndexError,KeyError,OSError) as e: print("Error:",e)  # assistant
