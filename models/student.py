"""
就活生モデル
"""
import random
import config
from models.entry_sheet import EntrySheet

class Student:
    def __init__(self, student_id: int, name: str, attributes: dict):
        self.id = student_id
        self.name = name
        self.attributes = attributes
        self.entry_sheet = self._generate_entry_sheet()
        self.appearance_image = self._generate_appearance_image()
        self.match_score = 0
        self.is_eliminated = False
    
    def _generate_entry_sheet(self):
        """Generate ES"""
        # Get desired company type from attributes
        desired_company = self.attributes.get("desired_company", "IT")
        
        # Generate ES content
        content_text = f"""
[Motivation]
{self.name} has strong interest in {desired_company} industry.
{self.attributes.get('motivation', 'Want to grow.')}

[Self PR]
{self.attributes.get('self_pr', 'Value teamwork.')}

[Strength]
{self.attributes.get('strength', 'Communication skills')}
"""
        
        summary = f"{self.name}\nDesired: {desired_company}\n{self.attributes.get('motivation', '')[:30]}"
        
        return EntrySheet(content_text, summary, self.name)
    
    def _generate_appearance_image(self):
        """就活生の見た目画像を生成（簡易版）"""
        import pygame
        surface = pygame.Surface((150, 200))
        # ランダムな色で就活生を表現
        color = (
            random.randint(100, 255),
            random.randint(100, 255),
            random.randint(100, 255)
        )
        surface.fill(color)
        pygame.draw.rect(surface, config.COLOR_BLACK, (0, 0, 150, 200), 2)
        
        # 名前を描画
        font = config.get_font(24)
        text_surface = font.render(self.name[:6], True, config.COLOR_BLACK)
        text_rect = text_surface.get_rect(center=(75, 100))
        surface.blit(text_surface, text_rect)
        
        return surface
    
    def calculate_match(self, company_type: str) -> int:
        """企業マッチ度を計算"""
        desired_company = self.attributes.get("desired_company", "IT")
        match_table = config.COMPANY_MATCH_TABLE.get(desired_company, {})
        match_score = match_table.get(company_type, 50)
        self.match_score = match_score
        return match_score

