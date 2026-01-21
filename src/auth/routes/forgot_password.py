from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
import random, json
from pathlib import Path

from src.auth.auth import hash_password
from src.auth.utils.email import send_otp_email
from src.auth.utils.otp_store import save_otp, verify_otp

router = APIRouter(prefix="/auth/password", tags=["Forgot Password"])

DATA_PATH = Path("src/data/register.json")

def load_users():
    with open(DATA_PATH, "r") as f:
        return json.load(f)["users"]

def save_users(users):
    with open(DATA_PATH, "w") as f:
        json.dump({"users": users}, f, indent=2)


class ForgotPasswordSchema(BaseModel):
    email: EmailStr

class VerifyOtpSchema(BaseModel):
    email: EmailStr
    otp: str

class ResetPasswordSchema(BaseModel):
    email: EmailStr
    new_password: str


@router.post("/forgot")
def forgot_password(data: ForgotPasswordSchema):
    users = load_users()
    user = next((u for u in users if u["email"] == data.email), None)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    otp = str(random.randint(100000, 999999))
    save_otp(data.email, otp)
    send_otp_email(data.email, otp)

    return {"message": "OTP sent to email"}


@router.post("/verify-otp")
def verify_forgot_otp(data: VerifyOtpSchema):
    if not verify_otp(data.email, data.otp):
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")
    return {"message": "OTP verified"}


@router.post("/reset")
def reset_password(data: ResetPasswordSchema):
    users = load_users()

    user = next((u for u in users if u["email"] == data.email), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user["hashed_password"] = hash_password(data.new_password)
    save_users(users)

    return {"message": "Password reset successful"}
