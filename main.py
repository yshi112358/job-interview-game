"""
ゲームメインエントリーポイント
"""
import pygame
import sys
import config
from scene_manager import SceneManager

class GameApp:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        pygame.display.set_caption("就活面接ゲーム")
        self.clock = pygame.time.Clock()
        self.scene_manager = SceneManager()
        self.running = True
    
    def run(self):
        """ゲームループ"""
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(config.FPS)
        
        pygame.quit()
        sys.exit()
    
    def handle_events(self):
        """イベント処理"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            else:
                if self.scene_manager.current_scene:
                    self.scene_manager.current_scene.handle_event(event)
    
    def update(self):
        """更新処理"""
        self.scene_manager.update()
    
    def render(self):
        """描画処理"""
        self.scene_manager.render(self.screen)
        pygame.display.flip()

if __name__ == "__main__":
    app = GameApp()
    app.run()

