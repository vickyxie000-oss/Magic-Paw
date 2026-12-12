"""
Magic Paw - 遊戲主程式 (main.py)
極簡黑白風格 2D 魔法射擊遊戲原型。

操作方式：
- [ 1 ] 鍵 (或九宮格 1) : 施放「圓形」範圍魔法，消滅所有圓形敵人
- [ 2 ] 鍵 (或九宮格 2) : 施放「三角形」範圍魔法，消滅所有三角形敵人
- [ 3 ] 鍵 (或九宮格 3) : 施放「正方形」範圍魔法，消滅所有正方形敵人
- [ 空白鍵 SPACE ]       : 施放魔杖直線魔法彈（保留單體射擊）
- [ R ]                 : 遊戲結束後重新開始
- [ ESC ]               : 退出遊戲
"""

import sys
import pygame

from settings import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    FPS,
    TITLE,
    SCORE_PER_ENEMY,
)
from background import Background
from player import Player
from enemy import EnemySpawner
from particle import ParticleSystem
from ui import UIManager
from hand_controller import HandController


class MagicPawGame:
    """遊戲主控制器"""

    STATE_START = "START"
    STATE_PLAYING = "PLAYING"
    STATE_GAME_OVER = "GAME_OVER"

    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)

        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))

        # 核心防護：關閉 SDL2 預設開啟的文字輸入攔截，
        # 徹底避免 Windows 中文輸入法（微軟注音/倉頡等）攔截 1、2、3、SPACE 與 ESC 等按鍵
        if hasattr(pygame.key, "stop_text_input"):
            pygame.key.stop_text_input()

        self.clock = pygame.time.Clock()
        self.is_running = True

        # 核心系統
        self.background = Background()
        self.ui = UIManager()
        self.particles = ParticleSystem()
        self.spawner = EnemySpawner()
        self.hand_controller = HandController()

        # 精靈群組
        self.projectiles = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.player = Player()

        # 遊戲狀態
        self.state = self.STATE_START
        self.score = 0

    def reset_game(self):
        """重新開始遊戲，恢復初始狀態"""
        self.score = 0
        self.state = self.STATE_PLAYING

        self.projectiles.empty()
        self.enemies.empty()
        self.particles.clear()
        self.spawner.reset()
        self.player.reset()

    def cast_shape_spell(self, shape_type):
        """
        同形狀範圍魔法攻擊：
        - 檢查畫面上所有與目標形狀相同的敵人
        - 若無相同形狀敵人，則不發動攻擊、不扣除生命值
        - 若有目標，發動魔法攻擊視覺效果（符文光暈與光束），消滅所有相同形狀敵人並增加分數
        """
        matching_enemies = [e for e in self.enemies if e.shape_type == shape_type]

        # 畫面上沒有相同形狀敵人，不發動攻擊，不扣生命值
        if not matching_enemies:
            return False

        # 魔杖尖端起點與目標敵人中心點清單
        wand_pos = (self.player.rect.right - 4, self.player.rect.centery + 1)
        target_positions = [(e.rect.centerx, e.rect.centery) for e in matching_enemies]

        # 觸發同形狀範圍魔法視覺特效（符文、能量光束）
        self.particles.add_shape_spell(wand_pos, target_positions, shape_type)

        # 逐一消除所有目標敵人，生成消散爆破粒子，並增加分數
        for enemy in matching_enemies:
            self.particles.add_burst(enemy.rect.centerx, enemy.rect.centery)
            enemy.kill()
            self.score += SCORE_PER_ENEMY

        return True

    def handle_events(self):
        """事件處理（多層次相容按鍵鍵值、硬體掃描碼與字元輸入，確保所有環境鍵盤皆精準觸發）"""
        current_time = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.is_running = False

            elif event.type == pygame.KEYDOWN:
                # 任何狀態下按 ESC 退出（同時支援 key 與 scancode）
                if event.key == pygame.K_ESCAPE or getattr(event, "scancode", None) == pygame.KSCAN_ESCAPE:
                    self.is_running = False
                
                # 開始畫面：按任意鍵進入遊戲（ESC 除外）
                if self.state == self.STATE_START:
                    if event.key != pygame.K_ESCAPE and getattr(event, "scancode", None) != pygame.KSCAN_ESCAPE:
                        self.state = self.STATE_PLAYING
                    continue

                # 遊戲進行中：處理手勢模擬按鍵 (1/2/3) 與空白鍵攻擊
                if self.state == self.STATE_PLAYING:
                    # 1 鍵：模擬畫圓 -> 消滅所有圓形敵人（支援數字鍵、九宮格、硬體掃描碼與注音鍵）
                    if (
                        event.key in (pygame.K_1, pygame.K_KP1)
                        or getattr(event, "scancode", None) in (
                            pygame.KSCAN_1,
                            getattr(pygame, "KSCAN_KP1", 89),
                            getattr(pygame, "KSCAN_KP_1", 89),
                        )
                        or getattr(event, "unicode", "") in ("1", "ㄅ")
                    ):
                        self.cast_shape_spell("circle")

                    # 2 鍵：模擬畫三角形 -> 消滅所有三角形敵人
                    elif (
                        event.key in (pygame.K_2, pygame.K_KP2)
                        or getattr(event, "scancode", None) in (
                            pygame.KSCAN_2,
                            getattr(pygame, "KSCAN_KP2", 90),
                            getattr(pygame, "KSCAN_KP_2", 90),
                        )
                        or getattr(event, "unicode", "") in ("2", "ㄉ")
                    ):
                        self.cast_shape_spell("triangle")

                    # 3 鍵：模擬畫正方形 -> 消滅所有正方形敵人
                    elif (
                        event.key in (pygame.K_3, pygame.K_KP3)
                        or getattr(event, "scancode", None) in (
                            pygame.KSCAN_3,
                            getattr(pygame, "KSCAN_KP3", 91),
                            getattr(pygame, "KSCAN_KP_3", 91),
                        )
                        or getattr(event, "unicode", "") in ("3", "ˇ")
                    ):
                        self.cast_shape_spell("square")

                    # 空白鍵：保留魔杖單體直線射擊
                    elif (
                        event.key == pygame.K_SPACE
                        or getattr(event, "scancode", None) == pygame.KSCAN_SPACE
                        or getattr(event, "unicode", "") == " "
                    ):
                        projectile = self.player.shoot(current_time)
                        if projectile:
                            self.projectiles.add(projectile)
                            self.particles.add_trail(
                                projectile.rect.left, projectile.rect.centery
                            )

                # Game Over 狀態下：按 R 重新開始
                elif self.state == self.STATE_GAME_OVER:
                    if (
                        event.key == pygame.K_r
                        or getattr(event, "scancode", None) == pygame.KSCAN_R
                        or getattr(event, "unicode", "").lower() in ("r", "ㄖ")
                    ):
                        self.reset_game()

            # 額外支援 TEXTINPUT 事件作為後備防線（防止極少數系統將數字轉由文字事件派發）
            elif event.type == pygame.TEXTINPUT:
                if self.state == self.STATE_PLAYING:
                    if event.text in ("1", "ㄅ"):
                        self.cast_shape_spell("circle")
                    elif event.text in ("2", "ㄉ"):
                        self.cast_shape_spell("triangle")
                    elif event.text in ("3", "ˇ"):
                        self.cast_shape_spell("square")
                    elif event.text == " ":
                        projectile = self.player.shoot(current_time)
                        if projectile:
                            self.projectiles.add(projectile)
                            self.particles.add_trail(
                                projectile.rect.left, projectile.rect.centery
                            )
                elif self.state == self.STATE_GAME_OVER:
                    if event.text.lower() in ("r", "ㄖ"):
                        self.reset_game()

    def update(self):
        """遊戲邏輯更新"""
        current_time = pygame.time.get_ticks()

        # 粒子與魔法特效在任何狀態下都平滑過渡更新
        self.particles.update()

        if self.state != self.STATE_PLAYING:
            return

        # 讀取手勢辨識結果
        shape = self.hand_controller.update()

        # 根據辨識結果施放對應魔法
        if shape == "CIRCLE":
            self.cast_shape_spell("circle")
        elif shape == "TRIANGLE":
            self.cast_shape_spell("triangle")
        elif shape == "SQUARE":
            self.cast_shape_spell("square")

        # 1. 玩家狀態更新
        self.player.update(current_time)

        # 2. 定時生成幾何敵人（上限 4 隻，寬鬆節奏）
        self.spawner.update(current_time, self.enemies)

        # 3. 更新所有魔法彈與敵人
        self.projectiles.update(self.particles)
        self.enemies.update()

        # 4. 碰撞判定：單體魔法彈 vs 幾何形狀敵人
        hits = pygame.sprite.groupcollide(self.enemies, self.projectiles, True, True)
        for enemy in hits:
            self.particles.add_burst(enemy.rect.centerx, enemy.rect.centery)
            self.score += SCORE_PER_ENEMY

        # 5. 碰撞判定：敵人撞擊黑貓玩家
        enemy_player_hits = pygame.sprite.spritecollide(self.player, self.enemies, True)
        if enemy_player_hits:
            took_damage = self.player.take_damage(current_time)
            if took_damage:
                self.particles.add_hit_effect(
                    self.player.rect.centerx, self.player.rect.centery
                )
                if not self.player.is_alive():
                    self.state = self.STATE_GAME_OVER

        # 6. 判定：敵人穿過左側防線
        for enemy in list(self.enemies):
            if enemy.has_escaped():
                took_damage = self.player.take_damage(current_time)
                if took_damage:
                    self.particles.add_hit_effect(30, enemy.rect.centery)
                    if not self.player.is_alive():
                        self.state = self.STATE_GAME_OVER
                enemy.kill()

    def draw(self):
        """畫面繪製"""
        # 極簡星空夜景背景（遠方城堡、月亮、四角星與魔法光點）
        self.background.draw(self.screen)

        # 繪製粒子與同形狀範圍魔法視覺特效
        self.particles.draw(self.screen)

        # 繪製單體魔法彈
        self.projectiles.draw(self.screen)

        # 繪製幾何敵人
        self.enemies.draw(self.screen)

        # 繪製玩家黑貓
        if self.state == self.STATE_PLAYING or self.player.is_alive():
            self.screen.blit(self.player.image, self.player.rect)

        # 根據遊戲狀態繪製介面
        if self.state == self.STATE_START:
            self.ui.draw_start_screen(self.screen)

        else:
            # 繪製常駐 HUD 介面
            self.ui.draw_hud(
                self.screen,
                self.player.hp,
                self.player.max_hp,
                self.score
            )

            # 若遊戲結束，繪製結算畫面
            if self.state == self.STATE_GAME_OVER:
                self.ui.draw_game_over(self.screen, self.score)

        pygame.display.flip()

    def run(self):
        """遊戲主迴圈"""
        if not self.hand_controller.start_camera():
            print("攝影機開啟失敗！")

        while self.is_running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        self.hand_controller.stop_camera()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = MagicPawGame()
    game.run()
