"""
데이터베이스 모델 정의
챗봇의 채팅 이력을 저장하는 테이블을 정의합니다.
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.sql import func
from app.database import Base

class ChatHistory(Base):
    """
    채팅 이력을 저장하는 테이블 모델
    """
    __tablename__ = "chat_history"
    
    # 기본 키 - 자동 증가하는 정수
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # 세션 ID - 같은 대화의 메시지들을 그룹화
    session_id = Column(String(255), nullable=False, index=True)
    
    # 메시지 타입 (user: 사용자, assistant: AI 응답)
    message_type = Column(String(20), nullable=False)
    
    # 메시지 내용
    message_content = Column(Text, nullable=False)
    
    # 생성 시간 (자동으로 현재 시간 저장)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # 업데이트 시간 (자동으로 현재 시간 저장)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # 메시지 활성화 상태 (삭제된 메시지 관리용)
    is_active = Column(Boolean, default=True, nullable=False)
    
    def __repr__(self):
        """
        객체의 문자열 표현을 반환
        """
        return f"<ChatHistory(id={self.id}, session_id={self.session_id}, type={self.message_type})>"