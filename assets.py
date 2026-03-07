import pygame
import os
import config

# pygameの初期化（フォント読み込みに必須）
if not pygame.get_init():
    pygame.init()

# ==========================================
# フォント読み込み
# ==========================================
font_s = None
font_m = None
font_l = None
font_xl = None

try:
    # 指定フォントの読み込み試行
    font_path = config.FONT_FILE
    font_s = pygame.font.Font(font_path, config.FONT_SIZES["s"])
    font_m = pygame.font.Font(font_path, config.FONT_SIZES["m"])
    font_l = pygame.font.Font(font_path, config.FONT_SIZES["l"])
    font_xl = pygame.font.Font(font_path, config.FONT_SIZES["xl"])
except FileNotFoundError:
    # フォールバック（システムフォント）
    font_s = pygame.font.SysFont("arial", config.FONT_SIZES["s"])
    font_m = pygame.font.SysFont("arial", config.FONT_SIZES["m"])
    font_l = pygame.font.SysFont("arial", config.FONT_SIZES["l"])
    font_xl = pygame.font.SysFont("arial", config.FONT_SIZES["xl"])

# ==========================================
# 画像読み込み
# ==========================================
enemy_img_src = None

# 候補リストから順に読み込みを試行
for f in config.IMG_FILES:
    if os.path.exists(f):
        try:
            enemy_img_src = pygame.image.load(f).convert_alpha()
            break
        except:
            pass