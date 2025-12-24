"""
面接シーン
"""
import pygame
import config
from scenes.base_scene import BaseScene
from game_logic.interview_session import InterviewSession
from database.student_database import StudentDatabase
from ui_layers.overview_layer import OverviewLayer
from ui_layers.es_view_layer import ESViewLayer
from ui_layers.question_mode_layer import QuestionModeLayer
from utils.transition import ESTransition

# アルファブレンド用のフラグ（pygameのバージョンによって異なる）
try:
    BLEND_ALPHA_FLAG = pygame.BLEND_ALPHA_SDL2
except AttributeError:
    try:
        BLEND_ALPHA_FLAG = pygame.BLEND_ALPHA_BLEND
    except AttributeError:
        BLEND_ALPHA_FLAG = 0  # デフォルト

class ViewMode:
    OVERVIEW = "OVERVIEW"
    ES_CHECK = "ES_CHECK"
    QUESTION_SELECT = "QUESTION_SELECT"
    TRANSITIONING = "TRANSITIONING"

class InterviewScene(BaseScene):
    def __init__(self, scene_manager):
        self.scene_manager = scene_manager
        self.current_mode = ViewMode.OVERVIEW
        self.transition = ESTransition()
        self.last_frame_time = pygame.time.get_ticks()
        
        # セッションを初期化
        db = StudentDatabase()
        active_students = db.get_random_students(config.INITIAL_STUDENTS)
        self.session = InterviewSession(active_students)
        
        # UIレイヤーを初期化
        self.ui_layers = {
            ViewMode.OVERVIEW: OverviewLayer(self, self.session),
            ViewMode.ES_CHECK: ESViewLayer(self, self.session),
            ViewMode.QUESTION_SELECT: QuestionModeLayer(self, self.session)
        }
        
        # 面接官の足の画像を読み込み
        try:
            original_image = pygame.image.load("面接官.png").convert_alpha()
            # 2倍にスケール
            original_width = original_image.get_width()
            original_height = original_image.get_height()
            self.interviewer_feet_image = pygame.transform.scale(
                original_image, 
                (original_width * 2, original_height * 2)
            )
        except pygame.error:
            # 画像が読み込めない場合はダミーの画像を作成
            self.interviewer_feet_image = pygame.Surface((400, 300), pygame.SRCALPHA)
            pygame.draw.rect(self.interviewer_feet_image, (50, 50, 50), (0, 0, 400, 300))
    
    def set_mode(self, mode: str, transition_es_index=None, es_rect=None):
        """モードを変更"""
        if mode == ViewMode.ES_CHECK and transition_es_index is not None and es_rect is not None:
            # ESビューへのトランジションを開始
            self.transition.start(transition_es_index, es_rect)
            self.current_mode = ViewMode.TRANSITIONING
        elif mode == ViewMode.OVERVIEW and self.current_mode == ViewMode.ES_CHECK:
            # ESビューからオーバービューへの逆方向トランジション
            es_layer = self.ui_layers.get(ViewMode.ES_CHECK)
            if es_layer and es_layer.transition_es_image:
                # 現在表示中のESのインデックスを取得
                current_index = es_layer.current_student_index
                overview_layer = self.ui_layers.get(ViewMode.OVERVIEW)
                if overview_layer and 0 <= current_index < len(overview_layer.es_icons):
                    es_rect = overview_layer.es_icons[current_index]['rect']
                    self.transition.start_reverse(current_index, es_rect)
                    self.current_mode = ViewMode.TRANSITIONING
                else:
                    self.current_mode = mode
            else:
                self.current_mode = mode
        elif mode in [ViewMode.OVERVIEW, ViewMode.ES_CHECK, ViewMode.QUESTION_SELECT]:
            self.current_mode = mode
    
    def update(self):
        """更新処理"""
        current_time = pygame.time.get_ticks()
        dt = (current_time - self.last_frame_time) / 1000.0  # 秒単位に変換
        self.last_frame_time = current_time
        
        # トランジション中の場合
        if self.current_mode == ViewMode.TRANSITIONING:
            self.transition.update(dt)
            if not self.transition.is_active:
                # トランジション完了
                if self.transition.is_reverse:
                    # 逆方向：オーバービューに戻る
                    self.current_mode = ViewMode.OVERVIEW
                    if hasattr(self, '_overview_prepared'):
                        delattr(self, '_overview_prepared')
                else:
                    # 順方向：ESビューに遷移モーションのESオブジェクトを渡す
                    es_layer = self.ui_layers.get(ViewMode.ES_CHECK)
                    if es_layer:
                        # 遷移完了後のES画像と位置を取得
                        overview_layer = self.ui_layers.get(ViewMode.OVERVIEW)
                        if overview_layer and 0 <= self.transition.target_es_index < len(overview_layer.es_icons):
                            student = overview_layer.es_icons[self.transition.target_es_index]['student']
                            final_es_image = self.transition.get_final_es_image(student)
                            final_es_pos = self.transition.target_pos
                            es_layer.set_transition_es(final_es_image, final_es_pos)
                            es_layer.show_student(self.transition.target_es_index)
                    
                    self.current_mode = ViewMode.ES_CHECK
                    if hasattr(self, '_es_view_prepared'):
                        delattr(self, '_es_view_prepared')
        
        # 現在のモードのレイヤーを更新
        if self.current_mode != ViewMode.TRANSITIONING:
            current_layer = self.ui_layers.get(self.current_mode)
            if current_layer:
                current_layer.update()
        
        # オーバービューレイヤーも更新（トランジション中に必要）
        if self.current_mode == ViewMode.TRANSITIONING:
            overview_layer = self.ui_layers.get(ViewMode.OVERVIEW)
            if overview_layer:
                overview_layer.update()
        
        # ラウンド終了チェック
        if self.session.action_points == 0 and self.session.current_round < self.session.max_rounds:
            # 自動的に次のラウンドへ（簡易版：手動で進める場合は削除）
            pass
    
    def render(self, screen):
        """描画処理"""
        # トランジション中の描画
        if self.current_mode == ViewMode.TRANSITIONING:
            self._render_transition(screen)
            return
        
        # ESビューの場合は、オーバービューを背景として描画
        if self.current_mode == ViewMode.ES_CHECK:
            # 背景を塗りつぶし
            screen.fill(config.COLOR_LIGHT_GRAY)
            # まずオーバービューを上方向にオフセットして描画（背景として）
            overview_layer = self.ui_layers.get(ViewMode.OVERVIEW)
            es_layer = self.ui_layers.get(ViewMode.ES_CHECK)
            if overview_layer:
                # トランジション完了後の状態を保持（上方向にオフセット）
                offset_y = -config.SCREEN_HEIGHT * 0.8
                # 一時サーフェスに描画（選択されたESを除く）
                # 机の足が見えるように、サーフェスのサイズを大きくする
                surface_height = config.SCREEN_HEIGHT + abs(int(offset_y))  # オフセット分だけ拡張
                overview_surface = pygame.Surface((config.SCREEN_WIDTH, surface_height))
                overview_surface.fill(config.COLOR_LIGHT_GRAY)  # 背景を塗りつぶし
                # 現在表示中のESを非表示にする
                hide_index = es_layer.current_student_index if es_layer else None
                # ESビュー表示時はUIボタンを非表示
                overview_layer.render(overview_surface, hide_es_index=hide_index, hide_ui=True)
                # オフセットして描画
                screen.blit(overview_surface, (0, offset_y))
            # 面接官の足を描画
            self._render_interviewer_feet(screen)
            # その上にESビューを描画（背景は透明）
            if es_layer:
                es_layer.render(screen)
        else:
            # 現在のモードのレイヤーを描画
            current_layer = self.ui_layers.get(self.current_mode)
            if current_layer:
                current_layer.render(screen)
        
        # 質問モードのポップアップは常に描画
        if self.current_mode == ViewMode.QUESTION_SELECT:
            question_layer = self.ui_layers.get(ViewMode.QUESTION_SELECT)
            if question_layer and question_layer.popup_window:
                question_layer.popup_window.render_popup(screen)
    
    def _render_interviewer_feet(self, screen):
        """面接官の足を描画"""
        feet_height = self.interviewer_feet_image.get_height()
        
        # トランジション中またはESビュー表示中
        if self.transition.is_active:
            offset_y = self.transition.get_interviewer_feet_offset_y(feet_height)
        elif self.current_mode == ViewMode.ES_CHECK:
            offset_y = 0  # ESビュー表示中は完全に表示
        else:
            return  # オーバービュー表示中は非表示
        
        # 画面下部中央に配置
        feet_x = (config.SCREEN_WIDTH - self.interviewer_feet_image.get_width()) // 2
        feet_y = config.SCREEN_HEIGHT - feet_height + offset_y
        
        # 画面内にある場合のみ描画
        if feet_y < config.SCREEN_HEIGHT:
            screen.blit(self.interviewer_feet_image, (feet_x, feet_y))
    
    def _render_transition(self, screen):
        """トランジション中の描画"""
        # 画面をクリア（残像を防ぐ）
        screen.fill(config.COLOR_LIGHT_GRAY)
        
        progress = self.transition.progress
        eased_progress = self.transition._ease_in_out_cubic(progress)
        is_reverse = self.transition.is_reverse
        
        if is_reverse:
            # 逆方向：ESビュー→オーバービュー
            self._render_reverse_transition(screen, progress, eased_progress)
        else:
            # 順方向：オーバービュー→ESビュー
            self._render_forward_transition(screen, progress, eased_progress)
    
    def _render_forward_transition(self, screen, progress, eased_progress):
        """順方向のトランジション描画（オーバービュー→ESビュー）"""
        # 背景を塗りつぶし
        screen.fill(config.COLOR_LIGHT_GRAY)
        
        # オーバービューレイヤーを上方向にオフセットして描画
        overview_layer = self.ui_layers.get(ViewMode.OVERVIEW)
        if overview_layer:
            offset_y = self.transition.get_overview_offset_y()
            # 一時サーフェスに描画（選択されたESを除く）
            # 机の足が見えるように、必要な分だけサーフェスを拡張
            max_offset = int(config.SCREEN_HEIGHT * 0.8)
            surface_height = config.SCREEN_HEIGHT + max_offset  # 最大オフセット分だけ拡張
            overview_surface = pygame.Surface((config.SCREEN_WIDTH, surface_height))
            # デバッグ：背景を紫色で塗りつぶして一時サーフェスの範囲を確認
            overview_surface.fill((128, 0, 128))  # 紫色
            # トランジション中はUIボタンを非表示
            overview_layer.render(overview_surface, hide_es_index=self.transition.target_es_index, hide_ui=True)
            # オフセットして描画
            screen.blit(overview_surface, (0, offset_y))
        
        # 面接官の足を描画（ESの下）
        self._render_interviewer_feet(screen)
        
        # トランジション中のESを描画
        if self.transition.is_active:
            es_index = self.transition.target_es_index
            overview_layer = self.ui_layers.get(ViewMode.OVERVIEW)
            
            if overview_layer and 0 <= es_index < len(overview_layer.es_icons):
                es_info = overview_layer.es_icons[es_index]
                student = es_info['student']
                
                # 現在の位置とサイズを取得
                current_pos = self.transition.get_current_pos()
                current_size = self.transition.get_current_size()
                perspective_ratio = self.transition.get_current_perspective_ratio()
                
                # ES画像を取得して3D効果を適用
                from utils.perspective_transform import apply_perspective_transform
                es_image = student.entry_sheet.image
                
                # 3D効果を適用（トランジション中は徐々に減らして正面の見た目に）
                if perspective_ratio > 0.01:
                    # 3D効果あり
                    transformed_image = apply_perspective_transform(es_image, perspective_ratio=perspective_ratio)
                else:
                    # 正面の見た目（3D効果なし）
                    transformed_image = es_image
                
                # サイズに合わせてスケール
                img_width, img_height = transformed_image.get_size()
                scale_factor_x = current_size[0] / img_width
                scale_factor_y = current_size[1] / img_height
                scale_factor = min(scale_factor_x, scale_factor_y)
                scaled_size = (int(img_width * scale_factor), int(img_height * scale_factor))
                scaled_image = pygame.transform.scale(transformed_image, scaled_size)
                
                # 描画（中心を基準に、後半はESビューの位置に合わせる）
                if progress > 0.5:
                    # 後半はESビューの位置に徐々に移動（右辺が真ん中より少し右にはみ出る位置）
                    es_pos_progress = (progress - 0.5) / 0.5
                    final_pos = (config.SCREEN_WIDTH * 2 // 5, config.SCREEN_HEIGHT // 2)
                    blended_pos = (
                        int(current_pos[0] + (final_pos[0] - current_pos[0]) * es_pos_progress),
                        int(current_pos[1] + (final_pos[1] - current_pos[1]) * es_pos_progress)
                    )
                    image_rect = scaled_image.get_rect(center=blended_pos)
                else:
                    image_rect = scaled_image.get_rect(center=current_pos)
                screen.blit(scaled_image, image_rect.topleft)
        
        # ESビューのUI要素を描画（背景は透明）
        # トランジション完了後に表示
        if progress > 0.9:
            es_layer = self.ui_layers.get(ViewMode.ES_CHECK)
            if es_layer:
                # UI要素を描画（ボタン、会話ログ、名前など）
                es_layer._render_ui_only(screen)
    
    def _render_reverse_transition(self, screen, progress, eased_progress):
        """逆方向のトランジション描画（ESビュー→オーバービュー）"""
        # 背景を塗りつぶし
        screen.fill(config.COLOR_LIGHT_GRAY)
        
        # オーバービューレイヤーを上方向にオフセットして描画（下から戻る）
        overview_layer = self.ui_layers.get(ViewMode.OVERVIEW)
        if overview_layer:
            offset_y = self.transition.get_overview_offset_y()
            # 一時サーフェスに描画（選択されたESを除く）
            # 机の足が見えるように、必要な分だけサーフェスを拡張
            max_offset = int(config.SCREEN_HEIGHT * 0.8)
            surface_height = config.SCREEN_HEIGHT + max_offset  # 最大オフセット分だけ拡張
            overview_surface = pygame.Surface((config.SCREEN_WIDTH, surface_height))
            # デバッグ：背景を紫色で塗りつぶして一時サーフェスの範囲を確認
            overview_surface.fill((128, 0, 128))  # 紫色
            # トランジション中はUIボタンを非表示
            overview_layer.render(overview_surface, hide_es_index=self.transition.target_es_index, hide_ui=True)
            # オフセットして描画
            screen.blit(overview_surface, (0, offset_y))
        
        # ESビューのUI要素を描画（背景は透明）
        # トランジション開始時のみ表示
        if progress < 0.1:
            es_layer = self.ui_layers.get(ViewMode.ES_CHECK)
            if es_layer:
                # UI要素を描画（ボタン、会話ログ、名前など）
                es_layer._render_ui_only(screen)
        
        # 面接官の足を描画（ESの下）
        self._render_interviewer_feet(screen)
        
        # トランジション中のESを描画（ESビューからオーバービューへ移動）
        if self.transition.is_active:
            es_index = self.transition.target_es_index
            es_layer = self.ui_layers.get(ViewMode.ES_CHECK)
            
            if es_layer and es_layer.transition_es_image:
                # ESビューのES画像を使用
                es_image = es_layer.transition_es_image
                
                # 現在の位置とサイズを取得
                current_pos = self.transition.get_current_pos()
                current_size = self.transition.get_current_size()
                perspective_ratio = self.transition.get_current_perspective_ratio()
                
                # 3D効果を適用（トランジション中は徐々に増やして台形に）
                from utils.perspective_transform import apply_perspective_transform
                if perspective_ratio > 0.01:
                    # 3D効果あり
                    transformed_image = apply_perspective_transform(es_image, perspective_ratio=perspective_ratio)
                else:
                    # 正面の見た目（3D効果なし）
                    transformed_image = es_image
                
                # サイズに合わせてスケール
                img_width, img_height = transformed_image.get_size()
                scale_factor_x = current_size[0] / img_width
                scale_factor_y = current_size[1] / img_height
                scale_factor = min(scale_factor_x, scale_factor_y)
                scaled_size = (int(img_width * scale_factor), int(img_height * scale_factor))
                scaled_image = pygame.transform.scale(transformed_image, scaled_size)
                
                # 描画（中心を基準に）
                image_rect = scaled_image.get_rect(center=current_pos)
                screen.blit(scaled_image, image_rect.topleft)
    
    def handle_event(self, event):
        """イベント処理"""
        # Handle question window events first (for text input)
        if self.current_mode == ViewMode.QUESTION_SELECT:
            question_layer = self.ui_layers.get(ViewMode.QUESTION_SELECT)
            if question_layer and question_layer.popup_window and question_layer.popup_window.is_visible:
                if question_layer.popup_window.handle_event(event):
                    return  # Event handled by question window
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # 左クリック
                current_layer = self.ui_layers.get(self.current_mode)
                if current_layer:
                    current_layer.handle_click(event.pos)
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.current_mode == ViewMode.QUESTION_SELECT or self.current_mode == ViewMode.ES_CHECK:
                    self.set_mode(ViewMode.OVERVIEW)
                elif self.current_mode == ViewMode.OVERVIEW:
                    # ラウンド終了処理
                    if self.session.current_round < self.session.max_rounds:
                        # 1人をランダムに落とす（簡易版）
                        active_students = [s for s in self.session.active_students if not s.is_eliminated]
                        if len(active_students) > 1:
                            import random
                            student_to_eliminate = random.choice(active_students)
                            self.session.eliminate_student(student_to_eliminate.id)
                            self.session.next_round()
                            # UIを再初期化
                            self.ui_layers[ViewMode.OVERVIEW] = OverviewLayer(self, self.session)
                            self.ui_layers[ViewMode.QUESTION_SELECT] = QuestionModeLayer(self, self.session)
                    else:
                        # 最終結果へ
                        self.scene_manager.change_scene("RESULT")

