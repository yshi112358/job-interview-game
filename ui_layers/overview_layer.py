"""
オーバービューレイヤー
"""
import pygame
import config
from ui_layers.ui_layer import UILayer
from ui.button import Button
from utils.perspective_transform import apply_perspective_transform

class OverviewLayer(UILayer):
    def __init__(self, interview_scene, session):
        self.interview_scene = interview_scene
        self.session = session
        self.student_sprites = []
        self.es_icons = []
        self.btn_to_question_mode = None
        # 机の画像を読み込み
        try:
            self.desk_image = pygame.image.load("机.png").convert_alpha()
        except pygame.error:
            # 画像が読み込めない場合はNone
            self.desk_image = None
        self._initialize_ui()
    
    def _initialize_ui(self):
        """UIを初期化"""
        screen_width = config.SCREEN_WIDTH
        screen_height = config.SCREEN_HEIGHT
        
        # Button to question mode (left side)
        self.btn_to_question_mode = Button(
            10,
            screen_height // 2 - 30,
            200,
            60,
            "質問モード",
            self.on_question_btn_click,
            config.COLOR_GREEN
        )
        
        # 就活生のスプライト位置を設定
        student_width = 150
        student_height = 200
        student_spacing = (screen_width - student_width * 4) // 5
        
        for i, student in enumerate(self.session.active_students):
            if not student.is_eliminated:
                x = student_spacing + i * (student_width + student_spacing)
                y = screen_height // 4
                self.student_sprites.append({
                    'student': student,
                    'rect': pygame.Rect(x, y, student_width, student_height)
                })
        
        # ESアイコンの位置を設定（机の上に配置）
        # 机のサイズに合わせてESのサイズを調整
        desk_depth = 150  # 机の奥行き（縦幅を大きく）
        es_width = 180
        es_height = 250
        num_students = len(self.student_sprites)
        if num_students > 0:
            total_es_width = es_width * num_students
            es_spacing = 30  # ES間のスペース
            total_width_with_spacing = total_es_width + es_spacing * (num_students - 1)
            es_start_x = (screen_width - total_width_with_spacing) // 2
            
            # 机の位置を手前に（画面下部から机の奥行き分上に）
            desk_top_y = config.SCREEN_HEIGHT - desk_depth - 50  # 手前に配置
            
            for i, sprite_info in enumerate(self.student_sprites):
                x = es_start_x + i * (es_width + es_spacing)
                # ESを机の上に配置（机の表面の上に）
                y = desk_top_y + 20  # 机の表面から少し上に
                self.es_icons.append({
                    'student': sprite_info['student'],
                    'rect': pygame.Rect(x, y, es_width, es_height),
                    'index': i
                })
    
    def on_es_icon_click(self, index):
        """ESアイコンがクリックされた"""
        if 0 <= index < len(self.es_icons):
            from scenes.interview_scene import ViewMode
            es_info = self.es_icons[index]
            es_rect = es_info['rect']
            # トランジション付きでESビューに移行
            self.interview_scene.set_mode(ViewMode.ES_CHECK, transition_es_index=index, es_rect=es_rect)
    
    def on_question_btn_click(self):
        """質問ボタンがクリックされた"""
        self.interview_scene.set_mode("QUESTION_SELECT")
    
    def update(self):
        """更新処理"""
        mouse_pos = pygame.mouse.get_pos()
        if self.btn_to_question_mode:
            self.btn_to_question_mode.update(mouse_pos)
    
    def render(self, screen, hide_es_index=None, hide_ui=False):
        """描画処理
        
        Args:
            screen: 描画先のサーフェス
            hide_es_index: 非表示にするESのインデックス（トランジション中に使用）
            hide_ui: UIボタンを非表示にするかどうか（ESビュー表示時に使用）
        """
        screen.fill(config.COLOR_LIGHT_GRAY)
        
        # 就活生を描画
        for sprite_info in self.student_sprites:
            student = sprite_info['student']
            rect = sprite_info['rect']
            screen.blit(student.appearance_image, rect.topleft)
            # 名前を表示
            font = config.get_font(config.FONT_SIZE_NORMAL)
            name_surface = font.render(student.name, True, config.COLOR_BLACK)
            name_rect = name_surface.get_rect(center=(rect.centerx, rect.bottom + 20))
            screen.blit(name_surface, name_rect)
        
        # 机を描画（奥行きのある横長の机）
        if len(self.es_icons) > 0:
            first_es = self.es_icons[0]
            last_es = self.es_icons[-1]
            desk_depth = 150  # 机の奥行き（縦幅を大きく）
            desk_left = first_es['rect'].left - 120
            desk_right = last_es['rect'].right + 120
            # 机の位置を手前に（画面下部から机の奥行き分上に）
            desk_top = config.SCREEN_HEIGHT - desk_depth - 50
            
            desk_width = desk_right - desk_left
            
            # 机の画像がある場合は画像を描画
            if self.desk_image:
                # 元の縦横比を維持して横幅に合わせてスケール
                original_width = self.desk_image.get_width()
                original_height = self.desk_image.get_height()
                scale_factor = desk_width / original_width
                scaled_height = int(original_height * scale_factor)
                scaled_desk = pygame.transform.scale(self.desk_image, (desk_width, scaled_height))
                
                # 机の画像を配置（下半分が画面外にはみ出し、トランジション時に見えるように）
                # 机の天板部分が見える位置に配置し、足が画面外にはみ出すように
                # desk_topから少し上にオフセット（机の天板の厚みを考慮）
                desk_y_offset = 50  # 机を下に配置（足が十分に画面外にはみ出すように）
                screen.blit(scaled_desk, (desk_left, desk_top - desk_y_offset))
            else:
                # 机の表面（台形：上辺が狭く、下辺が広い）
                desk_perspective = 0.2  # 奥行きの縮小率
                desk_shrink = int(desk_width * desk_perspective)
                desk_surface_top_left = (desk_left + desk_shrink // 2, desk_top)
                desk_surface_top_right = (desk_right - desk_shrink // 2, desk_top)
                desk_surface_bottom_right = (desk_right, desk_top + desk_depth)
                desk_surface_bottom_left = (desk_left, desk_top + desk_depth)
                
                # 机の表面を描画（ただの台形）
                desk_color = (139, 90, 43)  # 茶色（木の机）
                pygame.draw.polygon(screen, desk_color, [
                    desk_surface_top_left,
                    desk_surface_top_right,
                    desk_surface_bottom_right,
                    desk_surface_bottom_left
                ])
                
                # 机の表面の枠線
                pygame.draw.polygon(screen, config.COLOR_BLACK, [
                    desk_surface_top_left,
                    desk_surface_top_right,
                    desk_surface_bottom_right,
                    desk_surface_bottom_left
                ], 2)
        
        # ESアイコンを描画（机の上に配置、3D効果付き）
        for es_info in self.es_icons:
            # トランジション中のESは非表示
            if hide_es_index is not None and es_info['index'] == hide_es_index:
                continue
            
            student = es_info['student']
            rect = es_info['rect']
            
            # ES画像を透視投影で変形（机に置かれているような効果）
            # 下辺が広く、上辺が狭い台形にする
            perspective_ratio = 0.45  # 上部を45%縮小（より斜めに）
            original_image = student.entry_sheet.image
            orig_width, orig_height = original_image.get_size()
            
            # 台形の頂点を計算（下辺が広い）
            shrink_amount = int(rect.width * perspective_ratio)
            top_left = (rect.x + shrink_amount // 2, rect.top)
            top_right = (rect.x + rect.width - shrink_amount // 2, rect.top)
            bottom_right = (rect.x + rect.width, rect.bottom)
            bottom_left = (rect.x, rect.bottom)
            
            # 画像を台形に変形して描画
            temp_surface = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            
            # 画像を水平ストリップに分割して段階的に拡大（上から下へ）
            num_strips = 50
            strip_height = max(1, rect.height // num_strips)
            
            for i in range(num_strips):
                y_pos = i * strip_height
                if y_pos >= rect.height:
                    break
                
                # この位置での幅を計算（上から下へ線形に拡大）
                # 上辺が狭く、下辺が広い
                progress = y_pos / rect.height
                current_width = rect.width - int(shrink_amount * (1 - progress))
                
                # ストリップの高さ
                actual_strip_height = min(strip_height, rect.height - y_pos)
                if actual_strip_height <= 0 or current_width <= 0:
                    continue
                
                # 元の画像から対応する部分を取得
                src_y = int(progress * orig_height)
                src_height = max(1, int(orig_height / num_strips))
                if src_y + src_height > orig_height:
                    src_height = orig_height - src_y
                
                if src_height <= 0:
                    continue
                
                # 画像の一部を抽出してスケール
                src_rect = pygame.Rect(0, src_y, orig_width, src_height)
                segment = pygame.Surface((orig_width, src_height), pygame.SRCALPHA)
                segment.blit(original_image, (0, 0), src_rect)
                
                # 水平方向にスケール
                scaled_segment = pygame.transform.scale(segment, (current_width, actual_strip_height))
                
                # 中央揃えで描画
                x_offset = (rect.width - current_width) // 2
                temp_surface.blit(scaled_segment, (x_offset, y_pos))
            
            # 描画
            screen.blit(temp_surface, rect.topleft)
            
            # 台形の枠線を描画（下辺が広い）
            pygame.draw.polygon(screen, config.COLOR_BLACK, 
                               [top_left, top_right, bottom_right, bottom_left], 2)
        
        # 質問ボタンとUI情報を描画（hide_uiがFalseの場合のみ）
        if not hide_ui:
            if self.btn_to_question_mode:
                self.btn_to_question_mode.render(screen)
            
            # AP display
            font = config.get_font(config.FONT_SIZE_NORMAL)
            ap_text = f"アクションポイント: {self.session.action_points}"
            ap_surface = font.render(ap_text, True, config.COLOR_BLACK)
            screen.blit(ap_surface, (10, 10))
            
            # Round display
            round_text = f"ラウンド: {self.session.current_round}/{self.session.max_rounds}"
            round_surface = font.render(round_text, True, config.COLOR_BLACK)
            screen.blit(round_surface, (10, 40))
    
    def handle_click(self, pos):
        """クリック処理"""
        # ESアイコンのクリック判定
        for es_info in self.es_icons:
            if es_info['rect'].collidepoint(pos):
                self.on_es_icon_click(es_info['index'])
                return True
        
        # 質問ボタンのクリック判定
        if self.btn_to_question_mode and self.btn_to_question_mode.handle_click(pos):
            return True
        
        return False

