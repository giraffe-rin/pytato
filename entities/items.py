import pygame
import math
import config
from entities.sprite_groups import all_sprites, damage_texts, materials
from entities.visual_effects import DamageText


class Material(pygame.sprite.Sprite):
    def __init__(self, x, y, value=1):
        super().__init__()
        self.value = int(value)
        size = 14 if value < 5 else 20
        color = config.GREEN if value < 5 else (100, 255, 100)
        if value >= 10: color = config.YELLOW

        self.image = pygame.Surface((size, size))
        self.image.fill(color)
        pygame.draw.rect(self.image, config.WHITE, (0, 0, size, size), 2)
        self.rect = self.image.get_rect(center=(x, y))

    def update(self, player=None, **kwargs):
        # 画面外に出ないようにクランプ
        self.rect.clamp_ip(pygame.Rect(50, 50, config.WORLD_WIDTH - 100, config.WORLD_HEIGHT - 100))

        # プレイヤーへの吸い寄せ処理
        if player:
            dx = player.rect.centerx - self.rect.centerx
            dy = player.rect.centery - self.rect.centery
            dist = math.hypot(dx, dy)
            if dist < 200:
                speed = 15
                self.rect.x += (dx / dist) * speed
                self.rect.y += (dy / dist) * speed


class HealthPack(pygame.sprite.Sprite):
    def __init__(self, x, y, heal_val):
        super().__init__()
        self.heal_val = int(heal_val)
        self.image = pygame.Surface((24, 24))
        self.image.fill(config.WHITE)
        pygame.draw.rect(self.image, config.PINK, (8, 2, 8, 20))
        pygame.draw.rect(self.image, config.PINK, (2, 8, 20, 8))
        self.rect = self.image.get_rect(center=(x, y))
        self.timer = config.HEALTH_PACK_TIMER

    def update(self, player=None, **kwargs):
        self.timer -= 1
        if self.timer <= 0:
            self.kill()

        # プレイヤーとの衝突判定（回復処理）
        if player and self.rect.colliderect(player.rect):
            if player.stats['hp'] < player.stats['max_hp']:
                heal = min(player.stats['max_hp'] - player.stats['hp'], self.heal_val)
                player.stats['hp'] = int(player.stats['hp'] + heal)

                txt = DamageText(player.rect.centerx, player.rect.top, f"+{int(heal)}", config.GREEN)
                all_sprites.add(txt)
                damage_texts.add(txt)

                self.kill()