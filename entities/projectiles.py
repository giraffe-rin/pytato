import pygame
import math
import random  # ★追加
import config
from entities.sprite_groups import all_sprites, bullets, enemy_bullets


# ==========================================
# プレイヤーの弾丸
# ==========================================
class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, target_pos, damage, speed=12, color=config.YELLOW, duration=60, knockback=2):
        super().__init__()
        self.image = pygame.Surface((config.BULLET_SIZE, config.BULLET_SIZE))
        self.image.fill(color)
        self.rect = self.image.get_rect(center=(x, y))
        self.damage = damage
        self.duration = duration
        self.knockback_power = knockback

        tx, ty = target_pos
        dx = tx - x
        dy = ty - y
        dist = math.hypot(dx, dy)
        if dist == 0: dist = 1
        self.vx = (dx / dist) * speed
        self.vy = (dy / dist) * speed

    def update(self, *args, **kwargs):
        self.rect.x += self.vx
        self.rect.y += self.vy
        self.duration -= 1
        if self.duration <= 0:
            self.kill()


# ==========================================
# 敵の通常弾
# ==========================================
class EnemyBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, target_x, target_y):
        super().__init__()
        self.image = pygame.Surface((config.ENEMY_BULLET_SIZE, config.ENEMY_BULLET_SIZE))
        self.image.fill(config.ENEMY_BULLET_COLOR)
        pygame.draw.circle(self.image, config.WHITE, (8, 8), 4)
        self.rect = self.image.get_rect(center=(x, y))
        self.damage = config.ENEMY_BULLET_DAMAGE
        self.duration = config.ENEMY_BULLET_DURATION

        dx = target_x - x
        dy = target_y - y
        dist = math.hypot(dx, dy)
        if dist == 0: dist = 1
        self.vx = (dx / dist) * config.ENEMY_BULLET_SPEED
        self.vy = (dy / dist) * config.ENEMY_BULLET_SPEED

    def update(self, *args, **kwargs):
        self.rect.x += self.vx
        self.rect.y += self.vy
        self.duration -= 1
        if self.duration <= 0:
            self.kill()


# ==========================================
# 追尾弾 (新規追加)
# ==========================================
class HomingBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, target, damage=2):
        super().__init__()
        self.image = pygame.Surface((config.HOMING_BULLET_SIZE, config.HOMING_BULLET_SIZE))
        self.image.fill(config.HOMING_BULLET_COLOR)
        pygame.draw.circle(self.image, config.WHITE, (config.HOMING_BULLET_SIZE // 2, config.HOMING_BULLET_SIZE // 2),
                           4)

        self.rect = self.image.get_rect(center=(x, y))
        self.target = target
        self.damage = damage
        self.speed = config.HOMING_BULLET_SPEED
        self.duration = config.HOMING_BULLET_DURATION

        # 初期速度（ランダムな方向に射出してから追尾させる）
        angle = random.uniform(0, 360)
        self.vx = math.cos(math.radians(angle)) * self.speed
        self.vy = math.sin(math.radians(angle)) * self.speed

    def update(self, *args, **kwargs):
        self.duration -= 1
        if self.duration <= 0:
            self.kill()
            return

        # ターゲット追尾ロジック
        if self.target and self.target.alive():
            dx = self.target.rect.centerx - self.rect.centerx
            dy = self.target.rect.centery - self.rect.centery
            target_angle = math.atan2(dy, dx)

            # 現在の速度ベクトルから角度を算出
            current_angle = math.atan2(self.vy, self.vx)

            # 角度差を計算し、少しずつターゲットへ向ける
            diff = target_angle - current_angle
            # ラジアンの正規化 (-PI ~ PI)
            while diff <= -math.pi: diff += 2 * math.pi
            while diff > math.pi: diff -= 2 * math.pi

            turn_rate = math.radians(config.HOMING_BULLET_TURN_SPEED)
            if abs(diff) < turn_rate:
                current_angle = target_angle
            elif diff > 0:
                current_angle += turn_rate
            else:
                current_angle -= turn_rate

            self.vx = math.cos(current_angle) * self.speed
            self.vy = math.sin(current_angle) * self.speed

        self.rect.x += self.vx
        self.rect.y += self.vy