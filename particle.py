"""
Magic Paw - 粒子與魔法特效系統 (particle.py)
提供極簡風格的魔法火花、消散爆破與「同形狀範圍攻擊」的符文與能量光束特效。
"""

import math
import random
import pygame
from settings import (
    COLOR_MAGIC_BLUE,
    COLOR_MAGIC_LIGHT,
    COLOR_BLACK,
    COLOR_GRAY,
)


class Particle:
    """單個粒子物件"""

    def __init__(self, x, y, color=COLOR_MAGIC_BLUE, size=4, speed=3.0, lifetime=25):
        self.x = float(x)
        self.y = float(y)
        self.color = color
        self.size = size
        self.initial_size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime

        angle = random.uniform(0, 6.28318)
        v = random.uniform(0.5, speed)
        self.vx = math.cos(angle) * v
        self.vy = math.sin(angle) * v

    def update(self):
        """更新粒子位置與壽命"""
        self.x += self.vx
        self.y += self.vy
        self.lifetime -= 1

        if self.max_lifetime > 0:
            self.size = max(0.5, self.initial_size * (self.lifetime / self.max_lifetime))

    def is_alive(self):
        return self.lifetime > 0

    def draw(self, surface):
        """繪製粒子"""
        if self.size > 0:
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.size))


class ShapeSpellEffect:
    """同形狀範圍魔法視覺特效（魔杖擴散符文 + 連接至目標敵人的能量光束與目標符文）"""

    def __init__(self, origin, target_positions, shape_type, lifetime=14):
        self.origin = origin
        self.target_positions = target_positions
        self.shape_type = shape_type
        self.lifetime = lifetime
        self.max_lifetime = lifetime

    def update(self):
        self.lifetime -= 1

    def is_alive(self):
        return self.lifetime > 0

    def _draw_shape_rune(self, surface, center, size, alpha):
        """在指定座標繪製與法術相符的極簡幾何光暈符文"""
        cx, cy = center
        s_dim = int(size * 2 + 16)
        s = pygame.Surface((s_dim, s_dim), pygame.SRCALPHA)
        scx = s_dim // 2
        scy = s_dim // 2

        c_blue = (*COLOR_MAGIC_BLUE, alpha)
        c_light = (*COLOR_MAGIC_LIGHT, min(255, int(alpha * 1.2)))

        if self.shape_type == "circle":
            pygame.draw.circle(s, c_light, (scx, scy), int(size + 4), 3)
            pygame.draw.circle(s, c_blue, (scx, scy), int(size), 2)
        elif self.shape_type == "triangle":
            pts_out = [(scx, scy - size - 4), (scx - size - 4, scy + size + 2), (scx + size + 4, scy + size + 2)]
            pts_in = [(scx, scy - size), (scx - size, scy + size), (scx + size, scy + size)]
            pygame.draw.polygon(s, c_light, pts_out, 3)
            pygame.draw.polygon(s, c_blue, pts_in, 2)
        elif self.shape_type == "square":
            sq_out = pygame.Rect(scx - size - 3, scy - size - 3, (size + 3) * 2, (size + 3) * 2)
            sq_in = pygame.Rect(scx - size, scy - size, size * 2, size * 2)
            pygame.draw.rect(s, c_light, sq_out, 3)
            pygame.draw.rect(s, c_blue, sq_in, 2)

        rect = s.get_rect(center=(cx, cy))
        surface.blit(s, rect)

    def draw(self, surface):
        if self.lifetime <= 0:
            return

        progress = (self.max_lifetime - self.lifetime) / self.max_lifetime
        alpha = int(255 * (self.lifetime / self.max_lifetime))

        # 1. 魔杖尖端擴散的幾何魔法陣符文
        wand_rune_size = 20 + int(progress * 28)
        self._draw_shape_rune(surface, self.origin, wand_rune_size, alpha)

        # 2. 從魔杖射向所有目標敵人的瞬發魔法能量光束與目標符文
        for tx, ty in self.target_positions:
            beam_surf = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            pygame.draw.line(beam_surf, (*COLOR_MAGIC_LIGHT, int(alpha * 0.9)), self.origin, (tx, ty), 4)
            pygame.draw.line(beam_surf, (*COLOR_MAGIC_BLUE, alpha), self.origin, (tx, ty), 2)
            surface.blit(beam_surf, (0, 0))

            # 目標處幾何消散光環
            target_rune_size = 24 + int(progress * 16)
            self._draw_shape_rune(surface, (tx, ty), target_rune_size, alpha)


class ParticleSystem:
    """粒子與魔法視覺特效管理器"""

    def __init__(self):
        self.particles = []
        self.spell_effects = []

    def add_shape_spell(self, origin, target_positions, shape_type):
        """觸發同形狀範圍魔法的符文與能量光束效果"""
        effect = ShapeSpellEffect(origin, target_positions, shape_type)
        self.spell_effects.append(effect)

    def add_burst(self, x, y, count=16, color=COLOR_MAGIC_BLUE):
        """敵人被擊中時的魔法消散爆破特效"""
        for _ in range(count):
            chosen_color = random.choice([color, COLOR_MAGIC_LIGHT, COLOR_BLACK])
            size = random.uniform(2, 5)
            speed = random.uniform(2.0, 5.5)
            lifetime = random.randint(18, 32)
            self.particles.append(Particle(x, y, chosen_color, size, speed, lifetime))

    def add_trail(self, x, y, color=COLOR_MAGIC_LIGHT):
        """魔法彈飛行時的柔和拖尾"""
        size = random.uniform(2, 3.5)
        self.particles.append(Particle(x, y, color, size, speed=0.8, lifetime=12))

    def add_hit_effect(self, x, y):
        """受傷時的極簡灰色散開特效"""
        for _ in range(10):
            size = random.uniform(2, 4)
            speed = random.uniform(1.5, 3.5)
            self.particles.append(Particle(x, y, COLOR_GRAY, size, speed, lifetime=20))

    def update(self):
        """更新所有粒子與範圍魔法特效"""
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.is_alive()]

        for effect in self.spell_effects:
            effect.update()
        self.spell_effects = [e for e in self.spell_effects if e.is_alive()]

    def draw(self, surface):
        """繪製範圍魔法特效與粒子"""
        for effect in self.spell_effects:
            effect.draw(surface)
        for p in self.particles:
            p.draw(surface)

    def clear(self):
        """清空所有特效"""
        self.particles.clear()
        self.spell_effects.clear()
