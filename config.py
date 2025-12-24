"""
ゲーム設定ファイル
"""
import pygame
import os
import platform

# 画面設定
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60

# 色定義
COLOR_WHITE = (255, 255, 255)
COLOR_BLACK = (0, 0, 0)
COLOR_GRAY = (128, 128, 128)
COLOR_LIGHT_GRAY = (200, 200, 200)
COLOR_DARK_GRAY = (64, 64, 64)
COLOR_BLUE = (100, 150, 255)
COLOR_RED = (255, 100, 100)
COLOR_GREEN = (100, 255, 100)
COLOR_YELLOW = (255, 255, 100)

# フォント設定
FONT_SIZE_NORMAL = 24
FONT_SIZE_LARGE = 32
FONT_SIZE_SMALL = 18

# 日本語フォントのパスを取得
def get_japanese_font_path():
    """システムの日本語フォントパスを取得"""
    system = platform.system()
    
    if system == "Darwin":  # macOS
        # macOSの一般的な日本語フォントパス
        font_paths = [
            "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
            "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
            "/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
            "/System/Library/Fonts/AppleGothic.ttf",
            "/System/Library/Fonts/STHeiti Light.ttc",
        ]
        for path in font_paths:
            if os.path.exists(path):
                return path
    elif system == "Windows":
        # Windowsの一般的な日本語フォントパス
        font_paths = [
            "C:/Windows/Fonts/msgothic.ttc",
            "C:/Windows/Fonts/msmincho.ttc",
            "C:/Windows/Fonts/meiryo.ttc",
        ]
        for path in font_paths:
            if os.path.exists(path):
                return path
    elif system == "Linux":
        # Linuxの一般的な日本語フォントパス
        font_paths = [
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
        for path in font_paths:
            if os.path.exists(path):
                return path
    
    # フォントが見つからない場合はNoneを返す（デフォルトフォントを使用）
    return None

# 日本語フォントパスを取得
JAPANESE_FONT_PATH = get_japanese_font_path()

def get_font(size):
    """日本語対応フォントを取得"""
    if JAPANESE_FONT_PATH:
        try:
            return pygame.font.Font(JAPANESE_FONT_PATH, size)
        except:
            # フォントの読み込みに失敗した場合はデフォルトフォントを使用
            return pygame.font.Font(None, size)
    else:
        # 日本語フォントが見つからない場合はデフォルトフォントを使用
        return pygame.font.Font(None, size)

# ゲーム設定
MAX_ROUNDS = 3
INITIAL_STUDENTS = 4
ACTION_POINTS_PER_ROUND = 10

# コスト設定
COST_QUESTION_ALL = 3  # 全員への質問のコスト
COST_QUESTION_INDIVIDUAL = 1  # 個人への質問のコスト

# Company Types
class CompanyType:
    IT = "IT"
    MANUFACTURING = "Manufacturing"
    TRADING = "Trading"
    FINANCE = "Finance"
    SERVICE = "Service"
    
# Company match table
COMPANY_MATCH_TABLE = {
    "IT": {CompanyType.IT: 100, CompanyType.MANUFACTURING: 30, CompanyType.TRADING: 20, CompanyType.FINANCE: 10, CompanyType.SERVICE: 40},
    "Manufacturing": {CompanyType.IT: 20, CompanyType.MANUFACTURING: 100, CompanyType.TRADING: 40, CompanyType.FINANCE: 10, CompanyType.SERVICE: 30},
    "Trading": {CompanyType.IT: 10, CompanyType.MANUFACTURING: 30, CompanyType.TRADING: 100, CompanyType.FINANCE: 50, CompanyType.SERVICE: 40},
    "Finance": {CompanyType.IT: 20, CompanyType.MANUFACTURING: 10, CompanyType.TRADING: 50, CompanyType.FINANCE: 100, CompanyType.SERVICE: 30},
    "Service": {CompanyType.IT: 40, CompanyType.MANUFACTURING: 20, CompanyType.TRADING: 30, CompanyType.FINANCE: 20, CompanyType.SERVICE: 100},
}

# デフォルトの企業種別（プレイヤーの会社）
DEFAULT_COMPANY_TYPE = CompanyType.IT

