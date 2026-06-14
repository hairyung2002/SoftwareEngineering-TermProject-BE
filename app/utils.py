from sqlalchemy.orm import Session
from app.models import User
import hashlib
import os
from datetime import datetime

UPLOAD_DIR = "static/uploads"

def hash_password(password: str) -> str:
    """비밀번호를 해시합니다."""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """비밀번호를 검증합니다."""
    return hash_password(plain_password) == hashed_password

def get_user_by_id(db: Session, user_id: str):
    """user_id로 사용자를 조회합니다."""
    return db.query(User).filter(User.user_id == user_id).first()

def get_user_by_email(db: Session, email: str):
    """이메일로 사용자를 조회합니다."""
    return db.query(User).filter(User.email == email).first()

def save_upload_file(file_content: bytes, filename: str) -> str:
    """업로드된 파일을 저장하고 경로를 반환합니다."""
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    unique_filename = f"{timestamp}_{filename}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    with open(file_path, "wb") as f:
        f.write(file_content)

    return f"/static/uploads/{unique_filename}"


