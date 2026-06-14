from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Message, User
from app.utils import get_user_by_id
from app.session_store import active_sessions
from pydantic import BaseModel
from fastapi.responses import JSONResponse

router = APIRouter()

class MessageSendRequest(BaseModel):
    receiver_id: str
    content: str

class MessageReplyRequest(BaseModel):
    content: str

def check_login(user_id: str = None, db: Session = Depends(get_db)):
    """로그인 확인"""
    if not user_id or user_id not in active_sessions:
        return None
    return get_user_by_id(db, user_id)

@router.post("")
def send_message(
    request: MessageSendRequest,
    user_id: str = Query(None),
    db: Session = Depends(get_db)
):
    """DM 전송"""
    # 로그인 확인
    sender = check_login(user_id, db)
    if not sender:
        return JSONResponse(
            status_code=401,
            content={
                "statusCode": 401,
                "message": "로그인이 필요합니다.",
                "data": None
            }
        )

    # 내용 확인
    if not request.content or not request.content.strip():
        return JSONResponse(
            status_code=400,
            content={
                "statusCode": 400,
                "message": "메시지 내용을 입력해주세요.",
                "data": None
            }
        )

    # 수신자 확인
    receiver = get_user_by_id(db, request.receiver_id)
    if not receiver:
        return JSONResponse(
            status_code=400,
            content={
                "statusCode": 400,
                "message": "존재하지 않는 사용자입니다.",
                "data": None
            }
        )

    # 메시지 생성
    new_message = Message(
        sender_id=sender.id,
        receiver_id=receiver.id,
        content=request.content
    )
    db.add(new_message)
    db.commit()
    db.refresh(new_message)

    return JSONResponse(
        status_code=201,
        content={
            "statusCode": 201,
            "message": "메시지 전송 성공",
            "data": {"messageId": new_message.id}
        }
    )

@router.get("")
def get_messages(user_id: str = Query(None), db: Session = Depends(get_db)):
    """받은 DM 목록 확인"""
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

    messages = db.query(Message).filter(Message.receiver_id == user.id).all()

    messages_data = [
        {
            "messageId": msg.id,
            "senderId": msg.sender.user_id,
            "receiverId": msg.receiver.user_id,
            "content": msg.content,
            "timestamp": msg.created_at.isoformat() + "Z"
        }
        for msg in messages
    ]

    return JSONResponse(
        status_code=200,
        content={
            "statusCode": 200,
            "message": "받은 DM 목록 조회 성공",
            "data": {"messages": messages_data}
        }
    )

@router.post("/{message_id}/reply")
def reply_message(
    message_id: int,
    request: MessageReplyRequest,
    user_id: str = Query(None),
    db: Session = Depends(get_db)
):
    """DM 답장"""
    # 로그인 확인
    sender = check_login(user_id, db)
    if not sender:
        return JSONResponse(
            status_code=401,
            content={
                "statusCode": 401,
                "message": "로그인이 필요합니다.",
                "data": None
            }
        )

    # 원본 메시지 확인
    original_message = db.query(Message).filter(Message.id == message_id).first()
    if not original_message:
        return JSONResponse(
            status_code=404,
            content={
                "statusCode": 404,
                "message": "메시지를 찾을 수 없습니다.",
                "data": None
            }
        )

    # 답장 메시지 생성
    reply_message_obj = Message(
        sender_id=sender.id,
        receiver_id=original_message.sender_id,
        content=request.content,
        reply_to_id=message_id
    )
    db.add(reply_message_obj)
    db.commit()
    db.refresh(reply_message_obj)

    return JSONResponse(
        status_code=201,
        content={
            "statusCode": 201,
            "message": "답장 전송 성공",
            "data": {"replyMessageId": reply_message_obj.id}
        }
    )

@router.delete("/{message_id}")
def delete_message(
    message_id: int,
    user_id: str = Query(None),
    db: Session = Depends(get_db)
):
    """DM 삭제"""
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

    message = db.query(Message).filter(Message.id == message_id).first()

    if not message:
        return JSONResponse(
            status_code=404,
            content={
                "statusCode": 404,
                "message": "메시지를 찾을 수 없습니다.",
                "data": None
            }
        )

    if message.receiver_id != user.id:
        return JSONResponse(
            status_code=403,
            content={
                "statusCode": 403,
                "message": "본인에게 수신된 메시지만 삭제할 수 있습니다.",
                "data": None
            }
        )

    db.delete(message)
    db.commit()

    return JSONResponse(
        status_code=200,
        content={
            "statusCode": 200,
            "message": "메시지 삭제 성공",
            "data": {}
        }
    )


