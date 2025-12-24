"""
ボタンUIコンポーネント
"""
import pygame
import config

class Button:
    def __init__(self, x, y, width, height, text, callback=None, color=config.COLOR_BLUE):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.callback = callback
        self.color = color
        self.hover_color = tuple(min(255, c + 30) for c in color)
        self.is_hovered = False
    
    def handle_click(self, pos):
        """クリックを処理"""
        if self.rect.collidepoint(pos):
            if self.callback:
                self.callback()
            return True
        return False
    
    def update(self, mouse_pos):
        """マウスホバー状態を更新"""
        self.is_hovered = self.rect.collidepoint(mouse_pos)
    
    def render(self, screen):
        """ボタンを描画"""
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, config.COLOR_BLACK, self.rect, 2)
        
        # テキストを描画
        font = config.get_font(config.FONT_SIZE_NORMAL)
        text_surface = font.render(self.text, True, config.COLOR_BLACK)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

