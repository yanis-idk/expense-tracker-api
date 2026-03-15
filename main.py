import database, schemas, models, security, jwt_auth
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.security import OAuth2PasswordBearer
from typing import Annotated
from sqlalchemy import select

oauth_sheme = OAuth2PasswordBearer(tokenUrl="/login")
app = FastAPI()

@app.on_event("startup")
async def start():
    async with database.engine.begin() as conn:
        await conn.run_sync(database.base.metadata.create_all)

async def get_db():
    async with database.localsession() as db:
        yield db

info = Annotated[AsyncSession, Depends(get_db)]

async def get_token(token: Annotated[str, Depends(oauth_sheme)]):
    print("RAW TOKEN:", token)
    result = jwt_auth.verify_tokken(token)
    print("PAYLOAD:", result)
    if result is None:
        raise HTTPException(status_code=401, detail="invalid token!")
    return result

verify_token = Annotated[dict, Depends(get_token)]

@app.post("/register", response_model=schemas.UserRes, status_code=201)
async def register(db: info, user: schemas.UserReq):
    result = await db.execute(select(models.User).where(models.User.email == user.email))
    result = result.scalar_one_or_none()
    if result:
        raise HTTPException(status_code=400, detail="user already exist")
    new_user = models.User(email=user.email, password=security.hashed_pass(user.password))
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user

@app.post("/login", response_model=schemas.Token, status_code=200)
async def login(db: info, user: schemas.UserReq):
    result = await db.execute(select(models.User).where(models.User.email == user.email))
    db_user = result.scalar_one_or_none()
    if not db_user:
        raise HTTPException(status_code=401, detail="invalid credentials")
    if not security.verify_password(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="invalid credentials")
    token = jwt_auth.createtoken({"id": db_user.id, "email": db_user.email})
    return {"access_token": token, "token_type": "bearer", "current_user": db_user.id}

@app.post("/expense", response_model=schemas.ExpenseRes, status_code=201)
async def add_expense(db: info, expense: schemas.ExpenseReq, current_user: verify_token):
    new_expense = models.Expense(
        amount=expense.amount,
        category=expense.category,
        description=expense.description,
        user_id=current_user["id"]
    )
    db.add(new_expense)
    await db.commit()
    await db.refresh(new_expense)
    return new_expense

@app.get("/expense", response_model=list[schemas.ExpenseRes], status_code=200)
async def get_expenses(db: info, current_user: verify_token):
    result = await db.execute(select(models.Expense).where(models.Expense.user_id == current_user["id"]))
    return result.scalars().all()

@app.get("/expense/category/{category}", response_model=list[schemas.ExpenseRes], status_code=200)
async def get_by_category(category: str, db: info, current_user: verify_token):
    result = await db.execute(
        select(models.Expense).where(
            models.Expense.user_id == current_user["id"],
            models.Expense.category == category
        )
    )
    return result.scalars().all()

@app.get("/expense/total", status_code=200)
async def get_total(db: info, current_user: verify_token):
    result = await db.execute(select(models.Expense).where(models.Expense.user_id == current_user["id"]))
    expenses = result.scalars().all()
    total = sum(expense.amount for expense in expenses)
    return {"total": total}

@app.delete("/expense/{id}", response_model=schemas.ExpenseRes, status_code=200)
async def delete_expense(id: int, db: info, current_user: verify_token):
    result = await db.execute(
        select(models.Expense).where(
            models.Expense.id == id,
            models.Expense.user_id == current_user["id"]
        )
    )
    expense = result.scalar_one_or_none()
    if not expense:
        raise HTTPException(status_code=404, detail="expense not found")
    await db.delete(expense)
    await db.commit()
    return expense

@app.put("/expense/{id}", response_model=schemas.ExpenseRes, status_code=200)
async def update_expense(id: int, db: info, expense: schemas.ExpenseReq, current_user: verify_token):
    result = await db.execute(
        select(models.Expense).where(
            models.Expense.id == id,
            models.Expense.user_id == current_user["id"]
        )
    )
    existing = result.scalar_one_or_none()
    if not existing:
        raise HTTPException(status_code=404, detail="expense not found")
    existing.amount = expense.amount
    existing.category = expense.category
    existing.description = expense.description
    await db.commit()
    await db.refresh(existing)
    return existing