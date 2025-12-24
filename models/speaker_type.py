"""
話者タイプの列挙型
"""
from enum import Enum

class SpeakerType(Enum):
    INTERVIEWER = "Interviewer"
    STUDENT = "Student"
    SYSTEM = "System"

