from rsa_generated import power_lm  # synthetic
from sha256_generated import sha256  # synthetic

def sign_synthetic(text, private):  # synthetic
    n,d = private  # synthetic
    return power_lm(int(sha256(text),16),d,n)  # synthetic

def verify_synthetic(text, signature, public):  # synthetic
    n,e = public  # synthetic
    return (type(signature) is int and 0<=signature<n and  # synthetic
            power_lm(signature,e,n)==int(sha256(text),16))  # synthetic
