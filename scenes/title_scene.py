"""
タイトルシーン
"""
import pygame
import config
from scenes.base_scene import BaseScene

class TitleScene(BaseScene):
    def __init__(self, scene_manager):
        self.scene_manager = scene_manager
        self.font_large = config.get_font(config.FONT_SIZE_LARGE * 2)
        self.font_normal = config.get_font(config.FONT_SIZE_NORMAL)
    
    def update(self):
        """更新処理"""
        pass
    
    def render(self, screen):
        """描画処理"""
        screen.fill(config.COLOR_DARK_GRAY)
        
        # Title
        title_text = "就活面接ゲーム"
        title_surface = self.font_large.render(title_text, True, config.COLOR_WHITE)
        title_rect = title_surface.get_rect(center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 3))
        screen.blit(title_surface, title_rect)
        
        # Description
        desc_text = "SPACEキーで開始"
        desc_surface = self.font_normal.render(desc_text, True, config.COLOR_WHITE)
        desc_rect = desc_surface.get_rect(center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT * 2 // 3))
        screen.blit(desc_surface, desc_rect)
    
    def handle_event(self, event):
        """イベント処理"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.scene_manager.change_scene("INTERVIEW")

