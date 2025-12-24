"""
ES表示レイヤー
"""
import pygame
import config
from ui_layers.ui_layer import UILayer
from ui.button import Button
from ui.text_area import TextArea

class ESViewLayer(UILayer):
    def __init__(self, interview_scene, session):
        self.interview_scene = interview_scene
        self.session = session
        self.current_student_index = 0
        self.btn_back_overview = None
        self.btn_prev = None
        self.btn_next = None
        # 遷移モーションで移動してきたESオブジェクトを使用（self.es_imageは破棄）
        self.transition_es_image = None
        self.transition_es_pos = None
        self.text_area_logs = None
        self._initialize_ui()
    
    def _initialize_ui(self):
        """UIを初期化"""
        screen_width = config.SCREEN_WIDTH
        screen_height = config.SCREEN_HEIGHT
        
        # Back button
        self.btn_back_overview = Button(
            screen_width // 2 - 100,
            10,
            200,
            50,
            "オーバービューに戻る",
            lambda: self.interview_scene.set_mode("OVERVIEW"),
            config.COLOR_GRAY
        )
        
        # Previous button（左側、会話ログの左側に配置）
        self.btn_prev = Button(
            10,
            screen_height // 2 - 25,
            100,
            50,
            "前へ",
            self._prev_student,
            config.COLOR_BLUE
        )
        
        # Next button（右側、ESの右側に配置）
        self.btn_next = Button(
            screen_width - 110,
            screen_height // 2 - 25,
            100,
            50,
            "次へ",
            self._next_student,
            config.COLOR_BLUE
        )
        
        # 遷移モーションで移動してきたESオブジェクトを使用するため、
        # ES表示エリアの設定は遷移モーションから受け取る
        
        # 会話ログエリア（ESの右側、ボタンに被らない位置）
        # ESの右辺が真ん中より少し右なので、会話ログはその右側に配置
        es_right_edge = screen_width * 2 // 5 + (screen_width // 2 - 20) // 2  # ESの右辺
        log_x = es_right_edge + 20  # ESの右側にマージンを設けて配置
        log_y = 70  # 上側のマージン
        log_width = screen_width - log_x - 130  # 右側のボタンに被らない幅
        log_height = screen_height - 150  # ボタンに被らない高さ
        self.text_area_logs = TextArea(
            log_x,
            log_y,
            log_width,
            log_height,
            config.FONT_SIZE_SMALL
        )
    
    def show_student(self, index):
        """指定されたインデックスの就活生を表示"""
        active_students = [s for s in self.session.active_students if not s.is_eliminated]
        if 0 <= index < len(active_students):
            self.current_student_index = index
            self._update_display()
    
    def set_transition_es(self, es_image, es_pos):
        """遷移モーションで移動してきたESオブジェクトを設定"""
        self.transition_es_image = es_image
        self.transition_es_pos = es_pos
        # 会話ログを更新
        self._update_display()
    
    def _prev_student(self):
        """前の就活生を表示"""
        active_students = [s for s in self.session.active_students if not s.is_eliminated]
        if len(active_students) > 0:
            self.current_student_index = (self.current_student_index - 1) % len(active_students)
            self._update_es_for_current_student()
            self._update_display()
    
    def _next_student(self):
        """次の就活生を表示"""
        active_students = [s for s in self.session.active_students if not s.is_eliminated]
        if len(active_students) > 0:
            self.current_student_index = (self.current_student_index + 1) % len(active_students)
            self._update_es_for_current_student()
            self._update_display()
    
    def _update_es_for_current_student(self):
        """現在の就活生のESオブジェクトを更新（前/次ボタン用）"""
        active_students = [s for s in self.session.active_students if not s.is_eliminated]
        if 0 <= self.current_student_index < len(active_students):
            student = active_students[self.current_student_index]
            # 遷移モーションと同じサイズ・位置でESを表示
            if self.transition_es_pos:
                # 既存の位置とサイズを使用
                es_image = student.entry_sheet.image
                # 遷移モーションと同じサイズにスケール
                transition = getattr(self.interview_scene, 'transition', None)
                if transition and hasattr(transition, 'target_size'):
                    target_size = transition.target_size
                else:
                    target_size = (config.SCREEN_WIDTH // 2 - 20, config.SCREEN_HEIGHT - 150)
                img_width, img_height = es_image.get_size()
                scale_factor_x = target_size[0] / img_width
                scale_factor_y = target_size[1] / img_height
                scale_factor = min(scale_factor_x, scale_factor_y)
                scaled_size = (int(img_width * scale_factor), int(img_height * scale_factor))
                scaled_image = pygame.transform.scale(es_image, scaled_size)
                self.transition_es_image = scaled_image
                # 位置はそのまま維持
    
    def _update_display(self):
        """表示を更新（会話ログのみ）"""
        active_students = [s for s in self.session.active_students if not s.is_eliminated]
        if 0 <= self.current_student_index < len(active_students):
            student = active_students[self.current_student_index]
            
            # Display conversation logs
            logs = self.session.get_student_logs(student.id)
            log_text = "\n".join([log.get_formatted_text() for log in logs])
            self.text_area_logs.set_text(log_text if log_text else "会話ログなし")
    
    def update(self):
        """更新処理"""
        mouse_pos = pygame.mouse.get_pos()
        if self.btn_back_overview:
            self.btn_back_overview.update(mouse_pos)
        if self.btn_prev:
            self.btn_prev.update(mouse_pos)
        if self.btn_next:
            self.btn_next.update(mouse_pos)
    
    def render(self, screen):
        """描画処理"""
        # 背景は透明（オーバービューが見えるように）
        
        # 就活生情報を表示
        active_students = [s for s in self.session.active_students if not s.is_eliminated]
        if 0 <= self.current_student_index < len(active_students):
            student = active_students[self.current_student_index]
            
            # 名前を表示（ESの上に配置）
            font = config.get_font(config.FONT_SIZE_LARGE)
            name_surface = font.render(student.name, True, config.COLOR_BLACK)
            # ESの上端より少し上に配置
            if self.transition_es_pos:
                name_y = self.transition_es_pos[1] - 30
                name_x = self.transition_es_pos[0] - name_surface.get_width() // 2
            else:
                name_y = 40
                name_x = config.SCREEN_WIDTH * 2 // 5 - name_surface.get_width() // 2
            screen.blit(name_surface, (name_x, name_y))
        
        # 遷移モーションで移動してきたESオブジェクトを描画
        if self.transition_es_image and self.transition_es_pos:
            # ESの中心位置を基準に描画
            es_rect = self.transition_es_image.get_rect(center=self.transition_es_pos)
            screen.blit(self.transition_es_image, es_rect.topleft)
        
        # 会話ログエリアを描画
        if self.text_area_logs:
            self.text_area_logs.render(screen)
        
        # ボタンを最後に描画（ESオブジェクトの上に表示されるように）
        if self.btn_back_overview:
            self.btn_back_overview.render(screen)
        if self.btn_prev:
            self.btn_prev.render(screen)
        if self.btn_next:
            self.btn_next.render(screen)
    
    def handle_click(self, pos):
        """クリック処理"""
        if self.btn_back_overview and self.btn_back_overview.handle_click(pos):
            return True
        if self.btn_prev and self.btn_prev.handle_click(pos):
            return True
        if self.btn_next and self.btn_next.handle_click(pos):
            return True
        return False
    
    def _render_ui_only(self, screen):
        """UI要素のみを描画（遷移モーション中のフェードイン用）"""
        # ボタンを描画
        if self.btn_back_overview:
            self.btn_back_overview.render(screen)
        if self.btn_prev:
            self.btn_prev.render(screen)
        if self.btn_next:
            self.btn_next.render(screen)
        
        # 就活生情報を表示
        active_students = [s for s in self.session.active_students if not s.is_eliminated]
        if 0 <= self.current_student_index < len(active_students):
            student = active_students[self.current_student_index]
            
            # 名前を表示（ESの上に配置）
            font = config.get_font(config.FONT_SIZE_LARGE)
            name_surface = font.render(student.name, True, config.COLOR_BLACK)
            # ESの上端より少し上に配置
            if self.transition_es_pos:
                name_y = self.transition_es_pos[1] - 30
                name_x = self.transition_es_pos[0] - name_surface.get_width() // 2
            else:
                name_y = 40
                name_x = config.SCREEN_WIDTH * 2 // 5 - name_surface.get_width() // 2
            screen.blit(name_surface, (name_x, name_y))
        
        # 会話ログエリアを描画
        if self.text_area_logs:
            self.text_area_logs.render(screen)

