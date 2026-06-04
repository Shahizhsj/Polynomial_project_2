from pydantic import BaseModel
from typing import Optional


class KYCCreate(BaseModel):
    full_name: str
    email: str
    phone: str
    pan_number: str
    aadhaar_number: str
    address: str


class AccountCreate(BaseModel):
    kyc_id: int
    account_type: str


class DepositRequest(BaseModel):
    account_id: int
    amount: float


class WithdrawRequest(BaseModel):
    account_id: int
    amount: float


class TransferRequest(BaseModel):
    from_account_id: int
    to_account_id: int
    amount: float