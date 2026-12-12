"""
Magic Paw - 背景模組 (background.py)
極簡黑白星空夜景背景：
- 以淡灰/米白色為夜空主底色，避免全黑影響黑貓與黑幾何怪獸的視覺焦點
- 遠方極簡魔法城堡剪影
- 弦月與極簡四角星星
- 少量魔法藍色微光點綴（城堡尖塔與夜空中）
- 預渲染至 Surface，高效且完全不影響遊戲物件移動與碰撞
"""

import pygame
from settings import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    COLOR_BG,
    COLOR_MAGIC_BLUE,
)


class Background:
    """極簡星空夜景背景管理器"""

    def __init__(self):
        self.surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        self._render_background()

    def _render_background(self):
        """繪製一次性靜態背景裝飾"""
        self.surface.fill(COLOR_BG)

        # 顏色配置（柔和極簡淡灰階層）
        color_hill = (235, 236, 240)
        color_castle = (215, 218, 225)
        color_moon = (220, 224, 232)
        color_star = (185, 190, 200)

        # 1. 遠方平緩起伏的山丘剪影
        pygame.draw.ellipse(self.surface, color_hill, (-100, 380, 700, 300))
        pygame.draw.ellipse(self.surface, color_hill, (400, 410, 750, 300))

        # 2. 遠方極簡魔法城堡剪影
        cb_x = 560
        cb_y = 390

        # 城牆基底
        pygame.draw.rect(self.surface, color_castle, (cb_x - 50, cb_y - 30, 240, 50))

        # 左側副塔與錐形尖頂
        pygame.draw.rect(self.surface, color_castle, (cb_x, cb_y - 70, 36, 90))
        pygame.draw.polygon(self.surface, color_castle, [
            (cb_x - 3, cb_y - 70), (cb_x + 39, cb_y - 70), (cb_x + 18, cb_y - 120)
        ])

        # 中央主塔樓與高聳尖頂
        pygame.draw.rect(self.surface, color_castle, (cb_x + 44, cb_y - 100, 55, 120))
        pygame.draw.polygon(self.surface, color_castle, [
            (cb_x + 40, cb_y - 100), (cb_x + 103, cb_y - 100), (cb_x + 71, cb_y - 165)
        ])

        # 右側副塔與尖頂
        pygame.draw.rect(self.surface, color_castle, (cb_x + 107, cb_y - 60, 32, 80))
        pygame.draw.polygon(self.surface, color_castle, [
            (cb_x + 104, cb_y - 60), (cb_x + 142, cb_y - 60), (cb_x + 123, cb_y - 105)
        ])

        # 拱門與拱窗（以背景底色鏤空）
        pygame.draw.rect(
            self.surface, COLOR_BG, (cb_x + 63, cb_y - 15, 16, 25),
            border_top_left_radius=8, border_top_right_radius=8
        )
        pygame.draw.rect(
            self.surface, COLOR_BG, (cb_x + 13, cb_y - 45, 10, 15),
            border_top_left_radius=5, border_top_right_radius=5
        )
        pygame.draw.rect(
            self.surface, COLOR_BG, (cb_x + 118, cb_y - 40, 10, 15),
            border_top_left_radius=5, border_top_right_radius=5
        )

        # 3. 弦月 (右上角)
        mx, my = 780, 85
        pygame.draw.circle(self.surface, color_moon, (mx, my), 28)
        pygame.draw.circle(self.surface, COLOR_BG, (mx + 11, my - 6), 24)

        # 4. 極簡四角星
        stars = [
            (120, 80), (220, 130), (320, 70), (450, 110), (580, 75),
            (700, 120), (880, 60), (160, 190), (280, 230), (840, 180),
            (70, 140), (390, 180), (520, 210), (670, 90), (910, 140)
        ]
        for sx, sy in stars:
            pygame.draw.line(self.surface, color_star, (sx - 3, sy), (sx + 3, sy), 1)
            pygame.draw.line(self.surface, color_star, (sx, sy - 3), (sx, sy + 3), 1)
            pygame.draw.circle(self.surface, color_star, (sx, sy), 1)

        # 5. 少量藍色魔法光點點綴（在城堡尖端與夜空中）
        magic_dots = [
            (cb_x + 71, cb_y - 170), (cb_x + 18, cb_y - 124), (cb_x + 123, cb_y - 109),
            (310, 160), (620, 150), (760, 200), (200, 95)
        ]
        for mdx, mdy in magic_dots:
            pygame.draw.circle(self.surface, (190, 230, 255), (mdx, mdy), 3)
            pygame.draw.circle(self.surface, COLOR_MAGIC_BLUE, (mdx, mdy), 1.5)

    def draw(self, screen):
        """將預繪製的背景快速繪製至螢幕"""
        screen.blit(self.surface, (0, 0))
