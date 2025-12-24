"""
結果シーン
"""
import pygame
import config
from scenes.base_scene import BaseScene
from models.company_logic import CompanyLogic

class ResultScene(BaseScene):
    def __init__(self, scene_manager):
        self.scene_manager = scene_manager
        self.font_large = config.get_font(config.FONT_SIZE_LARGE * 2)
        self.font_normal = config.get_font(config.FONT_SIZE_NORMAL)
        self.font_small = config.get_font(config.FONT_SIZE_SMALL)
        
        # インタビューシーンから結果を取得
        interview_scene = scene_manager.scenes.get("INTERVIEW")
        if interview_scene:
            self.session = interview_scene.session
            self._calculate_results()
        else:
            self.results = []
    
    def _calculate_results(self):
        """結果を計算"""
        active_students = [s for s in self.session.active_students if not s.is_eliminated]
        company_logic = CompanyLogic(config.DEFAULT_COMPANY_TYPE)
        
        self.results = []
        for student in active_students:
            match_score = company_logic.calculate_affinity(student)
            self.results.append({
                'student': student,
                'match_score': match_score
            })
        
        # マッチスコアでソート
        self.results.sort(key=lambda x: x['match_score'], reverse=True)
    
    def update(self):
        """更新処理"""
        pass
    
    def render(self, screen):
        """描画処理"""
        screen.fill(config.COLOR_DARK_GRAY)
        
        # Title
        title_text = "面接結果"
        title_surface = self.font_large.render(title_text, True, config.COLOR_WHITE)
        title_rect = title_surface.get_rect(center=(config.SCREEN_WIDTH // 2, 50))
        screen.blit(title_surface, title_rect)
        
        # Display results
        y_start = 150
        y_spacing = 100
        
        for i, result in enumerate(self.results):
            student = result['student']
            match_score = result['match_score']
            
            # Student information
            info_text = f"{i+1}. {student.name} - マッチ度: {match_score}%"
            info_surface = self.font_normal.render(info_text, True, config.COLOR_WHITE)
            screen.blit(info_surface, (config.SCREEN_WIDTH // 2 - 200, y_start + i * y_spacing))
            
            # Student image
            screen.blit(student.appearance_image, (config.SCREEN_WIDTH // 2 - 300, y_start + i * y_spacing - 50))
        
        # Description
        desc_text = "SPACEキーでタイトルに戻る"
        desc_surface = self.font_normal.render(desc_text, True, config.COLOR_WHITE)
        desc_rect = desc_surface.get_rect(center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT - 50))
        screen.blit(desc_surface, desc_rect)
    
    def handle_event(self, event):
        """イベント処理"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.scene_manager.change_scene("TITLE")

