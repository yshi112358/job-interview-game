"""
CRT（ブラウン管）風ポストプロセスエフェクト
pygame + moderngl を使用した実装

エフェクト:
- 樽型歪み (Barrel Distortion)
- 色収差 (Chromatic Aberration)
- スキャンライン (Scanlines)
- ノイズ (Noise)
- ビネット (Vignette)
"""

import pygame
import moderngl
import numpy as np
import math
import struct

# ウィンドウ設定
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# 頂点シェーダー (GLSL)
VERTEX_SHADER = """
#version 330 core

in vec2 in_position;
in vec2 in_texcoord;

out vec2 v_texcoord;

void main() {
    gl_Position = vec4(in_position, 0.0, 1.0);
    v_texcoord = in_texcoord;
}
"""

# フラグメントシェーダー (GLSL) - CRTエフェクト
FRAGMENT_SHADER = """
#version 330 core

uniform sampler2D u_texture;
uniform float u_time;
uniform vec2 u_resolution;

in vec2 v_texcoord;
out vec4 fragColor;

// 疑似乱数生成
float random(vec2 st) {
    return fract(sin(dot(st.xy, vec2(12.9898, 78.233))) * 43758.5453123);
}

// 樽型歪み (Barrel Distortion)
vec2 barrelDistortion(vec2 uv, float strength) {
    vec2 centered = uv - 0.5;
    float dist = length(centered);
    float distortion = 1.0 + dist * dist * strength;
    return centered * distortion + 0.5;
}

// 色収差 (Chromatic Aberration)
vec3 chromaticAberration(sampler2D tex, vec2 uv, float amount) {
    vec2 offset = (uv - 0.5) * amount;
    float r = texture(tex, uv + offset).r;
    float g = texture(tex, uv).g;
    float b = texture(tex, uv - offset).b;
    return vec3(r, g, b);
}

// スキャンライン
float scanline(vec2 uv, float time) {
    float scanlineIntensity = 0.15;
    float scanlineCount = u_resolution.y * 0.75;
    
    // 静的スキャンライン
    float line = sin(uv.y * scanlineCount * 3.14159) * 0.5 + 0.5;
    
    // 動くスキャンライン（走査線の移動）
    float movingLine = sin((uv.y + time * 0.1) * 20.0) * 0.5 + 0.5;
    movingLine = smoothstep(0.3, 0.7, movingLine);
    
    return 1.0 - scanlineIntensity * (1.0 - line) - 0.05 * (1.0 - movingLine);
}

// ノイズ
float noise(vec2 uv, float time) {
    float noiseAmount = 0.08;
    float n = random(uv * 1000.0 + time * 100.0);
    return 1.0 - noiseAmount + noiseAmount * n;
}

// ビネット (画面四隅を暗くする)
float vignette(vec2 uv) {
    vec2 centered = uv - 0.5;
    float dist = length(centered);
    float vignetteStrength = 0.8;
    float vignetteRadius = 0.7;
    return smoothstep(vignetteRadius, vignetteRadius - 0.4, dist * vignetteStrength);
}

// 画面端のフェードアウト（歪みで範囲外になった部分）
float edgeFade(vec2 uv) {
    vec2 fade = smoothstep(0.0, 0.02, uv) * smoothstep(1.0, 0.98, uv);
    return fade.x * fade.y;
}

void main() {
    // 樽型歪み適用
    float distortionStrength = 0.2;
    vec2 distortedUV = barrelDistortion(v_texcoord, distortionStrength);
    
    // 範囲外チェック
    if (distortedUV.x < 0.0 || distortedUV.x > 1.0 || 
        distortedUV.y < 0.0 || distortedUV.y > 1.0) {
        fragColor = vec4(0.0, 0.0, 0.0, 1.0);
        return;
    }
    
    // 色収差適用
    float aberrationAmount = 0.003;
    vec3 color = chromaticAberration(u_texture, distortedUV, aberrationAmount);
    
    // スキャンライン適用
    float scanlineEffect = scanline(distortedUV, u_time);
    color *= scanlineEffect;
    
    // ノイズ適用
    float noiseEffect = noise(distortedUV, u_time);
    color *= noiseEffect;
    
    // ビネット適用
    float vignetteEffect = vignette(distortedUV);
    color *= vignetteEffect;
    
    // 画面端フェード
    float edge = edgeFade(distortedUV);
    color *= edge;
    
    // CRT特有の緑がかった色合いを少し追加
    color.g *= 1.05;
    
    // コントラスト強調
    color = (color - 0.5) * 1.1 + 0.5;
    
    // 輝度を少し下げてレトロ感を出す
    color *= 0.95;
    
    fragColor = vec4(color, 1.0);
}
"""


class CRTEffect:
    """CRTエフェクトを管理するクラス"""
    
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        
        # ModernGLコンテキスト作成（スタンドアロンモード）
        self.ctx = moderngl.create_context()
        
        # シェーダープログラム作成
        self.program = self.ctx.program(
            vertex_shader=VERTEX_SHADER,
            fragment_shader=FRAGMENT_SHADER
        )
        
        # ユニフォーム設定
        self.program['u_texture'] = 0
        self.program['u_resolution'] = (float(width), float(height))
        
        # フルスクリーンクワッド用頂点データ
        # 位置 (x, y) + テクスチャ座標 (u, v)
        vertices = np.array([
            # 位置          # テクスチャ座標
            -1.0, -1.0,    0.0, 0.0,  # 左下
             1.0, -1.0,    1.0, 0.0,  # 右下
            -1.0,  1.0,    0.0, 1.0,  # 左上
             1.0,  1.0,    1.0, 1.0,  # 右上
        ], dtype='f4')
        
        # 頂点バッファ作成
        vbo = self.ctx.buffer(vertices.tobytes())
        
        # VAO作成
        self.vao = self.ctx.vertex_array(
            self.program,
            [(vbo, '2f 2f', 'in_position', 'in_texcoord')]
        )
        
        # テクスチャ作成（Pygameサーフェスからの入力用）
        self.texture = self.ctx.texture((width, height), 3)
        self.texture.filter = (moderngl.LINEAR, moderngl.LINEAR)
        
    def update_texture(self, surface: pygame.Surface):
        """PygameサーフェスをModernGLテクスチャに転送"""
        # Pygameサーフェスを上下反転（OpenGLとPygameでY軸が逆）
        flipped = pygame.transform.flip(surface, False, True)
        # RGB形式でバイトデータ取得
        data = pygame.image.tostring(flipped, 'RGB')
        self.texture.write(data)
        
    def render(self, time: float):
        """CRTエフェクトを適用して描画"""
        self.ctx.clear(0.0, 0.0, 0.0)
        
        # timeユニフォーム更新
        self.program['u_time'] = time
        
        # テクスチャをバインド
        self.texture.use(0)
        
        # フルスクリーンクワッド描画
        self.vao.render(moderngl.TRIANGLE_STRIP)
        
    def release(self):
        """リソース解放"""
        self.vao.release()
        self.texture.release()
        self.program.release()


class DemoContent:
    """デモ用のゲームコンテンツ描画クラス"""
    
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 32)
        
        # 動くオブジェクトの状態
        self.box_x = 100
        self.box_speed = 3
        self.ball_angle = 0
        
    def draw(self, surface: pygame.Surface, time: float):
        """デモコンテンツを描画"""
        # 背景（暗い青）
        surface.fill((10, 15, 30))
        
        # グリッドパターン
        grid_color = (30, 40, 60)
        for x in range(0, self.width, 50):
            pygame.draw.line(surface, grid_color, (x, 0), (x, self.height))
        for y in range(0, self.height, 50):
            pygame.draw.line(surface, grid_color, (0, y), (self.width, y))
        
        # タイトルテキスト
        title = self.font_large.render("CRT EFFECT DEMO", True, (0, 255, 200))
        title_rect = title.get_rect(center=(self.width // 2, 80))
        surface.blit(title, title_rect)
        
        # サブタイトル
        subtitle = self.font_medium.render("pygame + moderngl", True, (200, 200, 200))
        subtitle_rect = subtitle.get_rect(center=(self.width // 2, 130))
        surface.blit(subtitle, subtitle_rect)
        
        # 動く矩形
        self.box_x += self.box_speed
        if self.box_x > self.width - 100 or self.box_x < 100:
            self.box_speed *= -1
        
        box_color = (255, 100, 50)
        pygame.draw.rect(surface, box_color, (self.box_x - 50, 200, 100, 60))
        pygame.draw.rect(surface, (255, 200, 150), (self.box_x - 50, 200, 100, 60), 3)
        
        # 回転する円（複数）
        self.ball_angle += 0.02
        center_x, center_y = self.width // 2, 380
        radius = 100
        
        for i in range(6):
            angle = self.ball_angle + (i * math.pi / 3)
            bx = center_x + int(radius * math.cos(angle))
            by = center_y + int(radius * math.sin(angle))
            colors = [(255, 50, 50), (50, 255, 50), (50, 50, 255),
                      (255, 255, 50), (255, 50, 255), (50, 255, 255)]
            pygame.draw.circle(surface, colors[i], (bx, by), 20)
            pygame.draw.circle(surface, (255, 255, 255), (bx, by), 20, 2)
        
        # 中央の円
        pygame.draw.circle(surface, (100, 100, 150), (center_x, center_y), 30)
        pygame.draw.circle(surface, (200, 200, 255), (center_x, center_y), 30, 3)
        
        # 説明テキスト
        effects = [
            "Effects:",
            "- Barrel Distortion",
            "- Chromatic Aberration", 
            "- Scanlines",
            "- Noise",
            "- Vignette"
        ]
        
        y_offset = 480
        for i, text in enumerate(effects):
            color = (0, 255, 200) if i == 0 else (180, 180, 180)
            label = self.font_small.render(text, True, color)
            surface.blit(label, (50, y_offset + i * 25))
        
        # FPSとタイマー表示
        timer_text = self.font_small.render(f"Time: {time:.1f}s", True, (255, 255, 100))
        surface.blit(timer_text, (self.width - 150, 20))


def main():
    """メイン関数"""
    # Pygame初期化（OpenGL対応）
    pygame.init()
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE)
    
    # ダブルバッファとOpenGLフラグでウィンドウ作成
    screen = pygame.display.set_mode(
        (SCREEN_WIDTH, SCREEN_HEIGHT),
        pygame.OPENGL | pygame.DOUBLEBUF
    )
    pygame.display.set_caption("CRT Effect Demo - pygame + moderngl")
    
    clock = pygame.time.Clock()
    
    # オフスクリーン描画用サーフェス
    offscreen_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    
    # CRTエフェクト初期化
    crt_effect = CRTEffect(SCREEN_WIDTH, SCREEN_HEIGHT)
    
    # デモコンテンツ
    demo_content = DemoContent(SCREEN_WIDTH, SCREEN_HEIGHT)
    
    # メインループ
    running = True
    start_time = pygame.time.get_ticks()
    
    while running:
        # イベント処理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
        
        # 経過時間計算
        current_time = (pygame.time.get_ticks() - start_time) / 1000.0
        
        # オフスクリーンサーフェスにゲームコンテンツを描画
        demo_content.draw(offscreen_surface, current_time)
        
        # サーフェスをテクスチャに転送
        crt_effect.update_texture(offscreen_surface)
        
        # CRTエフェクトを適用して描画
        crt_effect.render(current_time)
        
        # ダブルバッファスワップ
        pygame.display.flip()
        
        # FPS制限
        clock.tick(FPS)
    
    # クリーンアップ
    crt_effect.release()
    pygame.quit()


if __name__ == "__main__":
    main()

