from fastapi import FastAPI,Depends,HTTPException
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter,UploadFile,File,Depends
from sqlalchemy.orm import Session
from sqlalchemy import desc
from database import session_local, engine
import models as models
from schemas import KYCCreate, AccountCreate, DepositRequest, WithdrawRequest, TransferRequest
from decimal import Decimal

app=FastAPI()
models.Base.metadata.create_all(bind=engine)


def get_db():
    db=session_local()
    try:
        yield db
    finally:
        db.close()

@app.post("/kyc")
async def create_kyc(
    data: KYCCreate,
    db: Session = Depends(get_db)
):

    customer = models.KYC(
        full_name=data.full_name,
        email=data.email,
        phone=data.phone,
        pan_number=data.pan_number,
        aadhaar_number=data.aadhaar_number,
        address=data.address
    )

    db.add(customer)
    db.commit()
    db.refresh(customer)

    return {
        "message": "KYC created",
        "kyc_id": customer.kyc_id
    }

import random


@app.post("/create_acc")
async def create_acc(
    data: AccountCreate,
    db: Session = Depends(get_db)
):

    customer = db.query(models.KYC).filter(
        models.KYC.kyc_id == data.kyc_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    account = models.Account(
        kyc_id=data.kyc_id,
        account_number=str(random.randint(1000000000, 9999999999)),
        account_type=data.account_type,
        balance=0
    )

    db.add(account)
    db.commit()
    db.refresh(account)

    return {
        "message": "Account created",
        "account_id": account.account_id,
        "account_number": account.account_number
    }


@app.post("/deposit")
async def deposit(
    data: DepositRequest,
    db: Session = Depends(get_db)
):

    account = db.query(models.Account).filter(
        models.Account.account_id == data.account_id
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    account.balance += Decimal(str(data.amount))

    transaction = models.Transaction(
        to_account_id=account.account_id,
        transaction_type="DEPOSIT",
        amount=data.amount
    )

    db.add(transaction)

    db.commit()

    return {
        "message": "Deposit successful",
        "balance": float(account.balance)
    }

@app.post("/withdraw")
async def withdraw(
    data: WithdrawRequest,
    db: Session = Depends(get_db)
):

    account = db.query(models.Account).filter(
        models.Account.account_id == data.account_id
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    if account.balance < data.amount:
        raise HTTPException(
            status_code=400,
            detail="Insufficient balance"
        )

    account.balance -= Decimal(str(data.amount))

    transaction = models.Transaction(
        from_account_id=account.account_id,
        transaction_type="WITHDRAW",
        amount=data.amount
    )

    db.add(transaction)

    db.commit()

    return {
        "message": "Withdrawal successful",
        "balance": float(account.balance)
    }
@app.post("/transfer")
async def transfer(
    data: TransferRequest,
    db: Session = Depends(get_db)
):

    sender = db.query(models.Account).filter(
        models.Account.account_id == data.from_account_id
    ).first()

    receiver = db.query(models.Account).filter(
        models.Account.account_id == data.to_account_id
    ).first()

    if not sender:
        raise HTTPException(
            status_code=404,
            detail="Sender account not found"
        )

    if not receiver:
        raise HTTPException(
            status_code=404,
            detail="Receiver account not found"
        )

    if sender.balance < data.amount:
        raise HTTPException(
            status_code=400,
            detail="Insufficient balance"
        )

    amount = Decimal(str(data.amount))
    sender.balance -= amount
    receiver.balance += amount

    transaction = models.Transaction(
        from_account_id=sender.account_id,
        to_account_id=receiver.account_id,
        transaction_type="TRANSFER",
        amount=data.amount
    )

    db.add(transaction)

    db.commit()

    return {
        "message": "Transfer successful"
    }

@app.get("/history/{account_id}")
async def history(
    account_id: int,
    db: Session = Depends(get_db)
):

    transactions = db.query(models.Transaction).filter(
        (models.Transaction.from_account_id == account_id)
        |
        (models.Transaction.to_account_id == account_id)
    ).order_by(
        desc(models.Transaction.created_at)
    ).all()

    return transactions