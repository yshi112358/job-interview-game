"""
質問モードレイヤー
"""
import pygame
import config
from ui_layers.ui_layer import UILayer
from ui.button import Button
from ui_layers.question_window import QuestionWindow

class QuestionModeLayer(UILayer):
    def __init__(self, interview_scene, session):
        self.interview_scene = interview_scene
        self.session = session
        self.btn_question_all = None
        self.student_click_areas = []
        self.popup_window = QuestionWindow(session, self._on_question_sent)
        self._initialize_ui()
    
    def _initialize_ui(self):
        """UIを初期化"""
        screen_width = config.SCREEN_WIDTH
        screen_height = config.SCREEN_HEIGHT
        
        # Question all button
        self.btn_question_all = Button(
            10,
            screen_height // 2 - 30,
            200,
            60,
            "全員に質問",
            lambda: self.popup_window.open_popup(None),
            config.COLOR_GREEN
        )
        
        # 就活生のクリック領域を設定
        student_width = 150
        student_height = 200
        student_spacing = (screen_width - student_width * 4) // 5
        start_x = screen_width // 2 - (student_width * 2 + student_spacing)
        
        for i, student in enumerate(self.session.active_students):
            if not student.is_eliminated:
                x = start_x + i * (student_width + student_spacing)
                y = screen_height // 2 - student_height // 2
                self.student_click_areas.append({
                    'student': student,
                    'rect': pygame.Rect(x, y, student_width, student_height)
                })
    
    def open_popup(self, target_student_id):
        """ポップアップを開く"""
        self.popup_window.open_popup(target_student_id)
    
    def _on_question_sent(self):
        """質問が送信された"""
        # 必要に応じて更新処理
        pass
    
    def update(self):
        """更新処理"""
        mouse_pos = pygame.mouse.get_pos()
        if self.btn_question_all:
            self.btn_question_all.update(mouse_pos)
        if self.popup_window:
            self.popup_window.update(mouse_pos)
    
    def render(self, screen):
        """描画処理"""
        screen.fill(config.COLOR_LIGHT_GRAY)
        
        # 全員に質問ボタン
        if self.btn_question_all:
            self.btn_question_all.render(screen)
        
        # 就活生を描画
        for area_info in self.student_click_areas:
            student = area_info['student']
            rect = area_info['rect']
            screen.blit(student.appearance_image, rect.topleft)
            pygame.draw.rect(screen, config.COLOR_BLACK, rect, 2)
            
            # 名前を表示
            font = config.get_font(config.FONT_SIZE_NORMAL)
            name_surface = font.render(student.name, True, config.COLOR_BLACK)
            name_rect = name_surface.get_rect(center=(rect.centerx, rect.bottom + 20))
            screen.blit(name_surface, name_rect)
        
        # ポップアップウィンドウを描画
        self.popup_window.render_popup(screen)
        
        # AP display
        font = config.get_font(config.FONT_SIZE_NORMAL)
        ap_text = f"アクションポイント: {self.session.action_points}"
        ap_surface = font.render(ap_text, True, config.COLOR_BLACK)
        screen.blit(ap_surface, (10, 10))
        
        # Back button (simple)
        back_text = "ESCキーでオーバービューに戻る"
        back_surface = font.render(back_text, True, config.COLOR_BLACK)
        screen.blit(back_surface, (10, config.SCREEN_HEIGHT - 30))
    
    def handle_click(self, pos):
        """クリック処理"""
        # ポップアップウィンドウのクリック処理
        if self.popup_window.is_visible:
            return self.popup_window.handle_click(pos)
        
        # 全員に質問ボタン
        if self.btn_question_all and self.btn_question_all.handle_click(pos):
            return True
        
        # 就活生のクリック判定
        for area_info in self.student_click_areas:
            if area_info['rect'].collidepoint(pos):
                self.open_popup(area_info['student'].id)
                return True
        
        return False

