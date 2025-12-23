from fastapi import FastAPI, HTTPException, Header, Query
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="Bank API", version="1.0")

# --------------------
# Fake Database
# --------------------
users = {
    "erum": {
        "token": "erum-token",
        "balance": 5000
    },
    "mehdia": {
        "token": "mehdia-token",
        "balance": 10000
    }
}

# --------------------
# Models
# --------------------
class TransferRequest(BaseModel):
    to_user: str   # amount yahan nahi hoga

# --------------------
# Authentication
# --------------------
def authenticate(token: str):
    for username, data in users.items():
        if data["token"] == token:
            return username
    raise HTTPException(status_code=401, detail="Invalid or missing token")

# --------------------
# Routes
# --------------------
@app.get("/")
async def root():
    return {"message": "Bank API running 🚀"}

# --------------------
# Check Balance
# --------------------
@app.get("/balance")
async def balance(
    authorization: Optional[str] = Header(None),
    token: Optional[str] = Query(None)
):
    auth_token = authorization or token
    if not auth_token:
        raise HTTPException(status_code=401, detail="Token required")

    user = authenticate(auth_token)
    return {
        "user": user,
        "balance": users[user]["balance"]
    }

# --------------------
# FIXED TRANSFER (1000 RUPEES)
# --------------------
@app.post("/transfer")
async def transfer_fixed_amount(
    request: TransferRequest,
    authorization: Optional[str] = Header(None),
    token: Optional[str] = Query(None)
):
    auth_token = authorization or token
    if not auth_token:
        raise HTTPException(status_code=401, detail="Token required")

    sender = authenticate(auth_token)

    # ✅ FIXED amount inside code
    TRANSFER_AMOUNT = 1000

    if request.to_user not in users:
        raise HTTPException(
            status_code=404,
            detail=f"Receiver '{request.to_user}' not found"
        )

    if users[sender]["balance"] < TRANSFER_AMOUNT:
        raise HTTPException(status_code=400, detail="Insufficient balance")

    sender_before = users[sender]["balance"]
    receiver_before = users[request.to_user]["balance"]

    # actual transfer
    users[sender]["balance"] -= TRANSFER_AMOUNT
    users[request.to_user]["balance"] += TRANSFER_AMOUNT

    return {
        "message": f"Erum ne Mehdia ko {TRANSFER_AMOUNT} rupees transfer kiye hain",
        "amount_transferred": TRANSFER_AMOUNT,
        "sender_balance_before": sender_before,
        "sender_balance_after": users[sender]["balance"],
        "receiver_balance_before": receiver_before,
        "receiver_balance_after": users[request.to_user]["balance"]
    }
