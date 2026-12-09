import pygame
import math
import config
import utils
from entities.projectiles import Bullet
from entities.visual_effects import DamageText
from entities.sprite_groups import all_sprites, bullets, damage_texts, enemies


class VisualWeapon(pygame.sprite.Sprite):
    def __init__(self, owner, data, index, total):
        super().__init__()
        self.owner = owner
        self.data = data
        self.index = index
        self.total = total

        # 基本色と枠の色を取得
        # 新仕様: border_color はレアリティ色
        border_color = data.get('rarity_border_color', config.GRAY)
        # color は data.py で定義されたボディ色だが、utils内で定数を使っているのでここでは参照用に保持
        self.color = data.get('color', config.GRAY)

        # ★変更: 描画ロジックを utils.create_weapon_image に委譲
        # class_id (例: "pistol", "knife") と レアリティ色 を渡す
        self.orig_image = utils.create_weapon_image(data['class_id'], border_color)

        # --- 共通の初期化処理 ---
        self.image = self.orig_image
        self.rect = self.image.get_rect()

        self.base_dmg = data['dmg']
        self.base_cooldown = data['cooldown']
        self.range = data['range']
        self.timer = 0
        self.angle = 0
        self.recoil = 0
        self.swing_timer = 0
        self.swing_duration = 12

    def update(self, *args, **kwargs):
        # 回転ロジック等は変更なし
        base_angle = (360 / self.total) * self.index
        self.angle = base_angle + (pygame.time.get_ticks() / 30)

        target = None
        target = utils.get_nearest_enemy(self.owner.rect, enemies, self.range)

        point_angle = 0
        if target:
            dx = target.rect.centerx - self.owner.rect.centerx
            dy = target.rect.centery - self.owner.rect.centery
            point_angle = math.degrees(math.atan2(-dy, dx))
        else:
            point_angle = self.angle

        final_rotation = point_angle
        if self.data['type'] == 'melee' and self.swing_timer > 0:
            self.swing_timer -= 1
            progress = 1.0 - (self.swing_timer / self.swing_duration)
            swing_offset = -80 + (160 * progress)
            final_rotation += swing_offset

        self.image = pygame.transform.rotate(self.orig_image, final_rotation)
        self.rect = self.image.get_rect()

        orbit_rad = 70 + self.recoil
        rad = math.radians(self.angle)
        orbit_x = self.owner.rect.centerx + math.cos(rad) * 70
        orbit_y = self.owner.rect.centery - math.sin(rad) * 70

        if self.recoil != 0:
            p_rad = math.radians(point_angle)
            orbit_x += math.cos(p_rad) * self.recoil
            orbit_y -= math.sin(p_rad) * self.recoil
            if self.data['type'] == 'melee':
                self.recoil *= 0.8
            else:
                self.recoil *= 0.8
            if abs(self.recoil) < 1: self.recoil = 0

        self.rect.center = (orbit_x, orbit_y)

        if self.timer > 0:
            self.timer -= 1
        elif target and self.swing_timer == 0:
            self.fire(target)

    def fire(self, target):
        atk_spd = self.owner.stats['atk_speed']
        cooldown = max(10, self.base_cooldown * (100 / (100 + atk_spd)))
        self.timer = cooldown

        dmg_bonus = self.owner.stats['melee_dmg'] if self.data['type'] == 'melee' else self.owner.stats['ranged_dmg']

        scaling = self.data.get('scaling', 1.0)
        final_dmg = self.base_dmg + (dmg_bonus * scaling)

        kb = 2 + (self.owner.stats['knockback'] * 0.2)
        if self.data['type'] == 'melee': kb += 3

        if self.data['type'] == 'ranged':
            self.recoil = -15
            b = Bullet(self.rect.centerx, self.rect.centery, (target.rect.centerx, target.rect.centery), final_dmg,
                       speed=16, color=self.color, knockback=kb)
            all_sprites.add(b)
            bullets.add(b)

        elif self.data['type'] == 'melee':
            self.recoil = 50
            self.swing_timer = self.swing_duration
            target.take_damage(final_dmg, kb * 2, self.owner.rect.centerx, self.owner.rect.centery)

            slash = DamageText(target.rect.centerx, target.rect.centery, "HIT", config.CYAN)
            all_sprites.add(slash)
            damage_texts.add(slash)