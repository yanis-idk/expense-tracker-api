from jose import jwt,JWTError
from datetime import datetime , timedelta

s_key = "yanis"
algorithm  = "HS256"
def createtoken(data: dict):
    to_encode = data.copy()
    expired = datetime.utcnow() + timedelta(minutes=30)
    to_encode["exp"] = expired
    token = jwt.encode(to_encode, s_key, algorithm=algorithm)
    print("CREATED TOKEN DATA:", to_encode)
    return token

def verify_tokken(token : str):
    try:
        payload = jwt.decode(token,s_key,algorithms=[algorithm])
        return payload
    except JWTError:
        return None
    