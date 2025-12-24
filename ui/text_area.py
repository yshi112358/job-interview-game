"""
テキストエリアUIコンポーネント
"""
import pygame
import config

class TextArea:
    def __init__(self, x, y, width, height, font_size=config.FONT_SIZE_SMALL):
        self.rect = pygame.Rect(x, y, width, height)
        self.font_size = font_size
        self.text_lines = []
        self.font = config.get_font(font_size)
    
    def set_text(self, text: str):
        """テキストを設定（自動的に改行）"""
        self.text_lines = self._wrap_text(text, self.rect.width - 20)
    
    def append_text(self, text: str):
        """テキストを追加"""
        new_lines = self._wrap_text(text, self.rect.width - 20)
        self.text_lines.extend(new_lines)
        # 最大行数を制限（スクロール可能にするため）
        max_lines = self.rect.height // (self.font_size + 5)
        if len(self.text_lines) > max_lines * 3:  # 3画面分保持
            self.text_lines = self.text_lines[-max_lines * 3:]
    
    def _wrap_text(self, text: str, max_width: int):
        """テキストを折り返し"""
        words = text.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            test_surface = self.font.render(test_line, True, config.COLOR_BLACK)
            if test_surface.get_width() <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines
    
    def render(self, screen):
        """テキストエリアを描画"""
        # 背景
        pygame.draw.rect(screen, config.COLOR_WHITE, self.rect)
        pygame.draw.rect(screen, config.COLOR_BLACK, self.rect, 2)
        
        # テキストを描画
        y_offset = 10
        line_height = self.font_size + 5
        max_lines = self.rect.height // line_height
        
        # 最新の行から表示
        start_idx = max(0, len(self.text_lines) - max_lines)
        
        for i in range(start_idx, len(self.text_lines)):
            if y_offset + line_height > self.rect.height:
                break
            text_surface = self.font.render(self.text_lines[i], True, config.COLOR_BLACK)
            screen.blit(text_surface, (self.rect.x + 10, self.rect.y + y_offset))
            y_offset += line_height

