import pygame
import random
import math
import config
import assets
# ★変更: HomingBulletを追加
from entities.projectiles import EnemyBullet, HomingBullet
from entities.items import Material
from entities.visual_effects import DamageText
from entities.sprite_groups import all_sprites, enemies, enemy_bullets, materials, damage_texts
from entities.structures import Swamp
from entities.sprite_groups import swamps
from entities.sprite_groups import missile_items  # 追加
from entities.structures import Swamp, MissileAmmo # MissileAmmoを追加


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, wave_level, enemy_type=0):
        super().__init__()
        self.active = True

        stats = config.ENEMY_STATS.get(enemy_type, config.ENEMY_STATS[0])

        self.color = stats["color"]
        self.hp = stats["hp"] * (1.0 + wave_level * 0.35)
        self.speed = stats["speed"]
        self.value = stats["value"]
        self.damage = stats["damage"]

        # .get() を用いた安全かつ簡潔なプロパティ取得
        self.kb_resist = stats.get("kb_resist", 1.0)
        self.shooter = stats.get("shooter", False)
        self.is_boss = stats.get("is_boss", False)
        self.bullet_type = stats.get("bullet_type", "normal")
        self.death_spawn = stats.get("death_spawn", None)

        if self.is_boss:
            self.hp = config.ENEMY_STATS[5]["hp"] + (wave_level * 100)

        self.max_hp = self.hp

        target_size = stats.get("size", config.ENEMY_BASE_SIZE)
        self.image = pygame.Surface((target_size, target_size))

        self.shoot_timer = random.randint(0, 120) if (self.shooter or self.is_boss) else 0

        if assets.enemy_img_src and not self.is_boss:
            try:
                scaled = pygame.transform.scale(assets.enemy_img_src, (target_size, target_size))
                colored = scaled.copy()
                colored.fill(self.color, special_flags=pygame.BLEND_MULT)
                self.image = colored
            except Exception:
                self.image.fill(self.color)
        else:
            self.image.fill(self.color)
            pygame.draw.rect(self.image, config.BLACK, self.image.get_rect(), 3)

        self.original_image = self.image.copy()
        self.rect = self.image.get_rect(center=(x, y))

        self.knockback_x = 0
        self.knockback_y = 0
        self.hit_flash = 0
        self.phase_timer = 0

    def die(self):
        if not self.active:
            return
        self.active = False

        # アイテムドロップ
        m = Material(self.rect.centerx, self.rect.centery, self.value)
        all_sprites.add(m)
        materials.add(m)

        # ★追加: ミサイル弾倉の確率ドロップ (3%)
        if random.random() < config.MISSILE_DROP_RATE:
            ammo = MissileAmmo(self.rect.centerx, self.rect.centery)
            all_sprites.add(ammo)
            missile_items.add(ammo)

        # 死亡時生成物（沼地など）の処理をボス判定から独立させる
        if self.death_spawn == "swamp":
            s = Swamp(self.rect.centerx, self.rect.centery)
            all_sprites.add(s)
            swamps.add(s)

        # ボス撃破時の処理
        if self.is_boss:
            effect = BossDeathEffect(self.rect.centerx, self.rect.centery)
            all_sprites.add(effect)
            for e in enemies:
                if e != self:
                    e.kill()

        self.kill()

    def take_damage(self, amount, kb_power, source_x, source_y):
        self.hp -= amount
        self.hit_flash = config.ENEMY_DAMAGE_FLASH_DURATION

        # ノックバック計算
        dx = self.rect.centerx - source_x
        dy = self.rect.centery - source_y
        dist = math.hypot(dx, dy)
        if dist == 0: dist = 1
        final_kb = kb_power * self.kb_resist * 5
        self.knockback_x = (dx / dist) * final_kb
        self.knockback_y = (dy / dist) * final_kb

        # ダメージポップアップ
        col = config.WHITE
        dt = DamageText(self.rect.centerx, self.rect.top, amount, col)
        all_sprites.add(dt)
        damage_texts.add(dt)

        # 死亡判定
        if self.hp <= 0:
            self.die()

    def update(self, player=None, **kwargs):
        if not player: return

        # プレイヤーへの移動
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        dist = math.hypot(dx, dy)

        # 移動ロジック
        if self.is_boss:
            # ボスは近づきすぎないようにする（弾幕のため）
            if dist > 200:
                self.rect.x += (dx / dist) * self.speed
                self.rect.y += (dy / dist) * self.speed
        elif self.shooter and dist < 350:
            pass
        elif dist > 0:
            self.rect.x += (dx / dist) * self.speed
            self.rect.y += (dy / dist) * self.speed

        # --- 攻撃ロジック ---
        self.shoot_timer += 1

        if self.is_boss:
            hp_pct = self.hp / self.max_hp

            # Phase 1: 100% ~ 65% (強化版通常弾バラ撒き)
            if hp_pct > 0.66:
                if self.shoot_timer > 40:  # 頻度高め
                    # 3方向ショット
                    for angle_offset in [-30, -15, 0, 15, 30]:
                        # プレイヤー方向への角度計算が必要だが、簡易的にEnemyBulletを3つ生成
                        # EnemyBulletはターゲット座標を取るので、少しずらした座標を渡す
                        rad = math.atan2(dy, dx) + math.radians(angle_offset)
                        tx = self.rect.centerx + math.cos(rad) * 1000
                        ty = self.rect.centery + math.sin(rad) * 1000
                        b = EnemyBullet(self.rect.centerx, self.rect.centery, tx, ty)
                        all_sprites.add(b)
                        enemy_bullets.add(b)
                    self.shoot_timer = 0

            # Phase 2: 65% ~ 30% (追尾弾)
            elif hp_pct > 0.33:
                if self.shoot_timer > 15:
                    # 追尾弾発射
                    hb = HomingBullet(self.rect.centerx, self.rect.centery, player)
                    all_sprites.add(hb)
                    enemy_bullets.add(hb)
                    self.shoot_timer = 0

            # Phase 3: 30% ~ 0% (全方位弾幕)
            else:
                if self.shoot_timer > 30:  # 頻度高め
                    # 3方向ショット
                    for angle_offset in [-45, -30, -15, 0, 15, 30, 45]:
                        # プレイヤー方向への角度計算が必要だが、簡易的にEnemyBulletを3つ生成
                        # EnemyBulletはターゲット座標を取るので、少しずらした座標を渡す
                        rad = math.atan2(dy, dx) + math.radians(angle_offset)
                        tx = self.rect.centerx + math.cos(rad) * 1000
                        ty = self.rect.centery + math.sin(rad) * 1000
                        b = EnemyBullet(self.rect.centerx, self.rect.centery, tx, ty)
                        all_sprites.add(b)
                        enemy_bullets.add(b)
                    self.shoot_timer = 0

        # 通常の射撃敵
        elif self.shooter:
            limit = 60 if self.rect.width > 100 else 150
            if self.shoot_timer > limit:
                # ★追加: bullet_type による分岐
                if self.bullet_type == "homing":
                    # 追尾弾 (ターゲットはPlayerオブジェクト)
                    b = HomingBullet(self.rect.centerx, self.rect.centery, player)
                    all_sprites.add(b)
                    enemy_bullets.add(b)
                else:
                    # 通常弾 (ターゲットは座標)
                    b = EnemyBullet(self.rect.centerx, self.rect.centery, player.rect.centerx, player.rect.centery)
                    all_sprites.add(b)
                    enemy_bullets.add(b)

                self.shoot_timer = 0

        # 敵同士の押し合い
        for other in enemies:
            if other != self and other.active:
                d = math.hypot(self.rect.x - other.rect.x, self.rect.y - other.rect.y)
                if 0 < d < self.rect.width:
                    push = (self.rect.width - d) / self.rect.width
                    ox = self.rect.x - other.rect.x
                    oy = self.rect.y - other.rect.y
                    self.rect.x += (ox / d) * push * 2
                    self.rect.y += (oy / d) * push * 2

        self.rect.x += self.knockback_x
        self.rect.y += self.knockback_y
        self.knockback_x *= 0.8
        self.knockback_y *= 0.8
        self.rect.clamp_ip(pygame.Rect(0, 0, config.WORLD_WIDTH, config.WORLD_HEIGHT))

        # ダメージフラッシュ
        if self.hit_flash > 0:
            self.hit_flash -= 1
            self.image.fill(config.WHITE)
        else:
            if not assets.enemy_img_src or self.is_boss:
                self.image.fill(self.color)
                pygame.draw.rect(self.image, config.BLACK, self.image.get_rect(), 3)
            else:
                self.image = self.original_image

    def draw_hp_bar(self, surf, cam):
        pct = max(0, self.hp / self.max_hp)
        rect = cam.apply(self)
        pygame.draw.rect(surf, config.BLACK, (rect.x, rect.y - 10, rect.width, 6))
        pygame.draw.rect(surf, config.RED, (rect.x, rect.y - 10, rect.width * pct, 6))


class BossDeathEffect(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((1, 1), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(x, y))
        self.timer = 180
        self.explosion_timer = 0
        self.finished = False

    def update(self, *args, **kwargs):
        self.timer -= 1
        self.explosion_timer += 1

        if self.explosion_timer > 5:
            self.explosion_timer = 0
            ex_x = self.rect.centerx + random.randint(-100, 100)
            ex_y = self.rect.centery + random.randint(-100, 100)

            txt = DamageText(ex_x, ex_y, "BOOM!", config.ORANGE)
            all_sprites.add(txt)
            damage_texts.add(txt)

        if self.timer <= 0:
            self.finished = True
            self.kill()


class SpawnMark(pygame.sprite.Sprite):
    def __init__(self, x, y, wave_level, enemy_type):
        super().__init__()
        self.image = pygame.Surface((50, 50), pygame.SRCALPHA)
        pygame.draw.line(self.image, (255, 50, 50, 200), (10, 10), (40, 40), 4)
        pygame.draw.line(self.image, (255, 50, 50, 200), (40, 10), (10, 40), 4)
        self.rect = self.image.get_rect(center=(x, y))
        self.timer = 90

        self.wave_level = wave_level
        self.enemy_type = enemy_type

    def update(self, *args, **kwargs):
        self.timer -= 1
        alpha = 255 if (self.timer // 10) % 2 == 0 else 50
        self.image.set_alpha(alpha)

        if self.timer <= 0:
            e = Enemy(self.rect.centerx, self.rect.centery, self.wave_level, self.enemy_type)
            all_sprites.add(e)
            enemies.add(e)
            self.kill()