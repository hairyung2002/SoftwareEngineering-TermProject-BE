from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.schemas import SignUpRequest, SignInRequest, ResponseData, SignInResponse
from app.utils import hash_password, verify_password, get_user_by_id, get_user_by_email
from app.session_store import active_sessions
from fastapi.responses import JSONResponse

router = APIRouter()

@router.post("/signup")
def signup(request: SignUpRequest, db: Session = Depends(get_db)):
    """회원가입"""
    # 중복 확인
    if get_user_by_id(db, request.user_id):
        return JSONResponse(
            status_code=400,
            content={
                "statusCode": 400,
                "message": "이미 존재하는 ID입니다.",
                "data": None
            }
        )

    if get_user_by_email(db, request.email):
        return JSONResponse(
            status_code=400,
            content={
                "statusCode": 400,
                "message": "이미 존재하는 이메일입니다.",
                "data": None
            }
        )

    # 사용자 생성
    new_user = User(
        user_id=request.user_id,
        password=hash_password(request.password),
        email=request.email
    )
    db.add(new_user)
    db.commit()

    return JSONResponse(
        status_code=201,
        content={
            "statusCode": 201,
            "message": "회원가입 성공",
            "data": {}
        }
    )

@router.post("/signin")
def signin(request: SignInRequest, db: Session = Depends(get_db)):
    """로그인"""
    user = get_user_by_id(db, request.user_id)

    if not user or not verify_password(request.password, user.password):
        return JSONResponse(
            status_code=401,
            content={
                "statusCode": 401,
                "message": "아이디 또는 비밀번호가 일치하지 않습니다.",
                "data": None
            }
        )

    # 세션에 저장 (실제로는 JWT 토큰 사용)
    active_sessions[request.user_id] = True

    return JSONResponse(
        status_code=200,
        content={
            "statusCode": 200,
            "message": "로그인 성공",
            "data": {
                "userId": request.user_id,
                "loginStatus": True
            }
        }
    )

@router.post("/signout")
def signout(user_id: str = None):
    """로그아웃"""
    if user_id and user_id in active_sessions:
        del active_sessions[user_id]

    return JSONResponse(
        status_code=200,
        content={
            "statusCode": 200,
            "message": "로그아웃 성공",
            "data": {}
        }
    )

def get_current_user(user_id: str = None, db: Session = Depends(get_db)):
    """현재 로그인한 사용자 확인"""
    if not user_id or user_id not in active_sessions:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다")
    return get_user_by_id(db, user_id)


