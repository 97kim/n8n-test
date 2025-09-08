# Flask 백엔드 서버

간단한 Flask 백엔드 서버로 회원가입 및 로그인 기능을 제공합니다.

## 기능

- ✅ 회원가입 (POST /register)
- ✅ 로그인 (POST /login)
- ✅ 사용자 목록 조회 (GET /users)
- ✅ 비밀번호 해시화
- ✅ 이메일 형식 검증
- ✅ 중복 사용자명/이메일 검증

## 설치 및 실행

### 1. 가상환경 생성 및 활성화
```bash
python -m venv venv
source venv/bin/activate  # macOS/Linux
# 또는
venv\Scripts\activate  # Windows
```

### 2. 필요한 패키지 설치
```bash
pip install -r requirements.txt
```

### 3. 서버 실행
```bash
python app.py
```

서버가 `http://localhost:5000`에서 실행됩니다.

## API 엔드포인트

### 1. 홈페이지
- **GET** `/`
- 서버 상태 확인

### 2. 회원가입
- **POST** `/register`
- **요청 본문:**
```json
{
    "username": "사용자명",
    "email": "이메일@example.com",
    "password": "비밀번호"
}
```
- **응답:** 생성된 사용자 정보

### 3. 로그인
- **POST** `/login`
- **요청 본문:**
```json
{
    "username": "사용자명",
    "password": "비밀번호"
}
```
- **응답:** 로그인된 사용자 정보

### 4. 사용자 목록
- **GET** `/users`
- **응답:** 등록된 모든 사용자 목록

## 테스트 방법

### cURL을 사용한 테스트

#### 회원가입
```bash
curl -X POST http://localhost:5000/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "password123"
  }'
```

#### 로그인
```bash
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "password123"
  }'
```

#### 사용자 목록 조회
```bash
curl http://localhost:5000/users
```

## 데이터베이스

SQLite 데이터베이스(`users.db`)를 사용하며, 서버 실행 시 자동으로 생성됩니다.

## 보안 기능

- 비밀번호는 Werkzeug의 `generate_password_hash`로 해시화
- 이메일 형식 검증
- 중복 사용자명/이메일 방지
- CORS 지원으로 프론트엔드 연동 가능
