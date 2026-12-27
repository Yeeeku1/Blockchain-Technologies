
import json, time  # [AI]
from pathlib import Path  # [AI]
from collections import Counter  # [AI]
from merkle import merkle_root  # [AI]
from sha256_generated import sha256  # [AI]
from rsa_generated import generate_keys_lm  # [AI]
from signature_generated import sign_synthetic, verify_synthetic  # [AI]

def encode(x):  # [AI]
    return json.dumps(x,sort_keys=True,separators=(",",":"))  # [AI]

def require(ok,msg):  # [AI]
    if not ok: raise ValueError(msg)  # [AI]

def write(path,x):  # [AI]
    tmp=path.with_suffix(".tmp")  # [AI]
    tmp.write_text(json.dumps(x,indent=2),encoding="utf8")  # [AI]
    tmp.replace(path)  # [AI]

def read(path):  # [AI]
    return json.loads(path.read_text(encoding="utf8"))  # [AI]

def account(wallet,name):  # artificial
    require(name and name not in wallet,"Name already used or empty")  # artificial
    pub,priv=generate_keys_lm()  # artificial
    addr=encode(pub)  # artificial
    wallet[name]=[addr,priv]  # artificial
    return addr  # artificial

def public(addr):  # [AI]
    n,e=json.loads(addr)  # [AI]
    require(type(n)==int and n.bit_length()==512 and e==65537 and encode([n,e])==addr,"Bad address")  # [AI]
    return n,e  # [AI]

def make(kind,refs,outputs,note,key=None):  # generated
    t=dict(type=kind,inputs=refs,outputs=outputs,note=note,timestamp=time.time_ns())  # generated
    t["id"]=sha256(encode(t))  # generated
    t["signatures"]=[sign_synthetic(t["id"],key)]*len(refs) if refs else []  # generated
    return t  # generated

def mint(kind,addr,name=""):  # [AI]
    return make(kind,[],[[addr,dict(genesis=50,faucet=100,reward=10)[kind],kind=="genesis"]],name)  # [AI]

class State:  # [AI]
    def __init__(self):  # [AI]
        self.u={}  # [AI]
        self.names={}  # [AI]
        self.ids=set()  # [AI]
        self.fees=Counter()  # [AI]

    def balance(self,a,locked=False):  # artificial
        return sum(v for b,v,l in self.u.values() if b==a and l==locked)  # artificial

    def apply(self,t,allowed=None):  # generated
        k,refs,outs,sigs=t["type"],t["inputs"],t["outputs"],t["signatures"]  # generated
        require(set(t)==set("type inputs outputs note timestamp id signatures".split()),"Bad fields")  # generated
        require(type(t["timestamp"]) is int and isinstance(t["note"],str),"Bad metadata")  # generated
        require(all(isinstance(z,list) for z in [refs,outs,sigs]) and outs,"Bad lists")  # generated
        require(t["id"]==sha256(encode({k:v for k,v in t.items() if k not in ("id","signatures")})),"Changed transaction")  # generated
        require(t["id"] not in self.ids,"Duplicate transaction")  # generated
        for a,v,l in outs:  # generated
            require(type(v)==int and v>0 and type(l)==bool,"Invalid amount or lock")  # generated
            public(a)  # generated
        if k in ("genesis","reward","faucet"):  # generated
            require(k==allowed and not refs and not sigs and len(outs)==1,"Invalid issuance")  # generated
            require(v==dict(genesis=50,reward=10,faucet=100)[k] and l==(k=="genesis"),"Wrong issuance")  # generated
            if k!="reward":  # generated
                name=t["note"]  # generated
                require(name.strip() and a not in self.names and name not in self.names.values(),"Repeated account")  # generated
                self.names[a]=name  # generated
        else:  # generated
            require(k in ("transfer","stake","unstake") and refs and len(sigs)==len(refs),"Bad transaction type or inputs")  # generated
            require(all(isinstance(i,str) and type(j)==int for i,j in refs),"Invalid reference")  # generated
            keys=[(i,j) for i,j in refs]  # generated
            require(len(set(keys))==len(keys),"Duplicate input")  # generated
            total=0  # generated
            for j,ref in enumerate(keys):  # generated
                require(ref in self.u,"Missing or spent input")  # generated
                owner,value,locked=self.u[ref]  # generated
                if not j: sender=owner  # generated
                require(sender==owner,"Different owners")  # generated
                require(locked==(k=="unstake"),"Wrong lock status")  # generated
                require(verify_synthetic(t["id"],sigs[j],public(owner)),"Wrong signature")  # generated
                total+=value  # generated
            require(total==sum(o[1] for o in outs),"Input/output mismatch")  # generated
            require(all(a in self.names for a,v,l in outs),"Unknown account")  # generated
            if k=="transfer":  # generated
                require(not any(l for a,v,l in outs),"Transfer cannot lock")  # generated
            else:  # generated
                require(all(a==sender for a,v,l in outs),"Wrong stake owner")  # generated
                require(any(l==(k=="stake") for a,v,l in outs),"No stake change")  # generated
                if k=="unstake":  # generated
                    require(sum(v for a,v,l in self.u.values() if l)>sum(v for a,v,l in outs if not l),"Last stake")  # generated
            for ref in keys: del self.u[ref]  # generated
        self.ids.add(t["id"])  # generated
        for i,out in enumerate(outs): self.u[t["id"],i]=out  # generated

    def choose_bot(self,prev,h):  # bot
        weights=Counter()  # bot
        for a,v,l in self.u.values():  # bot
            if l: weights[a]+=v  # bot
        ticket=int(sha256(prev+str(h)),16)%sum(weights.values())  # bot
        for a in sorted(weights):  # bot
            ticket-=weights[a]  # bot
            if ticket<0: return a  # bot

def header(h,prev,who,tx,stamp):  # [AI]
    return dict(number=h,previous_hash=prev,validator=who,time=stamp,  # [AI]
                merkle_root=merkle_root([encode(t) for t in tx]))  # [AI]

def seal(h,prev,who,tx,key):  # [AI]
    b=header(h,prev,who,tx,time.time_ns())  # [AI]
    digest=sha256(encode(b))  # [AI]
    return dict(**b,hash=digest,signature=sign_synthetic(digest,key) if h else None,transactions=tx)  # [AI]

def check_llm(s,b,h,prev):  # llm
    tx=b["transactions"]  # llm
    require(type(b["number"]) is int and b["number"]==h and b["previous_hash"]==prev,"Link or height")  # llm
    require(type(b["time"]) is int and isinstance(tx,list) and tx,"Bad block")  # llm
    who=b["validator"]  # llm
    if not h:  # llm
        require(who is None and b["signature"] is None and len(tx)==1 and tx[0]["type"]=="genesis","Wrong genesis")  # llm
        s.apply(tx[0],"genesis")  # llm
    else:  # llm
        require(who==s.choose_bot(prev,h),"Wrong validator")  # llm
        require(tx[-1]["type"]=="reward" and tx[-1]["outputs"][0][0]==who,"Wrong reward")  # llm
        for t in tx[:-1]: s.apply(t,"faucet")  # llm
        s.apply(tx[-1],"reward")  # llm
        s.fees[who]+=1  # llm
    head=header(h,prev,who,tx,b["time"])  # llm
    require(head["merkle_root"]==b["merkle_root"],"Wrong Merkle root")  # llm
    require(sha256(encode(head))==b["hash"],"Wrong block hash")  # llm
    if h: require(verify_synthetic(b["hash"],b["signature"],public(who)),"Wrong block signature")  # llm
    require(sum(v for a,v,l in s.u.values())==50+100*(len(s.names)-1)+10*h,"Wrong supply")  # llm

def replay(blocks):  # llm
    require(blocks,"Missing genesis")  # llm
    s=State()  # llm
    prev="0"*64  # llm
    for h,b in enumerate(blocks):  # llm
        try: check_llm(s,b,h,prev)  # llm
        except (ValueError,KeyError,TypeError,IndexError) as err:  # llm
            raise ValueError(f"Block {h}: {err} (llm)") from err  # llm
        prev=b["hash"]  # llm
    return s  # llm

def pending(data,s):  # [AI]
    from copy import deepcopy  # [AI]
    trial=deepcopy(s)  # [AI]
    for t in data["waiting"]: trial.apply(t,"faucet")  # [AI]
    return trial  # [AI]

def queue(data,s,w,k,name,v,target=None,note="machine-made"):  # generated
    require(type(v)==int and v>0,"Positive integer required")  # generated
    a,key=w[name]  # generated
    require(a in s.names,"Confirm account first")  # generated
    temp=pending(data,s)  # generated
    dest=a if k!="transfer" else next((b for b,n in s.names.items() if n==target),None)  # generated
    require(dest,"Unknown receiver")  # generated
    refs=[]  # generated
    total=0  # generated
    for ref,(owner,amount,lock) in s.u.items():  # generated
        if owner==a and lock==(k=="unstake") and ref in temp.u:  # generated
            refs.append(list(ref))  # generated
            total+=amount  # generated
            if total>=v: break  # generated
    require(total>=v,"Not enough unlocked or eligible coins")  # generated
    outs=[[dest,v,k=="stake"]]  # generated
    if total>v: outs.append([a,total-v,k=="unstake"])  # generated
    t=make(k,refs,outs,note,key)  # generated
    temp.apply(t)  # generated
    data["waiting"].append(t)  # generated
    return t  # generated

def create(data,s,w):  # bot
    blocks=data["blocks"]  # bot
    h=len(blocks)  # bot
    prev=blocks[-1]["hash"]  # bot
    who=s.choose_bot(prev,h)  # bot
    name=s.names[who]  # bot
    require(name in w and w[name][0]==who,"Next validator: "+name)  # bot
    b=seal(h,prev,who,data["waiting"]+[mint("reward",who)],w[name][1])  # bot
    check_llm(s,b,h,prev)  # bot
    blocks.append(b)  # bot
    data["waiting"]=[]  # bot
    return name  # bot

def start(w):  # bot
    a=account(w,"Victor_bot")  # bot
    return dict(blocks=[seal(0,"0"*64,None,[mint("genesis",a,"Victor_bot")],None)],waiting=[])  # bot
