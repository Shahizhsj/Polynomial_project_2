# Project 2 - Polynomial Assignment

## Overview

This repository contains the backend implementation of the Banking Core Operations Platform from the Polynomial AI assessment pack. It is built using FastAPI and SQLAlchemy, with a local SQLite database for development and a Docker-ready deployable service.

## Key Features

- KYC onboarding for customer identity verification
- Account creation linked to verified KYC records
- Deposit, withdrawal, and transfer transaction processing
- Transaction history retrieval for audit and ledger tracking
- Error handling for missing accounts and insufficient funds
- Docker containerization for deployment
- API documentation available via FastAPI `/docs`

## Architecture

- `Backend/`
  - FastAPI backend application
  - SQLAlchemy ORM models for KYC, accounts, and transactions
  - SQLite local database with configurable production database support
- `Backend/Dockerfile`
  - Docker image for running the API
- `Backend/requirements.txt`
  - Python dependencies

## Service Flow

1. User submits KYC details to `/kyc`.
2. Backend stores KYC data and creates a customer profile.
3. User requests account creation at `/create_acc`.
4. Backend validates KYC and creates an account with a unique account number.
5. User performs deposit, withdraw, or transfer operations.
6. Backend updates balances and records transactions.
7. User retrieves transaction history from `/history/{account_id}`.

## Project Structure

- `Backend/main.py` — FastAPI app and route implementation
- `Backend/models.py` — SQLAlchemy model definitions and relationships
- `Backend/schemas.py` — Pydantic request/response schemas
- `Backend/database.py` — database connection and session setup
- `Backend/requirements.txt` — backend dependencies
- `Backend/Dockerfile` — Docker container configuration

## Setup and Run

### Option 1: Local Python Environment

```bash
cd Backend
python3 -m pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Then open:
- `http://localhost:8000/docs`
- `http://localhost:8000/redoc`

### Option 2: Docker

```bash
cd Backend
docker build -t banking-api .
docker run -p 8000:8000 banking-api
```

Backend will be available at `http://localhost:8000`.

## API Endpoints

- `POST /kyc`
  - Create a new KYC customer profile
  - Request body: `full_name`, `email`, `phone`, `pan_number`, `aadhaar_number`, `address`

- `POST /create_acc`
  - Create a bank account for an existing KYC record
  - Request body: `kyc_id`, `account_type`

- `POST /deposit`
  - Deposit funds into an account
  - Request body: `account_id`, `amount`

- `POST /withdraw`
  - Withdraw funds from an account
  - Request body: `account_id`, `amount`

- `POST /transfer`
  - Transfer funds between accounts
  - Request body: `from_account_id`, `to_account_id`, `amount`

- `GET /history/{account_id}`
  - Retrieve transaction history for a given account

## Notes

- Uploaded files and a frontend are not present in this repository.
- The current repo implements the banking backend only.
- The database is currently configured for SQLite at `Backend/data.db`.
- For PostgreSQL production use, update `Backend/database.py` with a proper `DATABASE_URL`.

## Assignment Coverage

This README reflects the implemented backend scope and highlights the remaining items needed for full assessment coverage:

- Secure KYC onboarding and account creation
- Deposit, withdrawal, and transfer transactions
- Transaction history and audit-friendly storage
- Backend API design, persistence, and error handling
- Docker deployment support

## Additional Deliverables

The following diagrams and documentation should be added to align with the assignment deliverables:

### High-Level Architecture Diagram

```mermaid
flowchart TD
    A[Client / API Consumer]
    B[FastAPI Backend]
    C[SQLite Database]

    A -->|HTTP requests| B
    B -->|SQL queries| C
```

### Deployment Diagram

```mermaid
flowchart LR
    subgraph Host
        B[Docker container: banking-api]
    end
    B --> DB[SQLite / PostgreSQL database]
```

### Component Diagram

```mermaid
flowchart LR
    UI[Client]
    API[FastAPI Backend]
    DB[Database]
    API --> DB
    UI --> API
```

### Database ER Diagram

```mermaid
erDiagram
    KYC {
        int kyc_id PK
        string full_name
        string email
        string phone
        string pan_number
        string aadhaar_number
        string address
    }
    ACCOUNTS {
        int account_id PK
        int kyc_id FK
        string account_number
        string account_type
        numeric balance
        string status
    }
    TRANSACTIONS {
        int transaction_id PK
        int from_account_id FK
        int to_account_id FK
        string transaction_type
        numeric amount
        string description
    }

    KYC ||--o{ ACCOUNTS : owns
    ACCOUNTS ||--o{ TRANSACTIONS : records
```

### Sequence Diagram

```mermaid
sequenceDiagram
    participant U as User
    participant B as Backend
    participant D as Database

    U->>B: POST /kyc
    B->>D: insert KYC record
    B-->>U: return kyc_id

    U->>B: POST /create_acc
    B->>D: verify KYC and insert account
    B-->>U: return account details

    U->>B: POST /deposit
    B->>D: update account balance, log transaction
    B-->>U: confirm deposit
```

## Troubleshooting

- If the app does not start, confirm dependencies are installed.
- If database errors occur, delete `Backend/data.db` and restart the app.
- If Docker fails, check port availability on `8000`.
