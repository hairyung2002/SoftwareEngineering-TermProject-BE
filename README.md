# TermProject-BE

FastAPI로 구현한 사진 공유/메시지 API 서버입니다.

## 프로젝트 개요

이 프로젝트는 아래 기능을 제공합니다.

- 회원가입 / 로그인 / 로그아웃
- 유저 목록 조회
- 전체 사진 목록 조회
- 키워드 기반 사진 검색
- 사진 업로드 / 사진 정보 수정
- DM 전송 / 받은 DM 목록 조회 / 답장 / 삭제

## 실행 환경

- Python 3.13 기준으로 동작 확인
- SQLite 사용
- FastAPI + Uvicorn + SQLAlchemy

## 설치 방법

### 1) 프로젝트 폴더로 이동

```powershell
cd D:\workspace\Lecture\SoftwareEngineering\TermProject-BE
```

### 2) 가상환경 생성

```powershell
python -m venv .venv
```

### 3) 가상환경 활성화

```powershell
.\.venv\Scripts\Activate.ps1
```

만약 PowerShell 실행 정책 때문에 오류가 나면, 아래 명령을 한 번 실행한 뒤 다시 활성화하세요.

```powershell
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 4) 의존성 설치

```powershell
pip install -r requirements.txt
```

## 서버 실행 방법

아래 둘 중 하나로 실행하면 됩니다.

### 방법 1. Python으로 직접 실행

```powershell
python main.py
```

### 방법 2. Uvicorn으로 실행

```powershell
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## 접속 주소

- 메인 페이지: http://127.0.0.1:8000/
- Swagger 문서: http://127.0.0.1:8000/docs
- ReDoc 문서: http://127.0.0.1:8000/redoc

## 첫 실행 시 동작

- `main.py` 실행 시 SQLite DB 파일인 `test.db`가 자동 생성됩니다.
- 정적 파일 업로드 경로는 `static/uploads/` 입니다.
- 업로드된 파일은 `/static/uploads/...` 형태로 접근할 수 있습니다.

## API 요약

### 1. Auth

- `POST /api/auth/signup` : 회원가입
- `POST /api/auth/signin` : 로그인
- `POST /api/auth/signout` : 로그아웃

### 2. Users

- `GET /api/users` : 유저 목록 조회

### 3. Photos

- `GET /api/photos` : 전체 사진 목록 조회
- `GET /api/photos/search?keyword=cat` : 사진 검색
- `POST /api/photos` : 사진 업로드
- `PUT /api/photos/{photoId}` : 사진 정보 수정

### 4. Messages

- `POST /api/messages` : DM 전송
- `GET /api/messages` : 받은 DM 목록 조회
- `POST /api/messages/{messageId}/reply` : DM 답장
- `DELETE /api/messages/{messageId}` : DM 삭제

## 예시 실행 순서

```powershell
cd D:\workspace\Lecture\SoftwareEngineering\TermProject-BE
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

그 다음 브라우저에서 아래 주소를 열어 확인합니다.

```text
http://127.0.0.1:8000/docs
```

## 비고

- 본 프로젝트는 로컬 개발용 SQLite를 사용합니다.
- 서버 실행 전 `requirements.txt` 설치가 필요합니다.
- Python 3.13 환경에서 SQLAlchemy 호환성을 위해 의존성을 최신 2.0.x 계열로 맞췄습니다.

