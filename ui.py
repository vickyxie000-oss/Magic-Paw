
"""
Magic Paw - 使用者介面模組 (ui.py)
負責繪製開始畫面、遊戲 HUD 以及 Game Over 結算畫面。
"""

import pygame
from settings import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    COLOR_BG,
    COLOR_BLACK,
    COLOR_WHITE,
    COLOR_GRAY,
    COLOR_LIGHT_GRAY,
    COLOR_DARK_GRAY,
    COLOR_MAGIC_BLUE,
)


class UIManager:
    """UI 渲染與介面狀態管理"""

    def __init__(self):
        # 字型設定
        font_names = [
            "microsoftjhenghei",
            "pingfangtc",
            "heiti tc",
            "segoeui",
            "arial"
        ]

        self.font_title = pygame.font.SysFont(
            font_names, 42, bold=True
        )
        self.font_subtitle = pygame.font.SysFont(
            font_names, 24, bold=True
        )
        self.font_hud = pygame.font.SysFont(
            font_names, 20, bold=True
        )
        self.font_hint = pygame.font.SysFont(
            font_names, 15
        )

    def draw_heart(self, surface, x, y, size=18, filled=True):
        """繪製愛心血量圖示"""

        r = size // 4

        left_center = (x + r, y + r)
        right_center = (x + size - r, y + r)

        if filled:
            pygame.draw.circle(
                surface, COLOR_MAGIC_BLUE, left_center, r
            )
            pygame.draw.circle(
                surface, COLOR_MAGIC_BLUE, right_center, r
            )

            points = [
                (x + 1, y + r),
                (x + size - 1, y + r),
                (x + size // 2, y + size - 1)
            ]

            pygame.draw.polygon(
                surface, COLOR_MAGIC_BLUE, points
            )

            pygame.draw.circle(
                surface,
                COLOR_WHITE,
                (x + r, y + r - 1),
                2
            )

        else:
            pygame.draw.circle(
                surface, COLOR_LIGHT_GRAY, left_center, r, 2
            )
            pygame.draw.circle(
                surface, COLOR_LIGHT_GRAY, right_center, r, 2
            )

            points = [
                (x + 1, y + r),
                (x + size - 1, y + r),
                (x + size // 2, y + size - 1)
            ]

            pygame.draw.lines(
                surface,
                COLOR_LIGHT_GRAY,
                False,
                [points[0], points[2], points[1]],
                2
            )

    def draw_start_screen(self, surface):
        """繪製遊戲開始畫面"""

        surface.fill(COLOR_BG)

        center_x = WINDOW_WIDTH // 2
        center_y = WINDOW_HEIGHT // 2

        # 遊戲標題
        title = self.font_title.render(
            "MAGIC PAW", True, COLOR_BLACK
        )
        title_rect = title.get_rect(
            center=(center_x, center_y - 130)
        )
        surface.blit(title, title_rect)

        # 副標題
        subtitle = self.font_subtitle.render(
            "Draw your magic with your hand!",
            True,
            COLOR_DARK_GRAY
        )
        subtitle_rect = subtitle.get_rect(
            center=(center_x, center_y - 80)
        )
        surface.blit(subtitle, subtitle_rect)

        # 開始提示
        hint = self.font_hud.render(
            "Press any key to start",
            True,
            COLOR_MAGIC_BLUE
        )
        hint_rect = hint.get_rect(
            center=(center_x, center_y - 25)
        )
        surface.blit(hint, hint_rect)

        # 操作說明
        controls = [
            "Draw a circle  -  Circle Magic",
            "Draw a triangle  -  Triangle Magic",
            "Draw a square  -  Square Magic",
            "Press 1 / 2 / 3  -  Keyboard Magic"
        ]

        for i, text in enumerate(controls):
            control_text = self.font_hud.render(
                text,
                True,
                COLOR_DARK_GRAY
            )

            control_rect = control_text.get_rect(
                center=(center_x, center_y + 35 + i * 35)
            )

            surface.blit(control_text, control_rect)

    def draw_hud(self, surface, hp, max_hp, score):
        """繪製遊戲中常駐介面 HUD"""

        # 頂部分隔線
        pygame.draw.line(
            surface,
            COLOR_LIGHT_GRAY,
            (30, 48),
            (WINDOW_WIDTH - 30, 48),
            1
        )

        # 血量標籤
        hp_label = self.font_hud.render(
            "HP", True, COLOR_DARK_GRAY
        )
        surface.blit(hp_label, (35, 18))

        # 愛心血量
        heart_start_x = 75
        heart_y = 20

        for i in range(max_hp):
            is_filled = i < hp

            self.draw_heart(
                surface,
                heart_start_x + i * 26,
                heart_y,
                size=18,
                filled=is_filled
            )

        # 分數
        score_text = f"SCORE : {score:04d}"

        score_surf = self.font_hud.render(
            score_text,
            True,
            COLOR_BLACK
        )

        score_rect = score_surf.get_rect(
            right=WINDOW_WIDTH - 35,
            top=18
        )

        surface.blit(score_surf, score_rect)

        # 底部操作提示
        hint_text = (
            "[ 1 ] 圓形魔法   |   "
            "[ 2 ] 三角形魔法   |   "
            "[ 3 ] 正方形魔法   |   "
            "按 [ R ] 重開"
        )

        hint_surf = self.font_hint.render(
            hint_text,
            True,
            COLOR_GRAY
        )

        hint_rect = hint_surf.get_rect(
            center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 20)
        )

        surface.blit(hint_surf, hint_rect)

    def draw_game_over(self, surface, final_score):
        """繪製 Game Over 結算畫面"""

        # 半透明白色遮罩
        overlay = pygame.Surface(
            (WINDOW_WIDTH, WINDOW_HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill((255, 255, 255, 215))
        surface.blit(overlay, (0, 0))

        center_x = WINDOW_WIDTH // 2
        center_y = WINDOW_HEIGHT // 2

        # 裝飾性邊框
        box_rect = pygame.Rect(
            center_x - 190,
            center_y - 120,
            380,
            240
        )

        pygame.draw.rect(
            surface, COLOR_WHITE, box_rect
        )

        pygame.draw.rect(
            surface, COLOR_BLACK, box_rect, 3
        )

        # 四角裝飾
        corner_size = 6

        corners = [
            (box_rect.left, box_rect.top),
            (box_rect.right - corner_size, box_rect.top),
            (box_rect.left, box_rect.bottom - corner_size),
            (box_rect.right - corner_size, box_rect.bottom - corner_size)
        ]

        for cx, cy in corners:
            pygame.draw.rect(
                surface,
                COLOR_MAGIC_BLUE,
                (cx, cy, corner_size, corner_size)
            )

        # GAME OVER 標題
        title_surf = self.font_title.render(
            "GAME OVER", True, COLOR_BLACK
        )

        title_rect = title_surf.get_rect(
            center=(center_x, center_y - 65)
        )

        surface.blit(title_surf, title_rect)

        # 最終分數
        score_surf = self.font_subtitle.render(
            f"最終得分: {final_score}",
            True,
            COLOR_DARK_GRAY
        )

        score_rect = score_surf.get_rect(
            center=(center_x, center_y - 10)
        )

        surface.blit(score_surf, score_rect)

        # 重新開始提示
        restart_surf = self.font_subtitle.render(
            "按 [ R ] 重新開始遊戲",
            True,
            COLOR_MAGIC_BLUE
        )

        restart_rect = restart_surf.get_rect(
            center=(center_x, center_y + 45)
        )

        surface.blit(restart_surf, restart_rect)

        # 離開提示
        esc_surf = self.font_hint.render(
            "按 [ ESC ] 離開遊戲",
            True,
            COLOR_GRAY
        )

        esc_rect = esc_surf.get_rect(
            center=(center_x, center_y + 85)
        )

        surface.blit(esc_surf, esc_rect)
