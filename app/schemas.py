from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

# 공통 응답 포맷
class ResponseData(BaseModel):
    status_code: int
    message: str
    data: Optional[dict] = None

# Auth Schemas
class SignUpRequest(BaseModel):
    user_id: str
    password: str
    email: str

class SignInRequest(BaseModel):
    user_id: str
    password: str

class SignInResponse(BaseModel):
    user_id: str
    login_status: bool

# User Schemas
class UserResponse(BaseModel):
    user_id: str
    email: str

class UserListResponse(BaseModel):
    users: List[UserResponse]

# Photo Schemas
class PhotoUploadRequest(BaseModel):
    description: Optional[str] = None
    keywords: Optional[str] = None

class PhotoEditRequest(BaseModel):
    description: Optional[str] = None
    keywords: Optional[str] = None

class PhotoResponse(BaseModel):
    photo_id: int
    uploader_id: str
    file_path: str
    description: Optional[str]
    keywords: Optional[str]

class PhotoListResponse(BaseModel):
    photos: List[PhotoResponse]

class PhotoSearchResponse(BaseModel):
    keyword: str
    results: List[PhotoResponse]

# Message Schemas
class MessageSendRequest(BaseModel):
    receiver_id: str
    content: str

class MessageReplyRequest(BaseModel):
    content: str

class MessageResponse(BaseModel):
    message_id: int
    sender_id: str
    receiver_id: str
    content: str
    timestamp: datetime

class MessageListResponse(BaseModel):
    messages: List[MessageResponse]

