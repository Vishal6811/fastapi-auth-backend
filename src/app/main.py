from fastapi import FastAPI
from src.app.routers import auth
from src.app.middleware.auth_middleware import AuthMiddleware
from src.app.db.database import init_db

app = FastAPI(title="Auth Backend", version="0.1.0")

# Initialize database
init_db()

# Add middleware
app.add_middleware(AuthMiddleware)

# Include routers
app.include_router(auth.router)

@app.get("/")
def root():
    return {"message": "Hello, Auth Backend!"}

@app.get("/ping")
def ping():
    return {"ping": "pong"}