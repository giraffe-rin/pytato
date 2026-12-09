import pygame
import math
import random
import config
from entities.sprite_groups import all_sprites, damage_texts, landmines, materials
from entities.visual_effects import DamageText
from entities.weapon import VisualWeapon
from entities.structures import Landmine
from entities.items import HealthPack
from entities.sprite_groups import swamps # ★追加
from entities.sprite_groups import swamps, missile_items, player_missiles, all_sprites # missile_items, player_missilesを追加
from entities.structures import DamageText, HomingMissile # HomingMissileを追加


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        # プレイヤーサイズ 65x65 (User指定)
        self.image = pygame.Surface((config.PLAYER_SIZE, config.PLAYER_SIZE))
        self.image.fill(config.PLAYER_COLOR)
        pygame.draw.rect(self.image, config.BLACK, self.image.get_rect(), 4)
        # 目の描画 (25, 25) と (50, 25)
        pygame.draw.circle(self.image, config.BLACK, (25, 25), 6)
        pygame.draw.circle(self.image, config.BLACK, (50, 25), 6)

        self.rect = self.image.get_rect(center=(config.PLAYER_START_X, config.PLAYER_START_Y))

        # --- ステータス初期化 (configからコピー) ---
        self.stats = config.PLAYER_INIT_STATS.copy()
        self.missile_ammo = 0
        self.money = 0

        # --- 武器・構造物データの初期化 ---
        self.weapon_data_list = []  # 初期武器選択のために空にする
        self.structures = []  # 構造物リスト（"turret", "garden" などの文字列が入る）

        self.regen_timer = 0
        self.invincible_timer = 0
        self.visual_weapons = pygame.sprite.Group()
        self.structure_timers = {}  # 生成タイマー

    def refresh_weapons(self):
        self.visual_weapons.empty()
        total = len(self.weapon_data_list)
        for i, data in enumerate(self.weapon_data_list):
            w = VisualWeapon(self, data, i, total)
            self.visual_weapons.add(w)

    # def update(self, *args, **kwargs):
    #     move_speed = self.stats['speed']
    #
    #     # 沼地判定による速度減衰処理 (両モード共通)
    #     for s in swamps:
    #         s_dist = math.hypot(self.rect.centerx - s.rect.centerx, self.rect.centery - s.rect.centery)
    #         if s_dist < s.radius:
    #             move_speed *= config.SWAMP_SPEED_MULT
    #             break
    #
    #     # 操作モードの取得 (未設定の場合はフォールバックとしてマウスを適用)
    #     mode = getattr(self, "control_mode", config.CONTROL_MOUSE)
    #
    #     if mode == config.CONTROL_MOUSE:
    #         # マウス追従ロジック
    #         mx, my = pygame.mouse.get_pos()
    #         screen_center_x = config.SCREEN_WIDTH // 2
    #         screen_center_y = config.SCREEN_HEIGHT // 2
    #         dx = mx - screen_center_x
    #         dy = my - screen_center_y
    #         dist = math.hypot(dx, dy)
    #
    #         if dist > 20:
    #             self.rect.x += (dx / dist) * move_speed * 0.25
    #             self.rect.y += (dy / dist) * move_speed * 0.25
    #
    #     elif mode == config.CONTROL_KEYBOARD:
    #         # キーボード入力ベクトルロジック
    #         keys = pygame.key.get_pressed()
    #         dx, dy = 0, 0
    #
    #         if keys[pygame.K_w] or keys[pygame.K_UP]: dy -= 1
    #         if keys[pygame.K_s] or keys[pygame.K_DOWN]: dy += 1
    #         if keys[pygame.K_a] or keys[pygame.K_LEFT]: dx -= 1
    #         if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += 1
    #
    #         if dx != 0 or dy != 0:
    #             dist = math.hypot(dx, dy)
    #             # 正規化された単位ベクトルに係数を適用
    #             self.rect.x += (dx / dist) * move_speed * 0.25
    #             self.rect.y += (dy / dist) * move_speed * 0.25
    #
    #     self.rect.clamp_ip(pygame.Rect(0, 0, config.WORLD_WIDTH, config.WORLD_HEIGHT))

    def update(self, *args, **kwargs):
        # --- 1. 移動処理 (モード分岐) ---
        move_speed = self.stats['speed']

        # 沼地判定による速度減衰処理 (両モード共通)
        for s in swamps:
            s_dist = math.hypot(self.rect.centerx - s.rect.centerx, self.rect.centery - s.rect.centery)
            if s_dist < s.radius:
                move_speed *= config.SWAMP_SPEED_MULT
                break  # 重複時の多重減衰を防止

        # 操作モードの取得 (未設定の場合はフォールバックとしてマウスを適用)
        mode = getattr(self, "control_mode", config.CONTROL_MOUSE)

        if mode == config.CONTROL_MOUSE:
            # マウス追従ロジック
            mx, my = pygame.mouse.get_pos()
            screen_center_x = config.SCREEN_WIDTH // 2
            screen_center_y = config.SCREEN_HEIGHT // 2
            dx = mx - screen_center_x
            dy = my - screen_center_y
            dist = math.hypot(dx, dy)

            if dist > 20:
                # 移動速度係数 0.25 (完全維持)
                self.rect.x += (dx / dist) * move_speed * 0.25
                self.rect.y += (dy / dist) * move_speed * 0.25

        elif mode == config.CONTROL_KEYBOARD:
            # キーボード入力ロジック
            keys = pygame.key.get_pressed()
            k_dx, k_dy = 0, 0

            if keys[pygame.K_w] or keys[pygame.K_UP]: k_dy -= 1
            if keys[pygame.K_s] or keys[pygame.K_DOWN]: k_dy += 1
            if keys[pygame.K_a] or keys[pygame.K_LEFT]: k_dx -= 1
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]: k_dx += 1

            if k_dx != 0 or k_dy != 0:
                dist = math.hypot(k_dx, k_dy)
                # 正規化された単位ベクトルに係数を適用 (0.25はマウス移動とスケーリングを同等にするため)
                self.rect.x += (k_dx / dist) * move_speed * 0.25
                self.rect.y += (k_dy / dist) * move_speed * 0.25

        self.rect.clamp_ip(pygame.Rect(0, 0, config.WORLD_WIDTH, config.WORLD_HEIGHT))

        # --- 2. 無敵時間の点滅処理 (以降、一切変更なし) ---
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
            if (self.invincible_timer // 5) % 2 == 0:
                self.image.set_alpha(100)
            else:
                self.image.set_alpha(255)
        else:
            self.image.set_alpha(255)

        # ★追加: ミサイル弾倉の回収処理
        # Trueを指定することで、衝突したMissileAmmoは自動的にkill()され画面から消滅します
        collected_ammo = pygame.sprite.spritecollide(self, missile_items, True)
        for ammo in collected_ammo:
            if self.missile_ammo < config.MISSILE_MAX_CAPACITY:
                self.missile_ammo += 1
                # 取得時の視覚的フィードバック
                txt = DamageText(self.rect.centerx, self.rect.top, "+1 MISSILE", config.YELLOW)
                all_sprites.add(txt)
                damage_texts.add(txt)

        self.visual_weapons.update()

        # --- 3. 自然治癒 ---
        if self.stats['hp'] < self.stats['max_hp']:
            self.regen_timer += 1
            if self.regen_timer >= self.stats['regen_cooldown']:
                self.stats['hp'] += 1
                self.regen_timer = 0

                txt = DamageText(self.rect.centerx, self.rect.top, "+1", config.GREEN)
                all_sprites.add(txt)
                damage_texts.add(txt)

        # --- 4. 構造物 (Mines & Gardens) ---
        current_time = pygame.time.get_ticks()
        mine_count = self.structures.count("mine")
        garden_count = self.structures.count("garden")

        # --- 地雷生成ロジック ---
        if mine_count > 0:
            if "mine" not in self.structure_timers: self.structure_timers["mine"] = 0
            # 間隔計算: 10000 - (工学 * 200)
            interval = max(1000, 10000 - (self.stats['engineering'] * 200))
            if current_time - self.structure_timers["mine"] > interval:
                dmg = config.LANDMINE_DAMAGE_BASE + self.stats['engineering']
                for _ in range(mine_count):
                    ox = random.randint(-150, 150)
                    oy = random.randint(-150, 150)
                    spawn_x = max(50, min(config.WORLD_WIDTH - 50, self.rect.centerx + ox))
                    spawn_y = max(50, min(config.WORLD_HEIGHT - 50, self.rect.centery + oy))

                    m = Landmine(spawn_x, spawn_y, dmg)
                    all_sprites.add(m)
                    landmines.add(m)
                self.structure_timers["mine"] = current_time

        # --- ガーデン生成ロジック ---
        if garden_count > 0:
            if "garden" not in self.structure_timers: self.structure_timers["garden"] = 0

            # 間隔計算: 10000 - (工学 * 100)
            interval = max(config.GARDEN_SPAWN_INTERVAL_MIN,
                           config.GARDEN_SPAWN_INTERVAL_BASE - (self.stats['engineering'] * 100))

            if current_time - self.structure_timers["garden"] > interval:
                # 持っているガーデンの数だけ繰り返して生成
                for _ in range(garden_count):
                    ox = random.randint(-200, 200)
                    oy = random.randint(-200, 200)

                    spawn_x = max(60, min(config.WORLD_WIDTH - 50, self.rect.centerx + ox))
                    spawn_y = max(60, min(config.WORLD_HEIGHT - 50, self.rect.centery + oy))

                    h = HealthPack(spawn_x, spawn_y, config.HEALTH_PACK_HEAL)
                    all_sprites.add(h)
                    materials.add(h)

                self.structure_timers["garden"] = current_time

    def take_damage(self, amount):
        if self.invincible_timer <= 0:
            self.stats['hp'] -= amount
            self.invincible_timer = config.PLAYER_INVINCIBLE_TIME
            return True
        return False

    def fire_missiles(self):
        """所持数を1消費し、12方向へミサイルを放射する"""
        if self.missile_ammo > 0:
            self.missile_ammo -= 1

            # 360度（2πラジアン）をMISSILE_FIRE_COUNT（12）で分割
            angle_step = (2 * math.pi) / config.MISSILE_FIRE_COUNT

            current_dmg = self.stats.get('missile_damage', 12)

            for i in range(config.MISSILE_FIRE_COUNT):
                angle = i * angle_step
                m = HomingMissile(self.rect.centerx, self.rect.centery, angle, current_dmg)
                all_sprites.add(m)
                player_missiles.add(m)

            return True  # 発射成功
        return False  # 弾切れ