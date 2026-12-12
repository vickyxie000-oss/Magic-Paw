"""
Magic Paw - 遊戲設定檔 (settings.py)
存放遊戲的所有全域設定、視窗大小、色彩與平衡數值。
"""

# 視窗設定
WINDOW_WIDTH = 960
WINDOW_HEIGHT = 540
FPS = 60
TITLE = "Magic Paw - 魔法貓咪原型"

# 極簡黑白風格色彩 + 藍色魔法特效
COLOR_BG = (242, 242, 246)            # 極簡星空夜景基底（淡灰/米白，非全黑）
COLOR_BLACK = (25, 25, 25)            # 角色與敵人的極簡黑
COLOR_WHITE = (255, 255, 255)         # 純白（領結、反光）
COLOR_LIGHT_GRAY = (225, 225, 230)    # 裝飾用淺灰
COLOR_GRAY = (150, 150, 160)          # 介面文字灰
COLOR_DARK_GRAY = (60, 60, 60)        # 陰影/邊框深灰

# 魔法藍色系
COLOR_MAGIC_BLUE = (0, 162, 255)      # 魔法主色 (電光藍)
COLOR_MAGIC_LIGHT = (180, 230, 255)   # 魔法高光 (淡冰藍)
COLOR_MAGIC_DARK = (0, 100, 220)      # 魔法深邊

# 玩家設定（貓咪固定在畫面左側偏下，為未來手勢魔法施放預留空間）
PLAYER_START_X = 120                  # 左側固定位置 X
PLAYER_START_Y = 410                  # 偏下固定位置 Y
PLAYER_MAX_HP = 3
PLAYER_SHOOT_COOLDOWN = 280           # 射擊冷卻時間（毫秒）
PLAYER_INVINCIBLE_TIME = 1000         # 受傷無敵時間（毫秒）

# 魔法彈設定
PROJECTILE_SPEED = 12
PROJECTILE_RADIUS = 7

# 敵人設定（寬鬆節奏）
ENEMY_BASE_SPEED = 1.6                # 基礎水平移動速度
ENEMY_SPEED_VARIATION = 0.8           # 隨機速度浮動
ENEMY_SPAWN_INTERVAL = 2800           # 敵人生成間隔毫秒
ENEMY_MAX_COUNT = 4                   # 畫面上同時存在的敵人數量上限
ENEMY_SHAPES = ["circle", "triangle", "square"]

# 計分設定
SCORE_PER_ENEMY = 10
