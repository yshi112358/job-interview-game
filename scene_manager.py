"""
シーンマネージャー
"""
import pygame
from scenes.title_scene import TitleScene
from scenes.interview_scene import InterviewScene
from scenes.result_scene import ResultScene

class SceneManager:
    def __init__(self):
        self.current_scene = None
        self.scenes = {}
        self._initialize_scenes()
        self.change_scene("TITLE")
    
    def _initialize_scenes(self):
        """シーンを初期化"""
        self.scenes["TITLE"] = TitleScene(self)
        self.scenes["INTERVIEW"] = InterviewScene(self)
        self.scenes["RESULT"] = ResultScene(self)
    
    def change_scene(self, scene_id: str):
        """シーンを変更"""
        if scene_id in self.scenes:
            self.current_scene = self.scenes[scene_id]
            # インタビューシーンを再初期化する場合
            if scene_id == "INTERVIEW":
                self.scenes["INTERVIEW"] = InterviewScene(self)
                self.current_scene = self.scenes["INTERVIEW"]
            # 結果シーンを再初期化する場合
            elif scene_id == "RESULT":
                self.scenes["RESULT"] = ResultScene(self)
                self.current_scene = self.scenes["RESULT"]
    
    def update(self):
        """更新処理"""
        if self.current_scene:
            self.current_scene.update()
    
    def render(self, screen):
        """描画処理"""
        if self.current_scene:
            self.current_scene.render(screen)

