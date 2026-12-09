import pygame

# スプライトグループの定義
all_sprites = pygame.sprite.Group()
enemies = pygame.sprite.Group()
bullets = pygame.sprite.Group()
enemy_bullets = pygame.sprite.Group()
landmines = pygame.sprite.Group()
turrets = pygame.sprite.Group()
materials = pygame.sprite.Group()
damage_texts = pygame.sprite.Group()
spawn_marks = pygame.sprite.Group()
boss_effects = pygame.sprite.Group()
# entities/sprite_groups.py に以下を追加
swamps = pygame.sprite.Group()
# entities/sprite_groups.py 内に追加
missile_items = pygame.sprite.Group()   # ドロップした弾倉アイテム
player_missiles = pygame.sprite.Group() # 発射されたミサイル本体
explosions = pygame.sprite.Group()      # 着弾時の爆発エフェクト

def empty_all():
    """全グループを空にする（リセット用）"""
    all_sprites.empty()
    enemies.empty()
    bullets.empty()
    enemy_bullets.empty()
    landmines.empty()
    turrets.empty()
    materials.empty()
    damage_texts.empty()
    spawn_marks.empty()
    boss_effects.empty()