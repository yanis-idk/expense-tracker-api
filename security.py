from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph = PasswordHasher(
    time_cost=4,memory_cost=261000,parallelism=4
)

def hashed_pass(password : str):
    hashed = ph.hash(password)
    return hashed

def verify_password(plein : str , hashed : str):
    try : 
        result = ph.verify(hashed,plein)
        return True
    except VerifyMismatchError :
        return False
    

