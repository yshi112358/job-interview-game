"""
Text input UI component
"""
import pygame
import time
import config

class TextInput:
    def __init__(self, x, y, width, height, font_size=config.FONT_SIZE_NORMAL):
        self.rect = pygame.Rect(x, y, width, height)
        self.font_size = font_size
        self.font = config.get_font(font_size)
        self.text = ""
        self.active = False
        self.max_length = 100
    
    def handle_event(self, event):
        """Handle keyboard events"""
        if event.type == pygame.KEYDOWN:
            if self.active:
                if event.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                elif event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
                    return True  # Enter pressed
                else:
                    # Add character if within max length
                    if len(self.text) < self.max_length:
                        self.text += event.unicode
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                self.active = self.rect.collidepoint(event.pos)
        return False
    
    def render(self, screen):
        """Render text input"""
        # Background
        color = config.COLOR_WHITE if not self.active else config.COLOR_YELLOW
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, config.COLOR_BLACK, self.rect, 2)
        
        # Text
        text_surface = self.font.render(self.text, True, config.COLOR_BLACK)
        # Clip text if too long
        if text_surface.get_width() > self.rect.width - 10:
            # Show last part of text
            for i in range(len(self.text)):
                test_text = "..." + self.text[i:]
                test_surface = self.font.render(test_text, True, config.COLOR_BLACK)
                if test_surface.get_width() <= self.rect.width - 10:
                    text_surface = test_surface
                    break
        
        screen.blit(text_surface, (self.rect.x + 5, self.rect.y + 5))
        
        # Cursor (blinking)
        if self.active:
            import time
            if int(time.time() * 2) % 2 == 0:
                cursor_x = self.rect.x + 5 + text_surface.get_width()
                pygame.draw.line(screen, config.COLOR_BLACK, 
                               (cursor_x, self.rect.y + 5),
                               (cursor_x, self.rect.y + self.rect.height - 5), 2)
    
    def get_text(self):
        """Get input text"""
        return self.text
    
    def set_text(self, text):
        """Set input text"""
        self.text = text[:self.max_length]
    
    def clear(self):
        """Clear input"""
        self.text = ""

