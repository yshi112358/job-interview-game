"""
就活生データベース（シングルトン）
"""
import random
from models.student import Student

class StudentDatabase:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(StudentDatabase, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self.all_students = []
        self._generate_students()
        self._initialized = True
    
    def _generate_students(self):
        """Generate students"""
        names = [
            "Alice", "Bob", "Charlie", "Diana",
            "Eve", "Frank", "Grace", "Henry",
            "Ivy", "Jack", "Kate", "Leo"
        ]
        
        company_types = ["IT", "Manufacturing", "Trading", "Finance", "Service"]
        motivations = [
            "Want to improve technical skills", "Want to work in a team", "Want a growth environment",
            "Want to contribute to society", "Want to try new things", "Want a stable environment"
        ]
        self_prs = [
            "Leadership", "Communication skills", "Logical thinking",
            "Creativity", "Cooperation", "Responsibility"
        ]
        strengths = [
            "Programming", "Marketing", "Sales", "Planning", "Analysis", "Design"
        ]
        
        for i, name in enumerate(names):
            attributes = {
                "desired_company": random.choice(company_types),
                "motivation": random.choice(motivations),
                "self_pr": random.choice(self_prs),
                "strength": random.choice(strengths),
                "personality": random.choice(["Cheerful", "Serious", "Proactive", "Calm", "Cooperative"])
            }
            student = Student(i, name, attributes)
            self.all_students.append(student)
    
    def get_random_students(self, count: int):
        """ランダムに就活生を取得"""
        return random.sample(self.all_students, min(count, len(self.all_students)))
    
    def generate_student(self) -> Student:
        """Generate new student"""
        import random
        names = ["New Student"]
        company_types = ["IT", "Manufacturing", "Trading", "Finance", "Service"]
        attributes = {
            "desired_company": random.choice(company_types),
            "motivation": "Want to grow",
            "self_pr": "Hard worker",
            "strength": "Learning ability",
            "personality": "Positive"
        }
        return Student(len(self.all_students), random.choice(names), attributes)

