"""
シーンの基底クラス
"""
import pygame

class BaseScene:
    def update(self):
        """更新処理"""
        raise NotImplementedError
    
    def render(self, screen):
        """描画処理"""
        raise NotImplementedError
    
    def handle_event(self, event):
        """イベント処理"""
        raise NotImplementedError

