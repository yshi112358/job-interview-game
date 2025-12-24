"""
質問ウィンドウ
"""
import pygame
import config
from ui.button import Button
from ui.text_input import TextInput
from models.question import Question, CostType, Scope

class QuestionWindow:
    def __init__(self, session, on_send_callback):
        self.session = session
        self.on_send_callback = on_send_callback
        self.is_visible = False
        self.question_list = self._generate_questions()
        self.selected_question_index = 0
        self.target_student_id = None
        self.btn_send = None
        self.text_input = None
        self.use_custom_question = False
        self._initialize_ui()
    
    def _initialize_ui(self):
        """UIを初期化"""
        window_width = 700
        window_height = 500
        self.window_rect = pygame.Rect(
            (config.SCREEN_WIDTH - window_width) // 2,
            (config.SCREEN_HEIGHT - window_height) // 2,
            window_width,
            window_height
        )
        
        # Text input for custom question
        self.text_input = TextInput(
            self.window_rect.x + 20,
            self.window_rect.y + 50,
            self.window_rect.width - 40,
            40,
            config.FONT_SIZE_NORMAL
        )
        
        # Send button
        self.btn_send = Button(
            self.window_rect.right - 120,
            self.window_rect.bottom - 60,
            100,
            40,
            "送信",
            self.on_send,
            config.COLOR_GREEN
        )
    
    def _generate_questions(self):
        """Generate question list"""
        questions = [
            Question("自己紹介をお願いします", CostType.AP, config.COST_QUESTION_ALL, Scope.ALL),
            Question("志望動機を教えてください", CostType.AP, config.COST_QUESTION_ALL, Scope.ALL),
            Question("あなたの強みは何ですか？", CostType.AP, config.COST_QUESTION_INDIVIDUAL, Scope.INDIVIDUAL),
            Question("あなたの弱みは何ですか？", CostType.AP, config.COST_QUESTION_INDIVIDUAL, Scope.INDIVIDUAL),
            Question("チームワークについてどう思いますか？", CostType.AP, config.COST_QUESTION_ALL, Scope.ALL),
            Question("キャリアプランを教えてください", CostType.AP, config.COST_QUESTION_INDIVIDUAL, Scope.INDIVIDUAL),
        ]
        return questions
    
    def open_popup(self, target_student_id=None):
        """ポップアップを開く"""
        self.is_visible = True
        self.target_student_id = target_student_id
        self.selected_question_index = 0
        self.use_custom_question = False
        if self.text_input:
            self.text_input.clear()
            self.text_input.active = True
    
    def close_popup(self):
        """ポップアップを閉じる"""
        self.is_visible = False
    
    def on_send(self):
        """送信ボタンがクリックされた"""
        question_text = None
        
        # Check if custom question is used
        if self.use_custom_question and self.text_input and self.text_input.get_text().strip():
            question_text = self.text_input.get_text().strip()
        elif 0 <= self.selected_question_index < len(self.question_list):
            question = self.question_list[self.selected_question_index]
            question_text = question.text
        
        if question_text:
            # Determine scope based on target
            scope = Scope.ALL if self.target_student_id is None else Scope.INDIVIDUAL
            cost = config.COST_QUESTION_ALL if scope == Scope.ALL else config.COST_QUESTION_INDIVIDUAL
            
            # Create question object
            question = Question(question_text, CostType.AP, cost, scope)
            
            # 質問を実行
            success = self.session.ask_question(question, self.target_student_id)
            if success:
                self.close_popup()
                if self.on_send_callback:
                    self.on_send_callback()
            # 失敗時は何もしない（AP不足など）
    
    def handle_event(self, event):
        """Handle events (for text input)"""
        if not self.is_visible:
            return False
        
        if self.text_input:
            enter_pressed = self.text_input.handle_event(event)
            if enter_pressed:
                self.on_send()
                return True
        
        return False
    
    def update(self, mouse_pos):
        """更新処理（マウスホバー用）"""
        if self.is_visible and self.btn_send:
            self.btn_send.update(mouse_pos)
    
    def handle_click(self, pos):
        """クリック処理"""
        if not self.is_visible:
            return False
        
        # ウィンドウ外をクリックしたら閉じる
        if not self.window_rect.collidepoint(pos):
            self.close_popup()
            return True
        
        # Text input click handling
        if self.text_input:
            if self.text_input.rect.collidepoint(pos):
                self.text_input.active = True
                self.use_custom_question = True
                return True
            else:
                self.text_input.active = False
        
        # 質問選択（簡易版：クリックで選択）
        question_rect_height = 40
        question_y_start = self.window_rect.y + 100
        for i in range(len(self.question_list)):
            question_rect = pygame.Rect(
                self.window_rect.x + 10,
                question_y_start + i * question_rect_height,
                self.window_rect.width - 20,
                question_rect_height - 5
            )
            if question_rect.collidepoint(pos):
                self.selected_question_index = i
                self.use_custom_question = False
                if self.text_input:
                    self.text_input.active = False
                return True
        
        # 送信ボタン
        if self.btn_send and self.btn_send.handle_click(pos):
            return True
        
        return True
    
    def render_popup(self, screen):
        """ポップアップを描画"""
        if not self.is_visible:
            return
        
        # 背景（半透明）
        overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(config.COLOR_BLACK)
        screen.blit(overlay, (0, 0))
        
        # ウィンドウ
        pygame.draw.rect(screen, config.COLOR_WHITE, self.window_rect)
        pygame.draw.rect(screen, config.COLOR_BLACK, self.window_rect, 3)
        
        # Title
        font_title = config.get_font(config.FONT_SIZE_LARGE)
        title_surface = font_title.render("質問する", True, config.COLOR_BLACK)
        screen.blit(title_surface, (self.window_rect.x + 20, self.window_rect.y + 10))
        
        # Custom question input label
        font = config.get_font(config.FONT_SIZE_NORMAL)
        label_text = "質問を入力（または下のリストから選択）:"
        label_surface = font.render(label_text, True, config.COLOR_BLACK)
        screen.blit(label_surface, (self.window_rect.x + 20, self.window_rect.y + 30))
        
        # Text input
        if self.text_input:
            self.text_input.render(screen)
        
        # Preset questions label
        preset_label_y = self.window_rect.y + 100
        preset_label = font.render("または、プリセット質問から選択:", True, config.COLOR_BLACK)
        screen.blit(preset_label, (self.window_rect.x + 20, preset_label_y))
        
        # 質問リスト
        question_rect_height = 35
        question_y_start = preset_label_y + 25
        
        for i, question in enumerate(self.question_list):
            question_rect = pygame.Rect(
                self.window_rect.x + 10,
                question_y_start + i * question_rect_height,
                self.window_rect.width - 20,
                question_rect_height - 5
            )
            
            # 選択状態のハイライト
            if i == self.selected_question_index and not self.use_custom_question:
                pygame.draw.rect(screen, config.COLOR_YELLOW, question_rect)
            
            pygame.draw.rect(screen, config.COLOR_BLACK, question_rect, 1)
            
            # Question text
            cost_text = f"[コスト: {question.cost_value}]"
            question_text = f"{question.text} {cost_text}"
            text_surface = font.render(question_text[:60], True, config.COLOR_BLACK)
            screen.blit(text_surface, (question_rect.x + 5, question_rect.y + 8))
        
        # 送信ボタン
        if self.btn_send:
            self.btn_send.render(screen)
        
        # Info text
        info_font = config.get_font(config.FONT_SIZE_SMALL)
        info_text = "Enterキーを押すか送信をクリックして質問"
        info_surface = info_font.render(info_text, True, config.COLOR_GRAY)
        screen.blit(info_surface, (self.window_rect.x + 20, self.window_rect.bottom - 30))

