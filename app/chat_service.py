"""
데이터베이스 서비스
채팅 이력 저장 및 조회 기능을 제공합니다.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.models import ChatHistory
from app.schemas import ChatHistoryItem

class ChatService:
    """
    채팅 관련 데이터베이스 서비스 클래스
    """
    
    def __init__(self, db: Session):
        """
        서비스 초기화
        
        Args:
            db (Session): 데이터베이스 세션
        """
        self.db = db
    
    def save_message(self, session_id: str, message_type: str, message_content: str) -> ChatHistory:
        """
        메시지를 데이터베이스에 저장합니다.
        
        Args:
            session_id (str): 세션 ID
            message_type (str): 메시지 타입 (user 또는 assistant)
            message_content (str): 메시지 내용
        
        Returns:
            ChatHistory: 저장된 채팅 이력 객체
        """
        try:
            # 새로운 채팅 이력 객체 생성
            chat_history = ChatHistory(
                session_id=session_id,
                message_type=message_type,
                message_content=message_content,
                is_active=True
            )
            
            # 데이터베이스에 추가 및 커밋
            self.db.add(chat_history)
            self.db.commit()
            self.db.refresh(chat_history)
            
            return chat_history
            
        except Exception as e:
            # 에러 발생 시 롤백
            self.db.rollback()
            raise e
    
    def get_chat_history(self, session_id: str, limit: int = 50) -> List[ChatHistory]:
        """
        특정 세션의 채팅 이력을 조회합니다.
        
        Args:
            session_id (str): 세션 ID
            limit (int): 조회할 메시지 개수 제한
        
        Returns:
            List[ChatHistory]: 채팅 이력 목록
        """
        try:
            # 세션별 채팅 이력을 생성시간 순으로 조회
            chat_history = self.db.query(ChatHistory).filter(
                ChatHistory.session_id == session_id,
                ChatHistory.is_active == True
            ).order_by(desc(ChatHistory.created_at)).limit(limit).all()
            
            # 시간순 정렬 (오래된 것부터)
            return list(reversed(chat_history))
            
        except Exception as e:
            print(f"채팅 이력 조회 에러: {str(e)}")
            return []
    
    def get_recent_messages(self, session_id: str, count: int = 10) -> List[dict]:
        """
        최근 메시지들을 딕셔너리 형태로 반환합니다. (OpenAI API용)
        
        Args:
            session_id (str): 세션 ID
            count (int): 조회할 메시지 개수
        
        Returns:
            List[dict]: 메시지 딕셔너리 목록
        """
        try:
            # 최근 메시지들을 조회
            recent_messages = self.db.query(ChatHistory).filter(
                ChatHistory.session_id == session_id,
                ChatHistory.is_active == True
            ).order_by(desc(ChatHistory.created_at)).limit(count).all()
            
            # 딕셔너리 형태로 변환 (시간순 정렬)
            message_list = []
            for message in reversed(recent_messages):
                message_list.append({
                    "message_type": message.message_type,
                    "message_content": message.message_content
                })
            
            return message_list
            
        except Exception as e:
            print(f"최근 메시지 조회 에러: {str(e)}")
            return []
    
    def delete_session_history(self, session_id: str) -> bool:
        """
        특정 세션의 모든 채팅 이력을 삭제합니다. (실제로는 비활성화)
        
        Args:
            session_id (str): 세션 ID
        
        Returns:
            bool: 삭제 성공 여부
        """
        try:
            # 해당 세션의 모든 메시지를 비활성화
            self.db.query(ChatHistory).filter(
                ChatHistory.session_id == session_id
            ).update({"is_active": False})
            
            self.db.commit()
            return True
            
        except Exception as e:
            self.db.rollback()
            print(f"세션 삭제 에러: {str(e)}")
            return False
    
    def get_session_count(self, session_id: str) -> int:
        """
        특정 세션의 메시지 개수를 반환합니다.
        
        Args:
            session_id (str): 세션 ID
        
        Returns:
            int: 메시지 개수
        """
        try:
            count = self.db.query(ChatHistory).filter(
                ChatHistory.session_id == session_id,
                ChatHistory.is_active == True
            ).count()
            
            return count
            
        except Exception as e:
            print(f"세션 카운트 조회 에러: {str(e)}")
            return 0