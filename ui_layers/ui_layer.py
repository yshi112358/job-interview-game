"""
UIレイヤーの基底クラス
"""
import pygame

class UILayer:
    def update(self):
        """更新処理"""
        pass
    
    def render(self, screen):
        """描画処理"""
        pass
    
    def handle_click(self, pos):
        """クリック処理"""
        return False

