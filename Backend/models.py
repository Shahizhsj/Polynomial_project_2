from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    Numeric,
    DateTime
)
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime


class KYC(Base):
    __tablename__ = "kyc"

    kyc_id = Column(Integer, primary_key=True, index=True)

    full_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    phone = Column(String(15), unique=True, nullable=False)

    pan_number = Column(String(20), unique=True, nullable=False)
    aadhaar_number = Column(String(20), unique=True, nullable=False)

    address = Column(String, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    accounts = relationship("Account", back_populates="customer")

class Account(Base):
    __tablename__ = "accounts"

    account_id = Column(Integer, primary_key=True, index=True)

    kyc_id = Column(
        Integer,
        ForeignKey("kyc.kyc_id"),
        nullable=False
    )

    account_number = Column(
        String(20),
        unique=True,
        nullable=False
    )

    account_type = Column(
        String(20),
        nullable=False
    )  # SAVINGS / CURRENT

    balance = Column(
        Numeric(15, 2),
        default=0
    )

    status = Column(
        String(20),
        default="ACTIVE"
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    # Relationships
    customer = relationship(
        "KYC",
        back_populates="accounts"
    )

    outgoing_transactions = relationship(
        "Transaction",
        foreign_keys="Transaction.from_account_id",
        back_populates="from_account"
    )

    incoming_transactions = relationship(
        "Transaction",
        foreign_keys="Transaction.to_account_id",
        back_populates="to_account"
    )

class Transaction(Base):
    __tablename__ = "transactions"

    transaction_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    from_account_id = Column(
        Integer,
        ForeignKey("accounts.account_id"),
        nullable=True
    )

    to_account_id = Column(
        Integer,
        ForeignKey("accounts.account_id"),
        nullable=True
    )

    transaction_type = Column(
        String(20),
        nullable=False
    )
    # DEPOSIT
    # WITHDRAW
    # TRANSFER

    amount = Column(
        Numeric(15, 2),
        nullable=False
    )

    description = Column(String)

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    from_account = relationship(
        "Account",
        foreign_keys=[from_account_id],
        back_populates="outgoing_transactions"
    )

    to_account = relationship(
        "Account",
        foreign_keys=[to_account_id],
        back_populates="incoming_transactions"
    )