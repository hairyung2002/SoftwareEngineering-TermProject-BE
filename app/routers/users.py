from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from fastapi.responses import JSONResponse

router = APIRouter()

@router.get("")
def get_users(db: Session = Depends(get_db)):
    """유저 목록 조회"""
    try:
        users = db.query(User).all()
        users_data = [
            {"userId": user.user_id, "email": user.email}
            for user in users
        ]
        return JSONResponse(
            status_code=200,
            content={
                "statusCode": 200,
                "message": "유저 목록 조회 성공",
                "data": {"users": users_data}
            }
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "statusCode": 500,
                "message": "유저 목록을 로드하는 데 실패했습니다.",
                "data": None
            }
        )


