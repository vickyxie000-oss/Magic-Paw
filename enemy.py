"""
Magic Paw - 敵人模組 (enemy.py)
極簡黑白幾何形狀敵人（圓形、三角形、正方形）：
- 尺寸維持 52px（放大 1.35 倍的飽滿視覺感）
- 眼睛尺寸與位置等比例精確調整，保留調皮小邪惡眼神
- 保持自然平緩的上下漂浮動畫
- 水平移動速度支援 settings.py 集中調校（為手勢操作放緩速度）
- EnemySpawner 支援生成間隔與場上敵人最大數量上限限制
"""

import math
import random
import pygame
from settings import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    ENEMY_BASE_SPEED,
    ENEMY_SPEED_VARIATION,
    ENEMY_SPAWN_INTERVAL,
    ENEMY_MAX_COUNT,
    ENEMY_SHAPES,
    COLOR_BLACK,
    COLOR_WHITE,
)


class GeometricEnemy(pygame.sprite.Sprite):
    """幾何形狀敵人基底類別（具備空中自然上下漂浮與放緩的移動速度）"""

    def __init__(self, x=None, y=None, shape_type=None):
        super().__init__()
        self.shape_type = shape_type or random.choice(ENEMY_SHAPES)

        # 尺寸維持 52
        self.size = 52
        self.width = self.size
        self.height = self.size

        # 生成位置（邊界為 80 ~ WINDOW_HEIGHT - 90）
        spawn_x = x if x is not None else WINDOW_WIDTH + 40
        spawn_y = y if y is not None else random.randint(80, WINDOW_HEIGHT - 90)

        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(spawn_x, spawn_y))

        # 精確浮點數座標
        self.pos_x = float(spawn_x)
        self.base_y = float(spawn_y)

        # 空中自然上下漂浮參數（溫和幅度約 4.0~5.0px）
        self.float_phase = random.uniform(0, 6.28)
        self.float_speed = random.uniform(0.06, 0.08)
        self.float_amplitude = random.uniform(4.0, 5.0)

        # 隨機速度（自 settings.py 集中讀取放緩後的數值）
        self.speed = ENEMY_BASE_SPEED + random.uniform(0, ENEMY_SPEED_VARIATION)
        self.anim_tick = 0

        self._render_shape()

    def _draw_semicircle_eye(self, cx, cy, w, h, tilt_deg):
        """繪製單顆極簡半圓形眼睛（保留小邪惡調皮感）"""
        eye_surf = pygame.Surface((int(w * 2.5), int(h * 2.5)), pygame.SRCALPHA)
        ecx = eye_surf.get_width() // 2
        ecy = eye_surf.get_height() // 2

        # 繪製半圓形白色眼白
        pts = []
        for a in range(0, 181, 15):
            rad = math.radians(a)
            pts.append((ecx + (w / 2) * math.cos(rad), ecy + h * math.sin(rad)))
        pts.append((ecx, ecy))
        pygame.draw.polygon(eye_surf, COLOR_WHITE, pts)

        # 黑色眼珠（朝向左側瞪視主角）
        pupil_x = int(ecx - w * 0.16)
        pupil_y = int(ecy + h * 0.38)
        pupil_r = max(2, int(w * 0.22))
        pygame.draw.circle(eye_surf, COLOR_BLACK, (pupil_x, pupil_y), pupil_r)

        # 旋轉並貼合至本體 Surface
        rotated = pygame.transform.rotate(eye_surf, tilt_deg)
        rect = rotated.get_rect(center=(cx, cy))
        self.image.blit(rotated, rect)

    def _render_shape(self):
        """依據幾何類型繪製純黑身軀與對稱半圓形眼睛"""
        self.image.fill((0, 0, 0, 0))
        cx, cy = self.width // 2, self.height // 2
        r = self.size // 2 - 2

        eye_w = 11.0
        eye_h = 7.5

        if self.shape_type == "circle":
            # 1. 圓形：純黑圓形本體 + 中上方對稱眼神
            pygame.draw.circle(self.image, COLOR_BLACK, (cx, cy), r)
            self._draw_semicircle_eye(cx - 8, cy - 3, eye_w, eye_h, -18)
            self._draw_semicircle_eye(cx + 8, cy - 3, eye_w, eye_h, 18)

        elif self.shape_type == "triangle":
            # 2. 三角形：純黑正三角形 + 下半部寬部對稱眼神
            pts = [
                (cx, cy - r),
                (cx - r, cy + r - 2),
                (cx + r, cy + r - 2)
            ]
            pygame.draw.polygon(self.image, COLOR_BLACK, pts)
            self._draw_semicircle_eye(cx - 8, cy + 7, 10.0, 7.0, -18)
            self._draw_semicircle_eye(cx + 8, cy + 7, 10.0, 7.0, 18)

        elif self.shape_type == "square":
            # 3. 正方形：純黑正方形 + 中上方對稱眼神
            sq_rect = pygame.Rect(cx - r + 1, cy - r + 1, (r - 1) * 2, (r - 1) * 2)
            pygame.draw.rect(self.image, COLOR_BLACK, sq_rect)
            self._draw_semicircle_eye(cx - 8, cy - 3, eye_w, eye_h, -18)
            self._draw_semicircle_eye(cx + 8, cy - 3, eye_w, eye_h, 18)

    def update(self):
        """往左平移並伴隨空中自然上下漂浮，超出畫面左側時自我銷毀"""
        self.pos_x -= self.speed
        self.anim_tick += 1

        # 正弦波上下微幅漂浮
        bobbing = math.sin(self.anim_tick * self.float_speed + self.float_phase) * self.float_amplitude

        # 更新碰撞邊界與繪製位置（身軀與眼睛一體同動）
        self.rect.centerx = int(self.pos_x)
        self.rect.centery = int(self.base_y + bobbing)

        # 若完全移出畫面左側，自我移除
        if self.rect.right < -20:
            self.kill()

    def has_escaped(self):
        """檢查是否已穿過左側防線（用於玩家受傷判定）"""
        return self.rect.right < 0


class EnemySpawner:
    """敵人群管理與定時生成器（支援時間間隔與場上敵人數量上限）"""

    def __init__(self, interval_ms=ENEMY_SPAWN_INTERVAL, max_count=ENEMY_MAX_COUNT):
        self.interval_ms = interval_ms
        self.max_count = max_count
        self.last_spawn_time = 0

    def update(self, current_time, enemy_group):
        """依據時間間隔與數量上限自動生成敵人"""
        # 當前場上敵人數量若已達到上限，暫緩生成，避免畫面擁擠
        if len(enemy_group) >= self.max_count:
            return None

        if current_time - self.last_spawn_time >= self.interval_ms:
            self.last_spawn_time = current_time
            enemy = GeometricEnemy()
            enemy_group.add(enemy)
            return enemy
        return None

    def reset(self):
        """重置生成計時"""
        self.last_spawn_time = 0
