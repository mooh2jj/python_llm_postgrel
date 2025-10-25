# LLM 챗봇 서비스

OpenAI GPT와 PostgreSQL을 사용한 FastAPI 챗봇 서비스입니다.

## 📋 기능

- ✅ OpenAI GPT-3.5-turbo를 사용한 자연스러운 대화
- ✅ PostgreSQL을 통한 채팅 이력 저장 및 관리
- ✅ RESTful API 제공
- ✅ 세션별 대화 관리
- ✅ Swagger UI를 통한 API 문서 자동 생성
- ✅ CORS 지원으로 프론트엔드 연동 가능

## 🛠 기술 스택

- **Backend**: FastAPI
- **AI**: OpenAI GPT-3.5-turbo
- **Database**: PostgreSQL 15
- **ORM**: SQLAlchemy
- **Validation**: Pydantic
- **Container**: Docker & Docker Compose

## 🚀 설치 및 실행

### 1. 필수 요구사항

- Python 3.9+
- Docker & Docker Compose
- OpenAI API 키

### 2. 프로젝트 클론 및 이동

```bash
cd c:\WebStudy\ai\llm_pgvector
```

### 3. 가상환경 생성 및 활성화 (이미 생성됨)

```bash
# Windows
# 이미 가상환경이 생성되어 있으므로 활성화만 하면 됩니다
.\Scripts\activate

# 또는 PowerShell에서
.\Scripts\Activate.ps1
```

### 4. 패키지 설치

```bash
pip install -r requirements.txt
```

### 5. 환경변수 설정

`.env` 파일이 이미 생성되어 있습니다. OpenAI API 키가 설정되어 있는지 확인하세요.

### 6. PostgreSQL 실행

```bash
docker-compose up -d postgres_llm
```

### 7. FastAPI 서버 실행

```bash
# 개발 모드로 실행
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 또는 직접 실행
cd app
python main.py
```

## 📖 API 사용법

서버가 실행되면 다음 URL에서 API를 사용할 수 있습니다:

- **메인 페이지**: http://localhost:8000
- **API 문서 (Swagger)**: http://localhost:8000/docs
- **API 문서 (ReDoc)**: http://localhost:8000/redoc

### 주요 엔드포인트

#### 1. 새 세션 생성

```bash
POST /chat/new-session
```

#### 2. 챗봇과 대화

```bash
POST /chat
Content-Type: application/json

{
  "session_id": "session_12345678",
  "message": "안녕하세요! 오늘 날씨는 어떤가요?"
}
```

#### 3. 채팅 이력 조회

```bash
GET /history/{session_id}?limit=50
```

#### 4. 채팅 이력 삭제

```bash
DELETE /history/{session_id}
```

## 📝 예제 사용법

### Python 클라이언트 예제

```python
import requests
import json

# 서버 URL
BASE_URL = "http://localhost:8000"

# 1. 새 세션 생성
response = requests.post(f"{BASE_URL}/chat/new-session")
session_data = response.json()
session_id = session_data["session_id"]

print(f"새 세션 생성됨: {session_id}")

# 2. 채팅 메시지 전송
message_data = {
    "session_id": session_id,
    "message": "안녕하세요! Python에 대해 설명해주세요."
}

response = requests.post(
    f"{BASE_URL}/chat",
    headers={"Content-Type": "application/json"},
    json=message_data
)

chat_response = response.json()
print(f"사용자: {chat_response['user_message']}")
print(f"챗봇: {chat_response['bot_response']}")

# 3. 채팅 이력 조회
response = requests.get(f"{BASE_URL}/history/{session_id}")
history = response.json()

print(f"\n채팅 이력 (총 {history['total_count']}개 메시지):")
for msg in history['messages']:
    print(f"{msg['message_type']}: {msg['message_content']}")
```

### JavaScript 클라이언트 예제

```javascript
// 새 세션 생성
async function createNewSession() {
  const response = await fetch("http://localhost:8000/chat/new-session", {
    method: "POST",
  });
  const data = await response.json();
  return data.session_id;
}

// 채팅 메시지 전송
async function sendMessage(sessionId, message) {
  const response = await fetch("http://localhost:8000/chat", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      session_id: sessionId,
      message: message,
    }),
  });

  return await response.json();
}

// 사용 예제
(async () => {
  const sessionId = await createNewSession();
  console.log("새 세션 ID:", sessionId);

  const response = await sendMessage(sessionId, "안녕하세요!");
  console.log("챗봇 응답:", response.bot_response);
})();
```

## 🗃 데이터베이스 스키마

### chat_history 테이블

- `id`: 메시지 고유 ID (자동 증가)
- `session_id`: 세션 ID (같은 대화 그룹화)
- `message_type`: 메시지 타입 (user/assistant)
- `message_content`: 메시지 내용
- `created_at`: 생성 시간
- `updated_at`: 수정 시간
- `is_active`: 활성화 상태 (삭제된 메시지 관리)

## 🔧 설정

### 환경변수 (.env)

- `DATABASE_URL`: PostgreSQL 연결 URL
- `OPENAI_API_KEY`: OpenAI API 키
- `APP_HOST`: 서버 호스트 (기본값: 0.0.0.0)
- `APP_PORT`: 서버 포트 (기본값: 8000)
- `DEBUG`: 디버그 모드 (기본값: True)

### OpenAI 모델 변경

`app/openai_service.py`에서 모델을 변경할 수 있습니다:

```python
self.model = "gpt-4"  # 또는 다른 모델
```

## � PostgreSQL 연결 방법

### Docker PostgreSQL 컨테이너 연결

```bash
# 1. Docker 컨테이너 상태 확인
docker-compose ps

# 2. PostgreSQL 컨테이너 실행 (아직 실행하지 않은 경우)
docker-compose up -d postgres_llm

# 3. Docker exec를 통한 연결 (추천)
docker-compose exec postgres_llm psql -U chatbot -d chatbot

# 4. 로컬 psql 클라이언트 사용 (psql이 설치된 경우)
psql -h localhost -p 5432 -U chatbot -d chatbot

# 5. 연결 URL 사용
psql postgresql://chatbot:chatbot@localhost:5432/chatbot
```

### 기본 PostgreSQL 명령어

```sql
-- 현재 데이터베이스 확인
\c

-- 테이블 목록 조회
\dt

-- chat_history 테이블 구조 확인
\d chat_history

-- 현재 연결 정보
\conninfo

-- 종료
\q
```

### 채팅 데이터 조회

```sql
-- 모든 채팅 이력 조회 (최신 10개)
SELECT * FROM chat_history ORDER BY created_at DESC LIMIT 10;

-- 특정 세션의 채팅 조회
SELECT session_id, message_type, message_content, created_at
FROM chat_history
WHERE session_id = 'your_session_id'
ORDER BY created_at;

-- 세션별 메시지 개수
SELECT session_id, COUNT(*) as message_count
FROM chat_history
GROUP BY session_id;
```

### 연결 문제 해결

```bash
# PostgreSQL 로그 확인
docker-compose logs postgres_llm

# 실시간 로그 모니터링
docker-compose logs -f postgres_llm

# 포트 충돌 확인 (Windows)
netstat -an | findstr :5432

# 컨테이너 재시작
docker-compose restart postgres_llm
```

## �🐛 트러블슈팅

### 1. PostgreSQL 연결 오류

```bash
# Docker 컨테이너 상태 확인
docker-compose ps

# PostgreSQL 로그 확인
docker-compose logs postgres_llm

# 컨테이너 재시작
docker-compose restart postgres_llm
```

### 2. OpenAI API 키 오류

- `.env` 파일에 올바른 API 키가 설정되어 있는지 확인
- API 키에 충분한 크레딧이 있는지 확인
- 서버 재시작 후 다시 시도

### 3. 패키지 설치 오류

```bash
# 가상환경 활성화 확인
.\Scripts\activate

# pip 업그레이드
python -m pip install --upgrade pip

# 패키지 재설치
pip install -r requirements.txt --force-reinstall
```

## 📊 모니터링

### 헬스 체크

```bash
curl http://localhost:8000/health
```

### 로그 확인

서버 실행 시 콘솔에서 로그를 확인할 수 있습니다:

- ✅ 성공적인 요청
- ❌ 에러 발생
- 🚀 서버 시작/종료

## 🚀 배포

### 프로덕션 환경 설정

1. `.env` 파일에서 `DEBUG=False` 설정
2. CORS 설정에서 `allow_origins`를 특정 도메인으로 제한
3. PostgreSQL 데이터 볼륨 마운트 설정
4. HTTPS 설정 (리버스 프록시 사용 권장)

### Docker로 전체 스택 실행

`docker-compose.yml`에서 주석 처리된 `chatbot_app` 서비스의 주석을 해제하고 Dockerfile을 생성하여 컨테이너로 실행할 수 있습니다.

## 🤝 기여

이 프로젝트에 기여하고 싶으시다면:

1. 이슈를 먼저 생성해주세요
2. 기능 브랜치를 만들어주세요
3. 변경사항을 커밋해주세요
4. 풀 리퀘스트를 보내주세요

## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 있습니다.
