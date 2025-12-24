"""
会話ログモデル
"""
import time
from models.speaker_type import SpeakerType

class ConversationLog:
    def __init__(self, round_number: int, speaker_type: SpeakerType, 
                 speaker_name: str, target_student_id: int, content_text: str):
        self.round_number = round_number
        self.speaker_type = speaker_type
        self.speaker_name = speaker_name
        self.target_student_id = target_student_id
        self.content_text = content_text
        self.created_at = time.time()
    
    def get_formatted_text(self) -> str:
        """Get formatted text"""
        return f"[ラウンド{self.round_number}] {self.speaker_name}: {self.content_text}"

