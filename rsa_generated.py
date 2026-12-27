from random import SystemRandom  # from model
rng = SystemRandom()  # from model

def power_lm(a, e, n):  # from model
    out = 1  # from model
    while e:  # from model
        if e & 1:  # from model
            out = out*a % n  # from model
        a = a*a % n  # from model
        e >>= 1  # from model
    return out  # from model

def prime_lm(n):  # from model
    if n < 2: return False  # from model
    for p in (2,3,5,7,11,13,17,19,23,29,31,37,41,43):  # from model
        if n % p == 0: return n == p  # from model
    d, r = n-1, 0  # from model
    while d % 2 == 0:  # from model
        d //= 2  # from model
        r += 1  # from model
    for _ in range(24):  # from model
        x = power_lm(rng.randrange(2,n-1), d, n)  # from model
        if x in (1,n-1): continue  # from model
        for _ in range(r-1):  # from model
            x = x*x % n  # from model
            if x == n-1: break  # from model
        else: return False  # from model
    return True  # from model

def pick_lm():  # from model
    while True:  # from model
        n = rng.getrandbits(256) | (3<<254) | 1  # from model
        if (n-1)%65537 and prime_lm(n): return n  # from model

def generate_keys_lm():  # from model
    p,q = pick_lm(),pick_lm()  # from model
    while q==p: q=pick_lm()  # from model
    a,b,u,v = (p-1)*(q-1),65537,0,1  # from model
    while b:  # from model
        t = a//b  # from model
        a,b,u,v = b,a-t*b,v,u-t*v  # from model
    return (p*q,65537),(p*q,u%((p-1)*(q-1)))  # from model

def encrypt_lm(message, public):  # from model
    n,e = public  # from model
    data = message.encode()  # from model
    size = (n.bit_length()-1)//8-1  # from model
    return [power_lm(int.from_bytes(b"\x02"+data[i:i+size],"big"),e,n)  # from model
            for i in range(0,max(len(data),1),size)]  # from model

def decrypt_lm(cipher, private):  # from model
    n,d = private  # from model
    data = bytearray()  # from model
    for c in cipher:  # from model
        if not 0<=c<n: raise ValueError("Invalid ciphertext")  # from model
        x = power_lm(c,d,n)  # from model
        b = x.to_bytes((x.bit_length()+7)//8,"big")  # from model
        if not b.startswith(b"\x02"): raise ValueError("Wrong key or invalid message")  # from model
        data.extend(b[1:])  # from model
    return data.decode()  # from model

