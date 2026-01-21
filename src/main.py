from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api import api_router
from src.policy.routes.policy import router as policy_router
from src.auth.routes.auth_routes import router as auth_router
from src.auth.routes.auth_otp_routes import router as register_otp_router
from src.auth.routes.forgot_password import router as forgot_password_router
from src.fraud.fraud_route import router as fraud_router
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "https://insurance-comparison-assistant.onrender.com",
    "http://127.0.0.1:3000",],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.get("/")
def root():
    return {"message": "Server running"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/api/test")
def test():
    return {"message": "Hello from FastAPI"}

app.include_router(
    api_router,
    prefix="/api",
    tags=["internal"]
)
app.include_router(
    policy_router,
    prefix="/policies",
    tags=["policies"]
)

app.include_router(fraud_router)
app.include_router(auth_router)
app.include_router(register_otp_router)
app.include_router(forgot_password_router)
