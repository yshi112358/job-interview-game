"""
エントリーシート（ES）モデル
"""
import pygame
import config
import random

class EntrySheet:
    def __init__(self, content_text: str, summary: str, student_name: str = ""):
        self.content_text = content_text
        self.summary = summary
        self.student_name = student_name
        self.image = self._generate_image()
    
    def _generate_image(self):
        """ESの画像を生成（履歴書風）"""
        # 画面サイズに合わせて適切なサイズに調整（縦長の履歴書フォーム）
        # 遠目でも見やすいように、適度なサイズに
        width, height = 450, 630
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        surface.fill(config.COLOR_WHITE)
        
        # 外枠（太め）
        pygame.draw.rect(surface, config.COLOR_BLACK, (0, 0, width, height), 3)
        
        # 余白設定
        margin_x = 20
        margin_y = 20
        content_width = width - margin_x * 2
        
        # タイトル「履歴書」（左上、大きく）
        font_title = config.get_font(36)
        title_text = "履歴書"
        title_surface = font_title.render(title_text, True, config.COLOR_BLACK)
        surface.blit(title_surface, (margin_x, margin_y))
        
        # 日付（右上）
        font_date = config.get_font(20)
        date_text = "2025年 5月 1日 現在"
        date_surface = font_date.render(date_text, True, config.COLOR_BLACK)
        date_rect = date_surface.get_rect(topright=(width - margin_x, margin_y))
        surface.blit(date_surface, date_rect)
        
        # 写真欄（右上、大きめ）
        photo_size = 60
        photo_x = width - photo_size - margin_x
        photo_y = margin_y + 35
        pygame.draw.rect(surface, config.COLOR_BLACK, (photo_x, photo_y, photo_size, photo_size), 2)
        # 写真の代わりに色付きの四角（顔のシルエット風）
        photo_color = (240, 230, 220)
        pygame.draw.rect(surface, photo_color, (photo_x + 3, photo_y + 3, photo_size - 6, photo_size - 6))
        # 顔のシルエットを簡易的に描画
        pygame.draw.circle(surface, (200, 190, 180), (photo_x + photo_size // 2, photo_y + photo_size // 2 - 5), 12)
        pygame.draw.ellipse(surface, (200, 190, 180), (photo_x + photo_size // 2 - 15, photo_y + photo_size // 2 + 8, 30, 18))
        
        # 個人情報セクション
        y_pos = margin_y + 50
        line_height = 32  # 行の高さを大きくして見やすく
        label_width = 80  # ラベル幅
        value_width = content_width - label_width - 20
        
        # ふりがな欄
        pygame.draw.rect(surface, config.COLOR_BLACK, (margin_x, y_pos, label_width, line_height), 1)
        font_label = config.get_font(18)
        furigana_text = "ふりがな"
        furigana_surface = font_label.render(furigana_text, True, config.COLOR_BLACK)
        furigana_rect = furigana_surface.get_rect(center=(margin_x + label_width // 2, y_pos + line_height // 2))
        surface.blit(furigana_surface, furigana_rect)
        
        # ふりがなの値欄
        pygame.draw.rect(surface, config.COLOR_BLACK, (margin_x + label_width + 10, y_pos, value_width, line_height), 1)
        
        # 氏名欄
        y_pos += line_height + 5
        pygame.draw.rect(surface, config.COLOR_BLACK, (margin_x, y_pos, label_width, line_height), 1)
        name_text = "氏名"
        name_label = font_label.render(name_text, True, config.COLOR_BLACK)
        name_rect = name_label.get_rect(center=(margin_x + label_width // 2, y_pos + line_height // 2))
        surface.blit(name_label, name_rect)
        
        # 氏名の値欄
        pygame.draw.rect(surface, config.COLOR_BLACK, (margin_x + label_width + 10, y_pos, value_width, line_height), 1)
        if self.student_name:
            font_value = config.get_font(24)
            name_value = font_value.render(self.student_name, True, config.COLOR_BLACK)
            surface.blit(name_value, (margin_x + label_width + 15, y_pos + 4))
        
        # 生年月日
        y_pos += line_height + 5
        pygame.draw.rect(surface, config.COLOR_BLACK, (margin_x, y_pos, label_width, line_height), 1)
        birth_text = "生年月日"
        birth_surface = font_label.render(birth_text, True, config.COLOR_BLACK)
        birth_rect = birth_surface.get_rect(center=(margin_x + label_width // 2, y_pos + line_height // 2))
        surface.blit(birth_surface, birth_rect)
        
        pygame.draw.rect(surface, config.COLOR_BLACK, (margin_x + label_width + 10, y_pos, value_width, line_height), 1)
        year = random.randint(1998, 2005)
        month = random.randint(1, 12)
        day = random.randint(1, 28)
        age = 2025 - year
        birth_value = f"{year}年 {month}月 {day}日 (満 {age} 歳)"
        font_value = config.get_font(20)
        birth_val_surface = font_value.render(birth_value, True, config.COLOR_BLACK)
        surface.blit(birth_val_surface, (margin_x + label_width + 15, y_pos + 4))
        
        # 性別
        y_pos += line_height + 5
        pygame.draw.rect(surface, config.COLOR_BLACK, (margin_x, y_pos, label_width, line_height), 1)
        gender_text = "性別"
        gender_surface = font_label.render(gender_text, True, config.COLOR_BLACK)
        gender_rect = gender_surface.get_rect(center=(margin_x + label_width // 2, y_pos + line_height // 2))
        surface.blit(gender_surface, gender_rect)
        
        pygame.draw.rect(surface, config.COLOR_BLACK, (margin_x + label_width + 10, y_pos, value_width, line_height), 1)
        gender_val = random.choice(["男", "女"])
        gender_val_surface = font_value.render(gender_val, True, config.COLOR_BLACK)
        surface.blit(gender_val_surface, (margin_x + label_width + 15, y_pos + 4))
        
        # 現住所
        y_pos += line_height + 5
        pygame.draw.rect(surface, config.COLOR_BLACK, (margin_x, y_pos, label_width, line_height), 1)
        address_text = "現住所"
        address_surface = font_label.render(address_text, True, config.COLOR_BLACK)
        address_rect = address_surface.get_rect(center=(margin_x + label_width // 2, y_pos + line_height // 2))
        surface.blit(address_surface, address_rect)
        
        pygame.draw.rect(surface, config.COLOR_BLACK, (margin_x + label_width + 10, y_pos, value_width, line_height), 1)
        postal = f"〒{random.randint(100, 999)}-{random.randint(1000, 9999)}"
        postal_surface = font_value.render(postal, True, config.COLOR_BLACK)
        surface.blit(postal_surface, (margin_x + label_width + 15, y_pos + 4))
        
        # 住所の値（2行目）
        y_pos += line_height + 5
        pygame.draw.rect(surface, config.COLOR_BLACK, (margin_x + label_width + 10, y_pos, value_width, line_height), 1)
        prefectures = ["東京都", "神奈川県", "千葉県", "埼玉県", "大阪府", "愛知県"]
        cities = ["渋谷区", "新宿区", "港区", "中央区", "世田谷区"]
        address_val = f"{random.choice(prefectures)}{random.choice(cities)}"
        address_val_surface = font_value.render(address_val, True, config.COLOR_BLACK)
        surface.blit(address_val_surface, (margin_x + label_width + 15, y_pos + 4))
        
        # 電話
        y_pos += line_height + 5
        pygame.draw.rect(surface, config.COLOR_BLACK, (margin_x, y_pos, label_width, line_height), 1)
        phone_text = "電話"
        phone_surface = font_label.render(phone_text, True, config.COLOR_BLACK)
        phone_rect = phone_surface.get_rect(center=(margin_x + label_width // 2, y_pos + line_height // 2))
        surface.blit(phone_surface, phone_rect)
        
        pygame.draw.rect(surface, config.COLOR_BLACK, (margin_x + label_width + 10, y_pos, value_width, line_height), 1)
        phone_val = f"0{random.randint(1, 9)}-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}"
        phone_val_surface = font_value.render(phone_val, True, config.COLOR_BLACK)
        surface.blit(phone_val_surface, (margin_x + label_width + 15, y_pos + 4))
        
        # E-mail
        y_pos += line_height + 5
        pygame.draw.rect(surface, config.COLOR_BLACK, (margin_x, y_pos, label_width, line_height), 1)
        email_text = "E-mail"
        email_surface = font_label.render(email_text, True, config.COLOR_BLACK)
        email_rect = email_surface.get_rect(center=(margin_x + label_width // 2, y_pos + line_height // 2))
        surface.blit(email_surface, email_rect)
        
        pygame.draw.rect(surface, config.COLOR_BLACK, (margin_x + label_width + 10, y_pos, value_width, line_height), 1)
        email_val = f"example{random.randint(100, 999)}@email.co.jp"
        email_val_surface = font_value.render(email_val[:25], True, config.COLOR_BLACK)
        surface.blit(email_val_surface, (margin_x + label_width + 15, y_pos + 4))
        
        # 学歴・職歴セクション（区切り線）
        y_pos += line_height + 15
        pygame.draw.line(surface, config.COLOR_BLACK, (margin_x, y_pos), (width - margin_x, y_pos), 2)
        
        y_pos += 10
        education_text = "学歴・職歴"
        font_section = config.get_font(22)
        edu_surface = font_section.render(education_text, True, config.COLOR_BLACK)
        surface.blit(edu_surface, (margin_x, y_pos))
        
        # 学歴の内容
        y_pos += 35
        grad_year = random.randint(2015, 2020)
        high_start = grad_year + 3
        high_grad = high_start + 3
        uni_start = high_grad
        
        edu_lines = [
            f"{grad_year}年 3月  中学校 卒業",
            f"{high_start}年 4月  高等学校 入学",
            f"{high_grad}年 3月  高等学校 卒業",
            f"{uni_start}年 4月  大学 入学",
            f"{uni_start + 4}年 3月  大学 卒業見込み"
        ]
        
        font_content = config.get_font(20)
        for line in edu_lines:
            if y_pos + line_height < height - 20:
                line_surface = font_content.render(line, True, config.COLOR_BLACK)
                surface.blit(line_surface, (margin_x + 10, y_pos))
                y_pos += line_height
        
        # 職歴
        y_pos += 10
        work_text = "職歴"
        work_surface = font_section.render(work_text, True, config.COLOR_BLACK)
        surface.blit(work_surface, (margin_x, y_pos))
        
        y_pos += 35
        no_work_surface = font_content.render("なし", True, config.COLOR_BLACK)
        surface.blit(no_work_surface, (margin_x + 10, y_pos))
        
        y_pos += line_height + 10
        end_text = "以上"
        end_surface = font_content.render(end_text, True, config.COLOR_BLACK)
        end_rect = end_surface.get_rect(bottomright=(width - margin_x, y_pos))
        surface.blit(end_surface, end_rect)
        
        return surface

