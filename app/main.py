"""
FastAPI 메인 애플리케이션
LLM 챗봇 API 서버를 구성합니다.
"""
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from datetime import datetime
import uuid
import os
from dotenv import load_dotenv

# 로컬 모듈 임포트
from app.database import get_db, engine, Base
from app.schemas import ChatMessageRequest, ChatMessageResponse, ChatHistoryResponse
from app.models import ChatHistory
from app.openai_service import OpenAIService
from app.chat_service import ChatService

# 환경변수 로드
load_dotenv()

# 데이터베이스 테이블 생성
Base.metadata.create_all(bind=engine)

# FastAPI 앱 생성
app = FastAPI(
    title="LLM 챗봇 API",
    description="OpenAI GPT를 사용한 챗봇 서비스 API",
    version="1.0.0",
    docs_url="/docs",  # Swagger UI 경로
    redoc_url="/redoc"  # ReDoc 경로
)

# CORS 설정 (프론트엔드와의 통신을 위해)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 실제 배포 시에는 특정 도메인만 허용
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# OpenAI 서비스 인스턴스 생성
openai_service = OpenAIService()

@app.on_event("startup")
async def startup_event():
    """
    애플리케이션 시작 시 실행되는 이벤트
    """
    print("🚀 LLM 챗봇 서비스가 시작되었습니다!")
    
    # OpenAI API 키 유효성 검사
    if not openai_service.validate_api_key():
        print("⚠️ 경고: OpenAI API 키가 유효하지 않습니다!")
    else:
        print("✅ OpenAI API 키 검증 완료!")

@app.get("/")
async def root():
    """
    루트 경로 - 서비스 상태 확인
    """
    return {
        "message": "🤖 LLM 챗봇 서비스가 정상적으로 실행 중입니다!",
        "version": "1.0.0",
        "endpoints": {
            "chat": "/chat",
            "history": "/history/{session_id}",
            "health": "/health",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    """
    헬스 체크 엔드포인트
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "llm-chatbot"
    }

@app.post("/chat", response_model=ChatMessageResponse)
async def chat_with_bot(
    request: ChatMessageRequest,
    db: Session = Depends(get_db)
):
    """
    챗봇과 대화하는 메인 엔드포인트
    
    Args:
        request: 채팅 메시지 요청 (세션 ID, 메시지 포함)
        db: 데이터베이스 세션
    
    Returns:
        ChatMessageResponse: 챗봇 응답
    """
    try:
        # 채팅 서비스 인스턴스 생성
        chat_service = ChatService(db)
        
        # 1. 사용자 메시지를 데이터베이스에 저장
        user_message_record = chat_service.save_message(
            session_id=request.session_id,
            message_type="user",
            message_content=request.message
        )
        
        # 2. 이전 대화 기록 조회 (최근 10개 메시지)
        chat_history = chat_service.get_recent_messages(
            session_id=request.session_id,
            count=10
        )
        
        # 3. OpenAI API를 사용하여 응답 생성
        bot_response = await openai_service.generate_response(
            user_message=request.message,
            chat_history=chat_history
        )
        
        # 4. 챗봇 응답을 데이터베이스에 저장
        bot_message_record = chat_service.save_message(
            session_id=request.session_id,
            message_type="assistant",
            message_content=bot_response
        )
        
        # 5. 응답 데이터 구성
        response_data = ChatMessageResponse(
            session_id=request.session_id,
            user_message=request.message,
            bot_response=bot_response,
            timestamp=bot_message_record.created_at
        )
        
        return response_data
        
    except Exception as e:
        # 에러 발생 시 HTTP 예외 발생
        error_message = f"챗봇 응답 생성 중 오류가 발생했습니다: {str(e)}"
        print(f"❌ 챗봇 에러: {error_message}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_message
        )

@app.get("/history/{session_id}", response_model=ChatHistoryResponse)
async def get_chat_history(
    session_id: str,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    특정 세션의 채팅 이력을 조회하는 엔드포인트
    
    Args:
        session_id: 조회할 세션 ID
        limit: 조회할 메시지 개수 제한 (기본값: 50)
        db: 데이터베이스 세션
    
    Returns:
        ChatHistoryResponse: 채팅 이력 목록
    """
    try:
        # 채팅 서비스 인스턴스 생성
        chat_service = ChatService(db)
        
        # 채팅 이력 조회
        chat_history = chat_service.get_chat_history(
            session_id=session_id,
            limit=limit
        )
        
        # 메시지 개수 조회
        total_count = chat_service.get_session_count(session_id)
        
        # 응답 데이터 구성
        response_data = ChatHistoryResponse(
            session_id=session_id,
            messages=[
                {
                    "id": msg.id,
                    "session_id": msg.session_id,
                    "message_type": msg.message_type,
                    "message_content": msg.message_content,
                    "created_at": msg.created_at
                }
                for msg in chat_history
            ],
            total_count=total_count
        )
        
        return response_data
        
    except Exception as e:
        error_message = f"채팅 이력 조회 중 오류가 발생했습니다: {str(e)}"
        print(f"❌ 이력 조회 에러: {error_message}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_message
        )

@app.delete("/history/{session_id}")
async def delete_chat_history(
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    특정 세션의 채팅 이력을 삭제하는 엔드포인트
    
    Args:
        session_id: 삭제할 세션 ID
        db: 데이터베이스 세션
    
    Returns:
        삭제 결과 메시지
    """
    try:
        # 채팅 서비스 인스턴스 생성
        chat_service = ChatService(db)
        
        # 채팅 이력 삭제 (실제로는 비활성화)
        success = chat_service.delete_session_history(session_id)
        
        if success:
            return {
                "message": f"세션 '{session_id}'의 채팅 이력이 성공적으로 삭제되었습니다.",
                "session_id": session_id,
                "timestamp": datetime.now().isoformat()
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="채팅 이력 삭제에 실패했습니다."
            )
        
    except Exception as e:
        error_message = f"채팅 이력 삭제 중 오류가 발생했습니다: {str(e)}"
        print(f"❌ 이력 삭제 에러: {error_message}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_message
        )

@app.post("/chat/new-session")
async def create_new_session():
    """
    새로운 채팅 세션을 생성하는 엔드포인트
    
    Returns:
        새로 생성된 세션 ID
    """
    try:
        # UUID를 사용하여 고유한 세션 ID 생성
        new_session_id = f"session_{str(uuid.uuid4())[:8]}"
        
        return {
            "session_id": new_session_id,
            "message": "새로운 채팅 세션이 생성되었습니다.",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        error_message = f"새 세션 생성 중 오류가 발생했습니다: {str(e)}"
        print(f"❌ 세션 생성 에러: {error_message}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_message
        )

# 에러 핸들러
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """
    전역 예외 처리기
    """
    print(f"❌ 예상치 못한 에러: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "서버 내부 오류가 발생했습니다.",
            "error": str(exc),
            "timestamp": datetime.now().isoformat()
        }
    )

if __name__ == "__main__":
    import uvicorn
    
    # 환경변수에서 호스트와 포트 설정
    host = os.getenv("APP_HOST", "0.0.0.0")
    port = int(os.getenv("APP_PORT", 8000))
    debug = os.getenv("DEBUG", "True").lower() == "true"
    
    print(f"🚀 서버를 시작합니다: http://{host}:{port}")
    print(f"📖 API 문서: http://{host}:{port}/docs")
    
    # Uvicorn으로 서버 실행
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=debug,  # 개발 모드에서 자동 재로드
        log_level="info"
    )