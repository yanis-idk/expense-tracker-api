from pydantic import BaseModel

class UserReq(BaseModel):
    email: str
    password: str

class UserRes(BaseModel):
    id: int
    email: str
    class Config:
        from_attributes = True

class ExpenseReq(BaseModel):
    amount: float
    category: str
    description: str

class ExpenseRes(BaseModel):
    id: int
    amount: float
    category: str
    description: str
    user_id: int
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    current_user: int
