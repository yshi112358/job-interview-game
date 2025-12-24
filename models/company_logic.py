"""
企業ロジック
"""
import config

class CompanyLogic:
    def __init__(self, company_type: str):
        self.company_type = company_type
    
    def calculate_affinity(self, student) -> int:
        """就活生との親和度を計算"""
        return student.calculate_match(self.company_type)

