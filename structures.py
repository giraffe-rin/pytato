import pygame
import math
import random
import config
import utils
from entities.sprite_groups import all_sprites, bullets, landmines, damage_texts
from entities.visual_effects import DamageText
from entities.projectiles import Bullet
from entities.sprite_groups import all_sprites, landmines, damage_texts, bullets, swamps
from entities.sprite_groups import enemies, missile_items, player_missiles, explosions, all_sprites, damage_texts

class Landmine(pygame.sprite.Sprite):
    def __init__(self, x, y, damage):
        super().__init__()
        self.image = pygame.Surface((config.LANDMINE_SIZE, config.LANDMINE_SIZE))
        self.image.fill(config.BLACK)
        pygame.draw.circle(self.image, config.RED, (16, 16), 10)
        pygame.draw.circle(self.image, config.ORANGE, (16, 16), 4)
        self.rect = self.image.get_rect(center=(x, y))
        self.damage = damage
        self.radius = config.LANDMINE_RADIUS

        # ★追加: 範囲表示用のサーフェス
        d = self.radius * 2
        self.range_image = pygame.Surface((d, d), pygame.SRCALPHA)
        # 円を描画 (RGBA: 赤, Alpha=30 薄く)
        pygame.draw.circle(self.range_image, (255, 0, 0, 30), (self.radius, self.radius), self.radius)
        # 枠線
        pygame.draw.circle(self.range_image, (255, 50, 50, 80), (self.radius, self.radius), self.radius, 2)

    def explode(self, enemies_group=None):
        if not self.alive(): return
        self.kill()

        txt = DamageText(self.rect.centerx, self.rect.centery, "BOOM!", config.ORANGE)
        all_sprites.add(txt)
        damage_texts.add(txt)

        if enemies_group:
            for e in enemies_group:
                dist = math.hypot(e.rect.centerx - self.rect.centerx, e.rect.centery - self.rect.centery)
                if dist < self.radius:
                    e.take_damage(self.damage, 20, self.rect.centerx, self.rect.centery)

        for m in landmines:
            if m != self and m.alive():
                dist = math.hypot(m.rect.centerx - self.rect.centerx, m.rect.centery - self.rect.centery)
                if dist < self.radius * 0.9:
                    m.explode(enemies_group)

    def update(self, *args, **kwargs):
        pass


class Turret(pygame.sprite.Sprite):
    def __init__(self, x, y, damage, range_val, atk_speed_mod, engi_val=0):
        super().__init__()
        self.image = pygame.Surface((config.TURRET_SIZE, config.TURRET_SIZE))
        self.image.fill(config.GRAY)
        pygame.draw.rect(self.image, config.BLUE, (10, 10, 20, 20))
        self.rect = self.image.get_rect(center=(x, y))
        self.damage = damage
        self.range = range_val
        self.cooldown = 0

        self.cooldown_max = max(
            config.TURRET_COOLDOWN_MIN,
            config.TURRET_COOLDOWN_BASE * (100 / (100 + atk_speed_mod * 0 + engi_val * 4))
        )

    def update(self, enemies_group=None, **kwargs):
        if self.cooldown > 0:
            self.cooldown -= 1
        else:
            if enemies_group:
                target = utils.get_nearest_enemy(self.rect, enemies_group, self.range)
                if target:
                    b = Bullet(
                        self.rect.centerx, self.rect.centery,
                        (target.rect.centerx, target.rect.centery),
                        self.damage, color=config.CYAN, knockback=1
                    )
                    all_sprites.add(b)
                    bullets.add(b)
                    self.cooldown = self.cooldown_max


class Swamp(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.radius = config.SWAMP_RADIUS
        self.duration = config.SWAMP_DURATION

        # 描画用の半透明サーフェス
        d = self.radius * 2
        self.image = pygame.Surface((d, d), pygame.SRCALPHA)
        pygame.draw.circle(self.image, config.SWAMP_COLOR, (self.radius, self.radius), self.radius)

        self.rect = self.image.get_rect(center=(x, y))

    def update(self, *args, **kwargs):
        self.duration -= 1

        # 消滅が近づいた際の点滅（視覚的フィードバック）
        if self.duration < 60:
            alpha = 120 if (self.duration // 10) % 2 == 0 else 40
            self.image.set_alpha(alpha)

        if self.duration <= 0:
            self.kill()


# entities/structures.py の末尾に追記

# ※ファイル先頭のインポートに以下が含まれていることを前提とします
# import math
# from entities.sprite_groups import enemies, missile_items, player_missiles, explosions, all_sprites, damage_texts

class MissileAmmo(pygame.sprite.Sprite):
    """敵からドロップするミサイル弾倉アイテム"""

    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((16, 16))
        self.image.fill(config.YELLOW)
        pygame.draw.rect(self.image, config.RED, self.image.get_rect(), 2)  # 視覚的区別のため赤枠
        self.rect = self.image.get_rect(center=(x, y))
        self.blink_timer = 0
        self.lifespan = 600  # 10秒で消滅する寿命を設定 (任意で調整可)

    def update(self, *args, **kwargs):
        self.lifespan -= 1
        if self.lifespan <= 0:
            self.kill()
        elif self.lifespan < 120:
            # 消滅前の点滅処理
            self.blink_timer += 1
            if (self.blink_timer // 10) % 2 == 0:
                self.image.set_alpha(50)
            else:
                self.image.set_alpha(255)


class HomingMissile(pygame.sprite.Sprite):
    """加速度と旋回角制限を持つホーミングミサイル"""

    def __init__(self, x, y, angle, damage):
        super().__init__()
        self.image = pygame.Surface((12, 12), pygame.SRCALPHA)
        pygame.draw.polygon(self.image, config.WHITE, [(12, 6), (0, 0), (0, 12)])  # 簡易的なミサイル形状
        self.original_image = self.image
        self.rect = self.image.get_rect(center=(x, y))

        self.x, self.y = float(x), float(y)
        self.angle = angle
        self.damage = damage
        self.speed = config.MISSILE_INITIAL_SPEED
        self.target = None
        self.active_time = 0

    def update(self, *args, **kwargs):
        self.active_time += 1

        # ターゲットの捕捉 (発射後15フレーム経過後、最も近い敵をロックオン)
        if self.active_time > 15 and (self.target is None or not self.target.alive()):
            closest_dist = float('inf')
            self.target = None
            for e in enemies:
                dist = math.hypot(e.rect.centerx - self.x, e.rect.centery - self.y)
                if dist < closest_dist:
                    closest_dist = dist
                    self.target = e

        # 旋回演算
        if self.target:
            target_angle = math.atan2(self.target.rect.centery - self.y, self.target.rect.centerx - self.x)
            angle_diff = (target_angle - self.angle + math.pi) % (2 * math.pi) - math.pi

            # 最大旋回角の制限を適用
            if angle_diff > config.MISSILE_TURN_RATE:
                self.angle += config.MISSILE_TURN_RATE
            elif angle_diff < -config.MISSILE_TURN_RATE:
                self.angle -= config.MISSILE_TURN_RATE
            else:
                self.angle = target_angle

        # 加速度演算 (最大速度でクランプ)
        self.speed = min(self.speed + config.MISSILE_ACCELERATION, config.MISSILE_MAX_SPEED)

        # 座標の更新
        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed
        self.rect.center = (int(self.x), int(self.y))

        # 描画の回転更新
        self.image = pygame.transform.rotate(self.original_image, math.degrees(-self.angle))
        self.rect = self.image.get_rect(center=self.rect.center)

        # 画面外または極端な生存時間による自壊処理
        if not (0 <= self.x <= config.WORLD_WIDTH and 0 <= self.y <= config.WORLD_HEIGHT) or self.active_time > 300:
            self.explode()

        # 敵との衝突判定
        hit_enemies = pygame.sprite.spritecollide(self, enemies, False)
        if hit_enemies:
            self.explode()

    def explode(self):
        exp = Explosion(self.x, self.y, self.damage)
        all_sprites.add(exp)
        explosions.add(exp)
        self.kill()


class Explosion(pygame.sprite.Sprite):
    """着弾時に範囲ダメージを発生させる爆発オブジェクト"""

    def __init__(self, x, y, damage):
        super().__init__()
        self.radius = config.MISSILE_EXPLOSION_RADIUS
        self.damage = damage
        self.image = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (255, 100, 50, 150), (self.radius, self.radius), self.radius)
        self.rect = self.image.get_rect(center=(x, y))
        self.timer = 20  # 爆発エフェクトの持続フレーム

        # 生成された瞬間に1度だけ範囲内の敵にダメージを適用
        self.apply_damage()

    def apply_damage(self):
        # 簡易的な距離判定による範囲攻撃
        for e in enemies:
            dist = math.hypot(e.rect.centerx - self.rect.centerx, e.rect.centery - self.rect.centery)
            if dist <= self.radius:
                e.hp -= self.damage

                txt = DamageText(e.rect.centerx, e.rect.top, str(self.damage), config.YELLOW)
                all_sprites.add(txt)
                damage_texts.add(txt)

                # ダメージテキスト等が必要であればここで追加
                if e.hp <= 0:
                    e.die()

    def update(self, *args, **kwargs):
        self.timer -= 1
        if self.timer <= 0:
            self.kill()
        else:
            # 徐々に薄くなるフェードアウト効果
            alpha = int(150 * (self.timer / 15.0))
            self.image.set_alpha(alpha)