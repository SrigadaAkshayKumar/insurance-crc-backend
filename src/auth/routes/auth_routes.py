from fastapi import APIRouter, HTTPException
from src.auth import schemas, auth
import json
from pathlib import Path

router = APIRouter(prefix="/auth", tags=["Auth"])

DATA_PATH = Path("src/data/register.json")

def load_users():
    with open(DATA_PATH, "r") as f:
        return json.load(f)["users"]

def save_users(users):
    with open(DATA_PATH, "w") as f:
        json.dump({"users": users}, f, indent=2)


# =========================
# REGISTER
# =========================
@router.post("/register", response_model=schemas.UserResponse)
def register(user: schemas.UserRegister):
    users = load_users()

    if any(u["email"] == user.email for u in users):
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = {
        "id": len(users) + 1,
        "name": user.name,
        "email": user.email,
        "mobile": user.mobile,
        "hashed_password": auth.hash_password(user.password),
        "role": "user"
    }

    users.append(new_user)
    save_users(users)

    return new_user


# =========================
# LOGIN
# =========================
@router.post("/login", response_model=schemas.TokenResponse)
def login(user: schemas.UserLogin):
    users = load_users()

    db_user = next((u for u in users if u["email"] == user.email), None)

    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if not auth.verify_password(user.password, db_user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = auth.create_access_token(
        data={"sub": str(db_user["id"]), "role": db_user["role"]}
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "role": db_user["role"]
    }
