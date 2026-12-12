"""
Magic Paw - 魔法彈模組 (projectile.py)
主角施放的藍色魔法彈，具有極簡發光外觀與飛行邏輯。
"""

import pygame
from settings import (
    WINDOW_WIDTH,
    PROJECTILE_SPEED,
    PROJECTILE_RADIUS,
    COLOR_MAGIC_BLUE,
    COLOR_MAGIC_LIGHT,
    COLOR_MAGIC_DARK,
    COLOR_WHITE,
)


class MagicProjectile(pygame.sprite.Sprite):
    """藍色魔法彈類別"""

    def __init__(self, x, y):
        super().__init__()
        self.radius = PROJECTILE_RADIUS
        self.width = self.radius * 2 + 10
        self.height = self.radius * 2 + 10

        # 建立具備透明度的 Surface
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(int(x), int(y)))
        self.speed = PROJECTILE_SPEED
        self.animation_tick = 0

        self._render_projectile()

    def _render_projectile(self):
        """繪製極簡發光魔法彈"""
        self.image.fill((0, 0, 0, 0))
        cx, cy = self.width // 2, self.height // 2

        # 外層半透明光暈
        glow_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (*COLOR_MAGIC_LIGHT, 90), (cx, cy), self.radius + 4)
        self.image.blit(glow_surf, (0, 0))

        # 中層深藍邊界 (加強極簡線條感)
        pygame.draw.circle(self.image, COLOR_MAGIC_DARK, (cx, cy), self.radius + 1)

        # 核心亮藍色
        pygame.draw.circle(self.image, COLOR_MAGIC_BLUE, (cx, cy), self.radius)

        # 中心白色閃爍高光
        pygame.draw.circle(self.image, COLOR_WHITE, (cx - 2, cy - 2), max(2, self.radius // 3))

    def update(self, particle_system=None):
        """移動魔法彈，超出畫面即自我銷毀"""
        self.rect.x += self.speed
        self.animation_tick += 1

        # 每 2 幀產生微小拖尾粒子
        if particle_system and self.animation_tick % 2 == 0:
            particle_system.add_trail(self.rect.centerx - 4, self.rect.centery)

        if self.rect.left > WINDOW_WIDTH:
            self.kill()
