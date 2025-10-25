"""
Pydantic 스키마 정의
API 요청/응답 데이터의 유효성 검사 및 직렬화를 위한 스키마를 정의합니다.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List

class ChatMessageRequest(BaseModel):
    """
    채팅 메시지 요청 스키마
    """
    session_id: str = Field(..., description="세션 ID", min_length=1, max_length=255)
    message: str = Field(..., description="사용자 메시지", min_length=1)
    
    class Config:
        # JSON 스키마 예제
        schema_extra = {
            "example": {
                "session_id": "session_123",
                "message": "안녕하세요! 오늘 날씨는 어떤가요?"
            }
        }

class ChatMessageResponse(BaseModel):
    """
    채팅 메시지 응답 스키마
    """
    session_id: str = Field(..., description="세션 ID")
    user_message: str = Field(..., description="사용자 메시지")
    bot_response: str = Field(..., description="챗봇 응답")
    timestamp: datetime = Field(..., description="응답 시간")
    
    class Config:
        # JSON 스키마 예제
        schema_extra = {
            "example": {
                "session_id": "session_123",
                "user_message": "안녕하세요!",
                "bot_response": "안녕하세요! 무엇을 도와드릴까요?",
                "timestamp": "2024-01-01T12:00:00Z"
            }
        }

class ChatHistoryItem(BaseModel):
    """
    개별 채팅 이력 아이템 스키마
    """
    id: int = Field(..., description="메시지 ID")
    session_id: str = Field(..., description="세션 ID")
    message_type: str = Field(..., description="메시지 타입 (user/assistant)")
    message_content: str = Field(..., description="메시지 내용")
    created_at: datetime = Field(..., description="생성 시간")
    
    class Config:
        # ORM 모드 활성화 (SQLAlchemy 모델과 호환)
        from_attributes = True

class ChatHistoryResponse(BaseModel):
    """
    채팅 이력 목록 응답 스키마
    """
    session_id: str = Field(..., description="세션 ID")
    messages: List[ChatHistoryItem] = Field(..., description="메시지 목록")
    total_count: int = Field(..., description="전체 메시지 수")
    
    class Config:
        # JSON 스키마 예제
        schema_extra = {
            "example": {
                "session_id": "session_123",
                "messages": [
                    {
                        "id": 1,
                        "session_id": "session_123",
                        "message_type": "user",
                        "message_content": "안녕하세요!",
                        "created_at": "2024-01-01T12:00:00Z"
                    },
                    {
                        "id": 2,
                        "session_id": "session_123",
                        "message_type": "assistant",
                        "message_content": "안녕하세요! 무엇을 도와드릴까요?",
                        "created_at": "2024-01-01T12:00:01Z"
                    }
                ],
                "total_count": 2
            }
        }