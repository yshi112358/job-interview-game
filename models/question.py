"""
質問モデル
"""
from enum import Enum

class CostType(Enum):
    AP = "AP"  # Action Points

class Scope(Enum):
    ALL = "All"
    INDIVIDUAL = "Individual"

class Question:
    def __init__(self, text: str, cost_type: CostType, cost_value: int, target_scope: Scope):
        self.text = text
        self.cost_type = cost_type
        self.cost_value = cost_value
        self.target_scope = target_scope

