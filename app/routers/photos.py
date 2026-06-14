from fastapi import APIRouter, Depends, UploadFile, File, Form, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Photo, User
from app.utils import save_upload_file, get_user_by_id
from app.session_store import active_sessions
from fastapi.responses import JSONResponse
import os

router = APIRouter()

def check_login(user_id: str = None, db: Session = Depends(get_db)):
    """로그인 확인"""
    if not user_id or user_id not in active_sessions:
        return None
    return get_user_by_id(db, user_id)

@router.post("")
async def upload_photo(
    file: UploadFile = File(...),
    description: str = Form(None),
    keywords: str = Form(None),
    user_id: str = Query(None),
    db: Session = Depends(get_db)
):
    """사진 업로드"""
    # 로그인 확인
    user = check_login(user_id, db)
    if not user:
        return JSONResponse(
            status_code=401,
            content={
                "statusCode": 401,
                "message": "로그인이 필요합니다.",
                "data": None
            }
        )

    # 파일 검증
    allowed_extensions = {".jpg", ".jpeg", ".png", ".gif", ".bmp"}
    file_ext = os.path.splitext(file.filename)[1].lower()

    if file_ext not in allowed_extensions or not file.filename:
        return JSONResponse(
            status_code=400,
            content={
                "statusCode": 400,
                "message": "올바르지 않은 이미지 형식이거나 파일이 누락되었습니다.",
                "data": None
            }
        )

    # 파일 저장
    file_content = await file.read()
    file_path = save_upload_file(file_content, file.filename)

    # 데이터베이스에 저장
    new_photo = Photo(
        uploader_id=user.id,
        file_path=file_path,
        description=description,
        keywords=keywords
    )
    db.add(new_photo)
    db.commit()
    db.refresh(new_photo)

    return JSONResponse(
        status_code=201,
        content={
            "statusCode": 201,
            "message": "사진 업로드 성공",
            "data": {"photoId": new_photo.id}
        }
    )

@router.get("")
def get_photos(user_id: str = Query(None), db: Session = Depends(get_db)):
    """전체 사진 목록 조회"""
    # 로그인 확인
    user = check_login(user_id, db)
    if not user:
        return JSONResponse(
            status_code=401,
            content={
                "statusCode": 401,
                "message": "사진을 조회하려면 로그인이 필요합니다.",
                "data": None
            }
        )

    photos = db.query(Photo).all()
    photos_data = [
        {
            "photoId": photo.id,
            "uploaderId": photo.uploader.user_id,
            "filePath": photo.file_path,
            "description": photo.description,
            "keywords": photo.keywords
        }
        for photo in photos
    ]

    return JSONResponse(
        status_code=200,
        content={
            "statusCode": 200,
            "message": "전체 사진 목록 조회 성공",
            "data": {"photos": photos_data}
        }
    )

@router.get("/search")
def search_photos(keyword: str = Query(...), db: Session = Depends(get_db)):
    """키워드로 사진 검색"""
    photos = db.query(Photo).filter(
        (Photo.keywords.ilike(f"%{keyword}%")) |
        (Photo.description.ilike(f"%{keyword}%"))
    ).all()

    results = [
        {
            "photoId": photo.id,
            "uploaderId": photo.uploader.user_id,
            "filePath": photo.file_path,
            "description": photo.description,
            "keywords": photo.keywords
        }
        for photo in photos
    ]

    return JSONResponse(
        status_code=200,
        content={
            "statusCode": 200,
            "message": "키워드 검색 성공",
            "data": {
                "keyword": keyword,
                "results": results
            }
        }
    )

@router.put("/{photo_id}")
def edit_photo(
    photo_id: int,
    description: str = Form(None),
    keywords: str = Form(None),
    user_id: str = Query(None),
    db: Session = Depends(get_db)
):
    """사진 정보 수정"""
    # 로그인 확인
    user = check_login(user_id, db)
    if not user:
        return JSONResponse(
            status_code=401,
            content={
                "statusCode": 401,
                "message": "로그인이 필요합니다.",
                "data": None
            }
        )

    photo = db.query(Photo).filter(Photo.id == photo_id).first()

    if not photo:
        return JSONResponse(
            status_code=404,
            content={
                "statusCode": 404,
                "message": "사진을 찾을 수 없습니다.",
                "data": None
            }
        )

    if photo.uploader_id != user.id:
        return JSONResponse(
            status_code=403,
            content={
                "statusCode": 403,
                "message": "본인이 업로드한 사진만 수정할 수 있습니다.",
                "data": None
            }
        )

    if description:
        photo.description = description
    if keywords:
        photo.keywords = keywords

    db.commit()

    return JSONResponse(
        status_code=200,
        content={
            "statusCode": 200,
            "message": "사진 정보 수정 성공",
            "data": {}
        }
    )


