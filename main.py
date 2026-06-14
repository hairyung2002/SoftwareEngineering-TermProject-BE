from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os
from app.database import Base, engine
from app import models  # noqa: F401
from app.routers import auth, users, photos, messages

# 테이블 생성
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Photo Sharing API", version="1.0.0")

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static 파일 마운트
os.makedirs("static/uploads", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# 라우터 포함
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(photos.router, prefix="/api/photos", tags=["Photos"])
app.include_router(messages.router, prefix="/api/messages", tags=["Messages"])

@app.get("/")
def read_root():
    return {"message": "Photo Sharing Site Project API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

