"""
OpenAI API 서비스
OpenAI GPT 모델과 통신하여 챗봇 응답을 생성합니다.
"""
import os
from typing import List, Dict
from openai import OpenAI
from dotenv import load_dotenv

# 환경변수 로드
load_dotenv()

class OpenAIService:
    """
    OpenAI API를 사용한 챗봇 서비스 클래스
    """
    
    def __init__(self):
        """
        OpenAI 클라이언트 초기화
        """
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY 환경변수가 설정되지 않았습니다.")
        
        try:
            # OpenAI 클라이언트를 더 간단하게 초기화
            self.client = OpenAI(api_key=api_key)
        except Exception as e:
            print(f"OpenAI 클라이언트 초기화 오류: {e}")
            raise
        
        self.model = "gpt-3.5-turbo"  # 사용할 모델 (gpt-4로 변경 가능)
    
    async def generate_response(self, user_message: str, chat_history: List[Dict[str, str]] = None) -> str:
        """
        사용자 메시지에 대한 챗봇 응답을 생성합니다.
        
        Args:
            user_message (str): 사용자의 메시지
            chat_history (List[Dict]): 이전 대화 기록 (선택사항)
        
        Returns:
            str: 챗봇의 응답 메시지
        """
        try:
            # 시스템 메시지 (챗봇의 역할과 성격 정의)
            system_message = {
                "role": "system",
                "content": """당신은 친근하고 도움이 되는 AI 어시스턴트입니다. 
                사용자의 질문에 정확하고 유용한 답변을 제공하며, 
                한국어로 자연스럽고 예의바르게 대화합니다.
                모르는 것이 있으면 솔직하게 모른다고 말하고,
                항상 긍정적이고 건설적인 방향으로 대화를 이끌어갑니다."""
            }
            
            # 메시지 리스트 구성
            messages = [system_message]
            
            # 이전 대화 기록이 있으면 추가 (최근 10개 메시지만 유지)
            if chat_history:
                # 최근 10개 메시지만 컨텍스트로 사용
                recent_history = chat_history[-10:] if len(chat_history) > 10 else chat_history
                for history_item in recent_history:
                    messages.append({
                        "role": history_item["message_type"],
                        "content": history_item["message_content"]
                    })
            
            # 현재 사용자 메시지 추가
            messages.append({
                "role": "user",
                "content": user_message
            })
            
            # OpenAI API 호출
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=1000,  # 응답 최대 토큰 수
                temperature=0.7,  # 창의성 수준 (0.0 ~ 2.0)
                top_p=1.0,
                frequency_penalty=0.0,
                presence_penalty=0.0
            )
            
            # 응답 메시지 추출
            bot_response = response.choices[0].message.content.strip()
            return bot_response
            
        except Exception as e:
            # 에러 발생 시 기본 응답 반환
            print(f"OpenAI API 에러: {str(e)}")
            return f"죄송합니다. 현재 서비스에 문제가 발생했습니다. 잠시 후 다시 시도해주세요. (에러: {str(e)})"
    
    def validate_api_key(self) -> bool:
        """
        OpenAI API 키의 유효성을 검증합니다.
        
        Returns:
            bool: API 키가 유효하면 True, 아니면 False
        """
        try:
            # 간단한 API 호출로 키 유효성 검사
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=5
            )
            return True
        except Exception as e:
            print(f"API 키 검증 실패: {str(e)}")
            return False