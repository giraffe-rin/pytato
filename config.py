import pygame

# ==========================================
# システム設定
# ==========================================
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

WORLD_WIDTH = 1600
WORLD_HEIGHT = 1600
GRID_SIZE = 128

# フォント設定
FONT_FILE = "myfont.ttf"
FONT_SIZES = {
    "s": 16,
    "m": 24,
    "l": 48,
    "xl": 80
}

# 画像ファイル
IMG_FILES = ["うぇに.png", "img_1.jpeg", "うぇに.jpg"]

# 操作方法
CONTROL_MOUSE = "mouse"
CONTROL_KEYBOARD = "keyboard"

# ==========================================
# カラー定義 (R, G, B)
# ==========================================
WHITE = (240, 240, 240)
BLACK = (20, 20, 20)
GRAY = (128, 128, 128)
DARK_GRAY = (50, 50, 50)
RED = (255, 80, 80)
GREEN = (80, 255, 80)
BLUE = (100, 100, 255)
YELLOW = (255, 220, 120)
PURPLE = (200, 80, 200)
CYAN = (80, 255, 255)
SKY_BLUE = (135, 206, 235)
ORANGE = (255, 165, 0)
PINK = (255, 100, 180)
DEEP_PINK = (255, 20, 147)

# 背景・UIカラー
BG_COLOR = (30, 30, 35)
GRID_COLOR = (50, 50, 60)
BORDER_COLOR = (100, 50, 50)  # 世界の境界線の色
UI_BG_HOVER = (40, 40, 40)
UI_BG_NORMAL = (20, 20, 20)
SHOP_ITEM_BG = (15, 15, 15)

# セレクト画面用デザインカラー
CARD_BG = (35, 35, 45)
ICON_BG = (65, 65, 78)

# 武器固有カラー
PISTOL_COLOR = YELLOW
SNIPER_COLOR = (255, 255, 255)
SMG_COLOR    = (0, 255, 255)
KNIFE_COLOR  = (220, 220, 220)
HAMMER_COLOR = (139, 69, 19)

# ナイフ用パーツカラー
HANDLE_FILL = (90, 90, 95)
TSUBA_FILL  = (175, 175, 180)
HIGHLIGHT   = (235, 235, 240)
# ==========================================
# ゲーム状態ID
# ==========================================
STATE_WAVE = "wave"
STATE_SHOP = "shop"
STATE_PAUSE = "pause"
STATE_GAMEOVER = "gameover"
STATE_WIN = "win"
STATE_SELECT = "select"
STATE_CONFIRM_RESTART = "confirm_restart"

# ==========================================
# プレイヤー設定
# ==========================================
PLAYER_SIZE = 65
PLAYER_COLOR = GREEN
PLAYER_START_X = WORLD_WIDTH // 2
PLAYER_START_Y = WORLD_HEIGHT // 2

# 初期ステータス
PLAYER_INIT_STATS = {
    'hp': 20,
    'max_hp': 20,
    'speed': 15,
    'melee_dmg': 0,
    'ranged_dmg': 0,
    'engineering': 0,
    'atk_speed': 0,
    'knockback': 0,
    'regen_cooldown': 300,  # 初期5秒 (60FPS * 5)
    "missile_damage": 15,
    "lifesteal": 0
}
PLAYER_INVINCIBLE_TIME = 40  # 無敵時間フレーム数

# ==========================================
# 武器・弾丸設定
# ==========================================
BULLET_SIZE = 12
BULLET_SPEED = 12
BULLET_DURATION = 60
BULLET_KNOCKBACK = 2

# 追尾弾設定（新規追加）
HOMING_BULLET_SIZE = 14
HOMING_BULLET_SPEED = 5.5
HOMING_BULLET_TURN_SPEED = 1.5  # 旋回性能（高いほど急カーブできる）
HOMING_BULLET_DURATION = 240
HOMING_BULLET_COLOR = (255, 0, 255)  # マゼンタ

# 武器個別設定（描画用）
WEAPON_PISTOL_SIZE = (40, 14)
WEAPON_HAMMER_SIZE = (48, 48)
WEAPON_SNIPER_SIZE = (50, 11)  # ★追加

# ★重要: 初期選択画面に表示する武器リスト (ID指定)
# 8枠固定: "dummy" は選択不可枠として扱います
# pistol knife sniper smg hammer
SELECT_SCREEN_WEAPONS = [
    "pistol", "knife", "smg", "dummy",
    "dummy", "dummy", "dummy", "dummy"
]

# ==========================================
# 沼地 (Swamp) 設定
# ==========================================
SWAMP_RADIUS = 160               # 沼地の半径　参考までに地雷は120
SWAMP_DURATION = 600             # 10秒 (10 * 60FPS)
SWAMP_SPEED_MULT = 0.7           # 速度減衰率
SWAMP_COLOR = (101, 67, 33, 120) # 半透明の茶色 (R, G, B, Alpha)

# ==========================================
# 敵設定
# ==========================================
ENEMY_BASE_SIZE = 48
ENEMY_BOSS_SIZE = 100
ENEMY_DAMAGE_FLASH_DURATION = 3

# 敵タイプ別パラメータ (Type ID: 0~6)
# キーは enemy_type の int
ENEMY_STATS = {
    0: {"color": RED, "hp": 10, "speed": 2.8, "value": 2.5, "damage": 3},        # Basic
    1: {"color": YELLOW, "hp": 8, "speed": 4.8, "value": 3, "damage": 2},     # Fast
    2: {"color": BLUE, "hp": 35, "speed": 2.5, "value": 10, "damage": 5, "size": 64, "kb_resist": 0.2}, # Tank
    3: {"color": (0, 100, 0), "hp": 6, "speed": 6.5, "value": 4.5, "damage": 2, "size": 32},  # Swarm
    4: {"color": PURPLE, "hp": 80, "speed": 1.0, "value": 50, "damage": 7, "size": 80, "kb_resist": 0.1}, # Elite
    5: {"color": (50, 0, 0), "hp": 5000, "speed": 1.5, "value": 1000, "damage": 15, "size": 160, "kb_resist": 0.01, "is_boss": True}, # Boss
    6: {"color": ORANGE, "hp": 10, "speed": 2.0, "value": 3.5, "damage": 3, "shooter": True},   # Shooter
    7: {"color": DEEP_PINK, "hp": 10, "speed": 1.8, "value": 8, "damage": 2, "shooter": True, "bullet_type": "homing"},
    8: {"color": (85, 107, 47), "hp": 25, "speed": 2.2, "value": 4, "damage": 4, "death_spawn": "swamp"}   # 死亡時生成フラグ
}

ENEMY_BULLET_SIZE = 16
ENEMY_BULLET_COLOR = RED
ENEMY_BULLET_SPEED = 5
ENEMY_BULLET_DAMAGE = 3
ENEMY_BULLET_DURATION = 180

# ==========================================
# 構造物・アイテム設定
# ==========================================
LANDMINE_SIZE = 32
LANDMINE_DAMAGE_BASE = 20
LANDMINE_RADIUS = 120  # ★重要：爆発範囲

TURRET_SIZE = 40
TURRET_RANGE = 400
TURRET_BASE_DAMAGE = 10
TURRET_COOLDOWN_BASE = 25 # 基準値
TURRET_COOLDOWN_MIN = 15

GARDEN_SPAWN_INTERVAL_BASE = 15000 # ms
GARDEN_SPAWN_INTERVAL_MIN = 3000   # ms

HEALTH_PACK_HEAL = 3
HEALTH_PACK_TIMER = 3600 * 20

# ==========================================
# Wave・ショップ設定
# ==========================================
WAVE_TIME_LIMIT = 60 * 60 # 60秒
SHOP_REROLL_BASE_COST = 1
MAX_WEAPONS = 6

# ==========================================
# ミサイルシステム (Homing Missile) 設定
# ==========================================
MISSILE_DROP_RATE = 0.06          # ドロップ率 (5%)
MISSILE_MAX_CAPACITY = 5          # 最大所持数
MISSILE_FIRE_COUNT = 15           # 1回の発射数
MISSILE_BASE_DAMAGE = 12          # 基礎爆発ダメージ
MISSILE_EXPLOSION_RADIUS = 80     # 爆発の有効半径
MISSILE_INITIAL_SPEED = 1.0       # 発射直後の初速
MISSILE_MAX_SPEED = 7.0          # 最大到達速度
MISSILE_ACCELERATION = 0.06        # 毎フレームの加速度スカラー
MISSILE_TURN_RATE = 0.06          # 毎フレームの最大旋回角 (ラジアン)