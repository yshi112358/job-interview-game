"""
Transition utilities for smooth view transitions
"""
import pygame
import math
import config

class ESTransition:
    def __init__(self):
        self.is_active = False
        self.progress = 0.0  # 0.0 to 1.0
        self.duration = 1.5  # seconds (長めにしてスムーズに)
        self.elapsed_time = 0.0
        self.target_es_index = 0
        self.start_pos = None
        self.start_size = None
        self.target_pos = None
        self.target_size = None
        self.perspective_ratio_start = 0.45  # 開始時の3D効果（オーバービューと同じ）
        self.is_reverse = False  # 逆方向の遷移かどうか
        self.original_start_pos = None  # 元の開始位置（逆方向用）
        self.original_start_size = None  # 元の開始サイズ（逆方向用）
    
    def start(self, es_index, start_rect):
        """トランジションを開始（オーバービュー→ESビュー）"""
        self.is_active = True
        self.is_reverse = False
        self.progress = 0.0
        self.elapsed_time = 0.0
        self.target_es_index = es_index
        self.start_pos = (start_rect.centerx, start_rect.centery)
        self.start_size = (start_rect.width, start_rect.height)
        # 元の位置とサイズを保存（逆方向用）
        self.original_start_pos = self.start_pos
        self.original_start_size = self.start_size
        # 目標位置はESビューのES表示位置（右辺が真ん中より少し右にはみ出る位置）
        # ESの右辺が真ん中+50pxくらいになるように中心位置を計算
        target_width = config.SCREEN_WIDTH // 2 - 20
        target_height = config.SCREEN_HEIGHT - 150
        # ESの中心位置 = 画面幅の約40%の位置（右辺が真ん中より少し右）
        self.target_pos = (config.SCREEN_WIDTH * 2 // 5, config.SCREEN_HEIGHT // 2)
        self.target_size = (target_width, target_height)
        self.perspective_ratio_start = 0.45
    
    def start_reverse(self, es_index, target_rect):
        """逆方向のトランジションを開始（ESビュー→オーバービュー）"""
        self.is_active = True
        self.is_reverse = True
        self.progress = 0.0
        self.elapsed_time = 0.0
        self.target_es_index = es_index
        # 逆方向：ESビューの位置から開始（右辺が真ん中より少し右の位置）
        self.start_pos = (config.SCREEN_WIDTH * 2 // 5, config.SCREEN_HEIGHT // 2)
        target_width = config.SCREEN_WIDTH // 2 - 20
        target_height = config.SCREEN_HEIGHT - 150
        self.start_size = (target_width, target_height)
        # 目標位置はオーバービューの机の上の位置
        self.target_pos = (target_rect.centerx, target_rect.centery)
        self.target_size = (target_rect.width, target_rect.height)
        self.perspective_ratio_start = 0.0  # 開始時は3D効果なし
    
    def update(self, dt):
        """トランジションを更新"""
        if not self.is_active:
            return
        
        self.elapsed_time += dt
        self.progress = min(1.0, self.elapsed_time / self.duration)
        
        if self.progress >= 1.0:
            self.is_active = False
    
    def _ease_in_out_cubic(self, t):
        """イージング関数（ease-in-out cubic）"""
        if t < 0.5:
            return 4 * t * t * t
        else:
            return 1 - pow(-2 * t + 2, 3) / 2
    
    def get_current_pos(self):
        """現在の位置を取得"""
        if not self.is_active:
            return self.target_pos
        
        eased_progress = self._ease_in_out_cubic(self.progress)
        x = self.start_pos[0] + (self.target_pos[0] - self.start_pos[0]) * eased_progress
        y = self.start_pos[1] + (self.target_pos[1] - self.start_pos[1]) * eased_progress
        return (x, y)
    
    def get_current_size(self):
        """現在のサイズを取得"""
        if not self.is_active:
            return self.target_size
        
        eased_progress = self._ease_in_out_cubic(self.progress)
        width = self.start_size[0] + (self.target_size[0] - self.start_size[0]) * eased_progress
        height = self.start_size[1] + (self.target_size[1] - self.start_size[1]) * eased_progress
        return (width, height)
    
    def get_current_perspective_ratio(self):
        """現在の3D効果の比率を取得（0.0 = 正面、0.45 = 3D効果あり）"""
        if not self.is_active:
            return 0.0 if not self.is_reverse else 0.45
        
        eased_progress = self._ease_in_out_cubic(self.progress)
        if self.is_reverse:
            # 逆方向：3D効果を徐々に増やす（0.0から0.45へ）
            return 0.45 * eased_progress
        else:
            # 順方向：3D効果を徐々に減らす（0.45から0.0へ）
            return self.perspective_ratio_start * (1.0 - eased_progress)
    
    def get_overview_offset_y(self):
        """オーバービューの上方向へのオフセット量を取得（順方向：上に移動、逆方向：下から戻る）"""
        if not self.is_active:
            return 0
        
        # 画面の高さの80%まで上に移動
        max_offset = config.SCREEN_HEIGHT * 0.8
        
        if self.is_reverse:
            # 逆方向：progress 0.5-1.0の間でオーバービューが下から戻る
            if self.progress < 0.5:
                return -max_offset  # 画面外（上）
            else:
                reverse_progress = (self.progress - 0.5) / 0.5
                eased = self._ease_in_out_cubic(reverse_progress)
                return -max_offset * (1.0 - eased)  # 徐々に戻る
        else:
            # 順方向：progress 0.0-0.5の間でオーバービューが上に移動
            if self.progress < 0.5:
                forward_progress = self.progress / 0.5
                eased = self._ease_in_out_cubic(forward_progress)
                return -max_offset * eased  # 徐々に上に移動
            else:
                return -max_offset  # 完全に上に移動
    
    def get_interviewer_feet_offset_y(self, feet_height):
        """面接官の足のオフセット量を取得（順方向：下から出現、逆方向：オーバービューと一緒に下に移動）"""
        if not self.is_active:
            return 0  # トランジション中でない場合は、ESビューなら表示位置、それ以外は非表示
        
        if self.is_reverse:
            # 逆方向：progress 0.5-1.0の間でオーバービューと一緒に下に移動
            if self.progress < 0.5:
                return 0  # 前半は固定位置に表示
            else:
                # 後半でオーバービューと一緒に下に移動
                reverse_progress = (self.progress - 0.5) / 0.5
                eased = self._ease_in_out_cubic(reverse_progress)
                return feet_height * eased  # 徐々に下に移動
        else:
            # 順方向：progress 0.0-0.5の間で下から出現
            if self.progress < 0.5:
                forward_progress = self.progress / 0.5
                eased = self._ease_in_out_cubic(forward_progress)
                return feet_height * (1.0 - eased)  # 徐々に出現
            else:
                return 0  # 完全に出現
    
    def finish(self):
        """トランジションを完了"""
        self.is_active = False
        self.progress = 1.0
    
    def get_final_es_image(self, student):
        """遷移完了後のES画像を取得（スケール済み、位置調整済み）"""
        from utils.perspective_transform import apply_perspective_transform
        es_image = student.entry_sheet.image
        
        # 最終サイズにスケール
        img_width, img_height = es_image.get_size()
        scale_factor_x = self.target_size[0] / img_width
        scale_factor_y = self.target_size[1] / img_height
        scale_factor = min(scale_factor_x, scale_factor_y)
        scaled_size = (int(img_width * scale_factor), int(img_height * scale_factor))
        scaled_image = pygame.transform.scale(es_image, scaled_size)
        
        return scaled_image

