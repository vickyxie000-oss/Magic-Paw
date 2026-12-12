"""
Magic Paw - 玩家角色模組 (player.py)
主角黑貓巫師（外部圖片 cat.jpg）：
- 等比例放大約 1.3 倍（目標尺寸約 142 × 130 px）
- 固定於畫面左側偏下位置，不再接受上下移動鍵盤輸入
- 智慧去除外部白底，保留帽子、藍眼睛與內部純白領結
- 魔法彈精準由放大後的魔杖尖端發射
- 完整保留生命值、受傷判定、無敵閃爍與 Game Over 機制
"""

import collections
import os
import pygame
from settings import (
    PLAYER_START_X,
    PLAYER_START_Y,
    PLAYER_MAX_HP,
    PLAYER_SHOOT_COOLDOWN,
    PLAYER_INVINCIBLE_TIME,
)
from projectile import MagicProjectile


class Player(pygame.sprite.Sprite):
    """黑貓巫師主角類別（尺寸約 142 × 130 px，固定於左側偏下位置）"""

    def __init__(self, x=PLAYER_START_X, y=PLAYER_START_Y):
        super().__init__()

        # 1. 載入並放大圖片至約 142 × 130 px
        self.base_image = self._load_and_scale_image()
        self.transparent_image = pygame.Surface(self.base_image.get_size(), pygame.SRCALPHA)
        self.image = self.base_image

        # 2. 固定於左側偏下指定座標
        self.fixed_x = int(x)
        self.fixed_y = int(y)
        self.rect = self.image.get_rect(center=(self.fixed_x, self.fixed_y))

        # 3. 數值設定
        self.max_hp = PLAYER_MAX_HP
        self.hp = self.max_hp

        # 4. 狀態控制
        self.last_shot_time = 0
        self.invincible_until = 0
        self.anim_tick = 0

    def _load_and_scale_image(self):
        """載入 cat.jpg 圖片，等比例放大至約 142 × 130 px 並智慧去背"""
        image_path = os.path.join("assets", "images", "cat.jpg")

        if not os.path.exists(image_path):
            base_dir = os.path.dirname(os.path.abspath(__file__))
            candidate = os.path.join(base_dir, "assets", "images", "cat.jpg")
            if os.path.exists(candidate):
                image_path = candidate
            else:
                win_candidate = os.path.join(base_dir, "assets", "images", "cat.jpg.jpg")
                if os.path.exists(win_candidate):
                    image_path = win_candidate
                else:
                    raise FileNotFoundError(
                        f"\n[Magic Paw 錯誤] 無法找到主角圖片：'{image_path}'。\n"
                        f"請確認檔案是否存在於 assets/images/cat.jpg！"
                    )

        try:
            raw_image = pygame.image.load(image_path)
        except pygame.error as e:
            raise RuntimeError(
                f"\n[Magic Paw 錯誤] 載入主角圖片失敗（檔案損毀或格式不支援）：'{image_path}'。\n"
                f"詳細原因：{e}"
            )

        # 等比例放大約 1.3 倍（原高 100px -> 目標高 130px，寬度依原比例約 142px）
        target_height = 130
        orig_width, orig_height = raw_image.get_size()
        aspect_ratio = orig_width / orig_height
        target_width = int(target_height * aspect_ratio)

        scaled_image = pygame.transform.smoothscale(
            raw_image, (target_width, target_height)
        ).convert_alpha()

        # 廣度優先搜尋 (BFS) 洪水填充法：僅將圖像外部的白色背景轉為透明，
        # 完整保留角色內部的白色領結與帽扣
        sw, sh = scaled_image.get_size()
        queue = collections.deque([(0, 0), (sw - 1, 0), (0, sh - 1), (sw - 1, sh - 1)])
        visited = set(queue)

        while queue:
            px, py = queue.popleft()
            color = scaled_image.get_at((px, py))
            if color[0] >= 235 and color[1] >= 235 and color[2] >= 235:
                scaled_image.set_at((px, py), (0, 0, 0, 0))
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nx, ny = px + dx, py + dy
                    if 0 <= nx < sw and 0 <= ny < sh and (nx, ny) not in visited:
                        visited.add((nx, ny))
                        queue.append((nx, ny))

        return scaled_image

    def handle_input(self, keys):
        """貓咪固定於左側偏下位置，不再接受上下移動鍵盤輸入"""
        # 保持固定位置
        self.rect.center = (self.fixed_x, self.fixed_y)

    def shoot(self, current_time):
        """從魔杖尖端發射藍色魔法彈（配合新尺寸精準對齊魔杖位置）"""
        if current_time - self.last_shot_time >= PLAYER_SHOOT_COOLDOWN:
            self.last_shot_time = current_time
            # 配合 142 × 130 px 尺寸，魔杖尖端位於圖片右緣略上方
            spawn_x = self.rect.right - 4
            spawn_y = self.rect.centery + 1
            return MagicProjectile(spawn_x, spawn_y)
        return None

    def take_damage(self, current_time):
        """受到傷害，扣除 HP 並進入短暫無敵狀態"""
        if current_time >= self.invincible_until:
            self.hp -= 1
            self.invincible_until = current_time + PLAYER_INVINCIBLE_TIME
            return True
        return False

    def is_invincible(self, current_time):
        return current_time < self.invincible_until

    def is_alive(self):
        return self.hp > 0

    def reset(self):
        """重置玩家狀態（重新開始時調用）"""
        self.rect.center = (self.fixed_x, self.fixed_y)
        self.hp = self.max_hp
        self.last_shot_time = 0
        self.invincible_until = 0
        self.anim_tick = 0
        self.image = self.base_image

    def update(self, current_time):
        """更新受傷無敵閃爍效果"""
        self.anim_tick += 1

        if self.is_invincible(current_time):
            if (self.anim_tick // 4) % 2 == 0:
                self.image = self.transparent_image
            else:
                self.image = self.base_image
        else:
            self.image = self.base_image
