"""
面接セッション管理
"""
import config
from models.conversation_log import ConversationLog
from models.speaker_type import SpeakerType
from models.question import Question, CostType, Scope
from models.company_logic import CompanyLogic

class InterviewSession:
    def __init__(self, active_students, company_type=None):
        self.current_round = 1
        self.max_rounds = config.MAX_ROUNDS
        self.action_points = config.ACTION_POINTS_PER_ROUND
        self.active_students = active_students
        self.logs = []
        self.company_logic = CompanyLogic(company_type or config.DEFAULT_COMPANY_TYPE)
        self.current_cost_params = {
            "question_all": config.COST_QUESTION_ALL,
            "question_individual": config.COST_QUESTION_INDIVIDUAL
        }
        
        # Add initial log
        self.add_log("System", "Starting interview.", None)
    
    def next_round(self):
        """Move to next round"""
        if self.current_round < self.max_rounds:
            self.current_round += 1
            self.action_points = config.ACTION_POINTS_PER_ROUND
            self.add_log("System", f"Starting round {self.current_round}.", None)
        else:
            self.add_log("System", "All rounds completed.", None)
    
    def eliminate_student(self, student_id):
        """Eliminate student"""
        for student in self.active_students:
            if student.id == student_id:
                student.is_eliminated = True
                self.add_log("System", f"{student.name} has been eliminated.", student_id)
                # Remove from active list
                self.active_students = [s for s in self.active_students if not s.is_eliminated]
                break
    
    def consume_ap(self, amount) -> bool:
        """アクションポイントを消費"""
        if self.action_points >= amount:
            self.action_points -= amount
            return True
        return False
    
    def add_log(self, speaker_name: str, content_text: str, target_student_id: int = None):
        """Add log"""
        speaker_type = SpeakerType.SYSTEM if speaker_name == "System" else SpeakerType.INTERVIEWER
        log = ConversationLog(
            self.current_round,
            speaker_type,
            speaker_name,
            target_student_id or -1,
            content_text
        )
        self.logs.append(log)
    
    def ask_question(self, question: Question, target_student_id: int = None):
        """質問を実行"""
        # Store the natural language question text for AI processing
        question_text = question.text
        
        if question.target_scope == Scope.ALL:
            # 全員への質問
            cost = self.current_cost_params["question_all"]
            if not self.consume_ap(cost):
                return False
            
            # Log the question (natural language text is preserved)
            self.add_log("Interviewer", question_text, None)
            # 各就活生の回答を生成
            for student in self.active_students:
                if not student.is_eliminated:
                    response = f"{student.name}: {self._generate_response(student, question)}"
                    log = ConversationLog(
                        self.current_round,
                        SpeakerType.STUDENT,
                        student.name,
                        student.id,
                        response
                    )
                    self.logs.append(log)
        else:
            # 個人への質問
            cost = self.current_cost_params["question_individual"]
            if not self.consume_ap(cost):
                return False
            
            target_student = None
            for student in self.active_students:
                if student.id == target_student_id:
                    target_student = student
                    break
            
            if target_student:
                # Log the question (natural language text is preserved)
                self.add_log("Interviewer", question_text, target_student_id)
                response = f"{self._generate_response(target_student, question)}"
                log = ConversationLog(
                    self.current_round,
                    SpeakerType.STUDENT,
                    target_student.name,
                    target_student_id,
                    response
                )
                self.logs.append(log)
        
        return True
    
    def _generate_response(self, student, question: Question) -> str:
        """Generate student response (simple version)"""
        responses = [
            f"{student.attributes.get('motivation', 'Want to grow')}",
            f"Want to utilize {student.attributes.get('strength', 'communication')}",
            f"Value {student.attributes.get('self_pr', 'teamwork')}",
            "Will do my best",
            "Thank you"
        ]
        import random
        return random.choice(responses)
    
    def get_student_logs(self, student_id: int):
        """特定の就活生に関連するログを取得"""
        return [log for log in self.logs if log.target_student_id == student_id or log.target_student_id == -1]

