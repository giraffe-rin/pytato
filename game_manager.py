import pygame
import random
import math
import config
import data
import assets
import utils

# エンティティ
from entities.player import Player
from entities.enemy import Enemy, SpawnMark
from entities.camera import Camera
from entities.background import BackgroundDeco
from entities.structures import Turret
from entities.items import HealthPack
from entities.sprite_groups import swamps

# スプライトグループ (グローバル参照の代わり)
from entities.sprite_groups import (
    all_sprites, enemies, bullets, enemy_bullets, missile_items, explosions, player_missiles,
    landmines, turrets, materials, damage_texts, spawn_marks, empty_all
)

# UI
import ui.hud
import ui.menus


class GameManager:
    def __init__(self):
        self.screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        pygame.display.set_caption("Py-tato Survivor V14 (Refactored)")
        self.clock = pygame.time.Clock()

        self.camera = Camera(config.WORLD_WIDTH, config.WORLD_HEIGHT)
        self.bg_deco = BackgroundDeco()

        # プレイヤー生成
        self.player = Player()
        all_sprites.add(self.player)

        # ゲーム状態
        self.game_state = config.STATE_SELECT
        self.wave_num = 1
        self.wave_timer = config.WAVE_TIME_LIMIT
        self.spawn_timer = 0
        self.boss_spawned = False

        # ショップ関連
        self.shop_inventory = []
        self.reroll_cost = 2
        self.items_bought_count = 0

        self.selected_control_mode = config.CONTROL_MOUSE

    def reset_game(self):
        """ゲームを完全に初期化し、武器選択画面へ戻す"""
        empty_all()  # 全グループのクリア

        # プレイヤー再生成
        self.player = Player()
        all_sprites.add(self.player)

        # カメラ・背景再生成
        self.camera = Camera(config.WORLD_WIDTH, config.WORLD_HEIGHT)
        self.bg_deco = BackgroundDeco()

        # 変数リセット
        self.wave_num = 1
        self.items_bought_count = 0
        self.reroll_cost = 2

        self.game_state = config.STATE_SELECT

    def generate_shop(self):
        """ショップの商品リストを生成"""
        candidates = list(data.SHOP_ITEMS)
        final_items = []

        for _ in range(4):
            if not candidates: break

            weights = [item.get("spawn_weight", 10) for item in candidates]
            chosen_list = random.choices(candidates, weights=weights, k=1)
            item = chosen_list[0]

            new_item = item.copy()

            # レアリティ処理
            if new_item["type"] == "weapon":
                rarities = list(data.RARITY_SETTINGS.keys())
                r_weights = [data.RARITY_SETTINGS[r]["weight"] for r in rarities]
                rarity = random.choices(rarities, weights=r_weights, k=1)[0]
                settings = data.RARITY_SETTINGS[rarity]

                new_item["data"] = item["data"].copy()
                new_item["rarity"] = rarity
                new_item["name"] = f"{rarity} {new_item['name']}"
                new_item["data"]["dmg"] = int(new_item["data"]["dmg"] * settings["stat_mult"])

                # ★修正: 武器のボディ色(color)は上書きせず、枠線色(rarity_border_color)を設定する
                new_item["data"]["rarity_border_color"] = settings["color"]

                new_item["cost"] = int(new_item["cost"] * settings["price_mult"])
            else:
                new_item["rarity"] = "コモン"

            final_items.append(new_item)
            candidates.remove(item)

        return final_items

    def start_wave(self):
        """Wave開始処理"""
        self.wave_timer = config.WAVE_TIME_LIMIT
        self.spawn_timer = 0
        self.boss_spawned = False

        # 敵・弾・設置予兆などの一時的なオブジェクトを一掃
        for e in enemies: e.kill()
        for b in bullets: b.kill()
        for eb in enemy_bullets: eb.kill()
        for m in spawn_marks: m.kill()
        for t in turrets: t.kill()

        # タレットの配置 (プレイヤーの所持リストから生成)
        for _ in range(self.player.structures.count("turret")):
            tx = random.randint(100, config.WORLD_WIDTH - 100)
            ty = random.randint(100, config.WORLD_HEIGHT - 100)
            engi = self.player.stats['engineering']
            dmg = config.TURRET_BASE_DAMAGE + int(engi * 0.5)

            # configから基本値読み込み、engi引数を渡す
            t = Turret(tx, ty, dmg, config.TURRET_RANGE, self.player.stats['atk_speed'], engi)
            all_sprites.add(t)
            turrets.add(t)

    def process_events(self):
        """イベント処理ループ"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            # キー入力
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and self.game_state == config.STATE_WAVE:
                    self.player.fire_missiles()

                if event.key == pygame.K_ESCAPE:
                    if self.game_state == config.STATE_WAVE:
                        self.game_state = config.STATE_PAUSE
                    elif self.game_state == config.STATE_PAUSE:
                        self.game_state = config.STATE_WAVE
                    elif self.game_state == config.STATE_CONFIRM_RESTART:
                        self.game_state = config.STATE_PAUSE

            # マウス入力
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()

                # --- 武器選択画面 ---
                if self.game_state == config.STATE_SELECT:
                    # 描画関数から矩形を取得して判定
                    selection_rects, mouse_rect, kb_rect = ui.menus.draw_select_screen(self.screen, self.selected_control_mode)

                    # 操作モード切り替えの判定
                    if mouse_rect.collidepoint(mx, my):
                        self.selected_control_mode = config.CONTROL_MOUSE
                    elif kb_rect.collidepoint(mx, my):
                        self.selected_control_mode = config.CONTROL_KEYBOARD

                    for rect, weapon_id in selection_rects:
                        if rect.collidepoint(mx, my):
                            target_item = next((item for item in data.SHOP_ITEMS if item["id"] == weapon_id), None)
                            if target_item:
                                # 1. まずWaveの初期化（古いスプライトのクリア等）を完了させる
                                self.start_wave()

                                # 2. その後、プレイヤーに武器データを付与する
                                w_data = target_item["data"].copy()
                                w_data["cost"] = target_item.get("cost", 25)
                                self.player.weapon_data_list.append(w_data)

                                # 3. 操作モードを適用
                                self.player.control_mode = self.selected_control_mode

                                # 4. 武器スプライトを生成（初期化後に呼ぶことで消去を回避）
                                self.player.refresh_weapons()

                                # 5. 状態移行
                                self.game_state = config.STATE_WAVE

                # --- ショップ画面 ---
                elif self.game_state == config.STATE_SHOP:
                    go_rect, rr_rect, recycle_rects = ui.menus.draw_shop(
                        self.screen, self.player, self.wave_num, self.shop_inventory,
                        self.reroll_cost, self.items_bought_count
                    )

                    # リロール
                    if rr_rect.collidepoint(mx, my):
                        if self.player.money >= self.reroll_cost:
                            self.player.money -= self.reroll_cost
                            self.shop_inventory = self.generate_shop()
                            # ★ロジック維持: (2 + Wave数 * 2) ずつ増加
                            self.reroll_cost += (2 + self.wave_num * 2)

                    # 出発
                    if go_rect.collidepoint(mx, my):
                        self.wave_num += 1
                        self.start_wave()
                        self.shop_inventory = self.generate_shop()
                        self.game_state = config.STATE_WAVE

                    # 武器売却
                    for i, rect in enumerate(recycle_rects):
                        if rect.collidepoint(mx, my):
                            if i < len(self.player.weapon_data_list):
                                w_data = self.player.weapon_data_list[i]
                                sell_price = utils.calculate_sell_price(w_data, self.wave_num, self.items_bought_count)

                                self.player.weapon_data_list.pop(i)
                                self.player.money += sell_price
                                self.player.refresh_weapons()
                                break

                    # アイテム購入
                    card_w = 200
                    spacing = 30
                    start_x = 50
                    for i, item in enumerate(self.shop_inventory):
                        if item["type"] == "sold": continue
                        rect = pygame.Rect(start_x + i * (card_w + spacing), 150, card_w, 320)

                        if rect.collidepoint(mx, my):
                            # 価格計算 (UI側と同じロジックが必要だが、ここは簡易的に再計算)
                            base = item["cost"]
                            rate = item.get("inflation_rate", 5)
                            inflation = (self.wave_num * rate) + (self.items_bought_count * rate)
                            if item.get("fixed_price"):
                                final_price = base
                            else:
                                final_price = base + inflation

                            is_full = (item["type"] == "weapon" and len(
                                self.player.weapon_data_list) >= config.MAX_WEAPONS)

                            if self.player.money >= final_price and not is_full:
                                self.player.money -= final_price
                                if not item.get("fixed_price"):
                                    self.items_bought_count += 1

                                # 購入処理
                                if item["type"] == "weapon":
                                    w_data = item["data"].copy()
                                    w_data["cost"] = item.get("cost", 25)  # レアリティ補正済みの価格
                                    self.player.weapon_data_list.append(w_data)
                                    self.player.refresh_weapons()
                                elif item["type"] == "structure":
                                    self.player.structures.append(item["id"])
                                elif item["type"] == "stat":
                                    if item["key"] == "regen_cooldown":
                                        self.player.stats["regen_cooldown"] = max(30,
                                                                                  self.player.stats["regen_cooldown"] +
                                                                                  item["val"])
                                    else:
                                        self.player.stats[item["key"]] += item["val"]

                                    if item["key"] == "max_hp": self.player.stats['hp'] += item["val"]
                                elif item["type"] == "heal":
                                    self.player.stats['hp'] = min(self.player.stats['max_hp'],
                                                                  self.player.stats['hp'] + item["val"])

                                self.shop_inventory[i] = {"type": "sold", "name": "SOLD", "cost": 0, "desc": ""}

                # --- Wave中 (ポーズボタン) ---
                elif self.game_state == config.STATE_WAVE:
                    # ★追加: 右クリック(button == 3)による発射判定
                    if event.button == 3:
                        self.player.fire_missiles()
                    else:
                        pause_rect = ui.hud.draw_hud(self.screen, self.player, self.wave_num, self.wave_timer)
                        if pause_rect.collidepoint(mx, my):
                            self.game_state = config.STATE_PAUSE

                # --- ポーズ中 ---
                elif self.game_state == config.STATE_PAUSE:
                    # 描画関数からリスタートボタンのRectを取得して判定
                    restart_rect = ui.menus.draw_pause(self.screen, self.player)
                    if restart_rect.collidepoint(mx, my):
                        self.game_state = config.STATE_CONFIRM_RESTART

                # --- リスタート確認中 ---
                elif self.game_state == config.STATE_CONFIRM_RESTART:
                    yes_rect, no_rect = ui.menus.draw_restart_confirm(self.screen)
                    if yes_rect.collidepoint(mx, my):
                        self.reset_game()
                    elif no_rect.collidepoint(mx, my):
                        self.game_state = config.STATE_PAUSE

                # --- ゲームオーバー / 勝利 ---
                elif self.game_state in [config.STATE_GAMEOVER, config.STATE_WIN]:
                    self.reset_game()

        return True

    def update(self):
        """毎フレームのロジック更新"""
        if self.game_state == config.STATE_WAVE:
            # 引数を渡して全スプライト更新
            all_sprites.update(player=self.player, enemies_group=enemies)
            self.camera.update(self.player)

            # --- スポーン処理 ---
            effective_wave = 19 if self.wave_num == 20 else self.wave_num
            spawn_rate = max(60, 340 - effective_wave ** 1.15 * 9)

            if self.wave_num == 20:
                if not self.boss_spawned:
                    # ボスの出現位置を改善 (極座標を用いて確実に距離を離す)
                    spawn_dist = 600
                    angle = random.uniform(0, math.pi * 2)
                    rx = self.player.rect.centerx + math.cos(angle) * spawn_dist
                    ry = self.player.rect.centery + math.sin(angle) * spawn_dist

                    # 画面外に出ないようにクランプ
                    rx = max(100, min(config.WORLD_WIDTH - 100, rx))
                    ry = max(100, min(config.WORLD_HEIGHT - 100, ry))

                    # クランプの結果、プレイヤーに近すぎる座標になった場合は中央へ逃がす
                    if math.hypot(rx - self.player.rect.centerx, ry - self.player.rect.centery) < 300:
                        rx = config.WORLD_WIDTH // 2
                        ry = config.WORLD_HEIGHT // 2

                    e = Enemy(rx, ry, self.wave_num, 5)  # Boss
                    all_sprites.add(e)
                    enemies.add(e)
                    self.boss_spawned = True

            self.spawn_timer += 1
            if self.spawn_timer > spawn_rate:
                self.spawn_timer = 0
                while True:
                    rx = random.randint(100, config.WORLD_WIDTH - 100)
                    ry = random.randint(100, config.WORLD_HEIGHT - 100)
                    if math.hypot(rx - self.player.rect.centerx, ry - self.player.rect.centery) > 400:
                        break

                # 敵タイプの決定
                max_type = min(4, (self.wave_num - 1) // 2)

                # ★追加: Wave 5以降、10%の確率で Homing Shooter (Type 7)
                if self.wave_num >= 7 and random.random() < 0.15:
                    enemy_type = 8
                elif self.wave_num >= 5 and random.random() < 0.1:
                    enemy_type = 7
                # Wave 4以降、20%の確率で Normal Shooter (Type 6)
                elif self.wave_num >= 4 and random.random() < 0.2:
                    enemy_type = 6
                else:
                    enemy_type = random.randint(0, max_type)

                count = random.randint(4, 8)
                if enemy_type == 2: count = random.randint(2, 4)
                if enemy_type == 4: count = random.randint(1, 2)
                # swarm は多めに
                if enemy_type == 3: count = random.randint(12, 18)
                # ★追加: 追尾シューターは単体〜少数で出現
                if enemy_type == 7: count = random.randint(3, 4)
                if enemy_type == 8: count = random.randint(2, 3)

                for _ in range(count):
                    ox = random.randint(-150, 150)
                    oy = random.randint(-150, 150)
                    mx = max(50, min(config.WORLD_WIDTH - 50, rx + ox))
                    my = max(50, min(config.WORLD_HEIGHT - 50, ry + oy))

                    mark = SpawnMark(mx, my, self.wave_num, enemy_type)
                    all_sprites.add(mark)
                    spawn_marks.add(mark)

            # --- Waveタイマー & 終了判定 ---
            if self.wave_num != 20:
                self.wave_timer -= 1
                if self.wave_timer <= 0:
                    self.game_state = config.STATE_SHOP
                    self.shop_inventory = self.generate_shop()
                    self.reroll_cost = self.wave_num + 1
            else:
                # Wave 20 勝利判定
                # 敵が0になり、かつボス死亡演出が完了しているかチェック

                # ボス死亡演出中のオブジェクトがあるか探す
                from entities.enemy import BossDeathEffect
                death_effects = [s for s in all_sprites if isinstance(s, BossDeathEffect)]

                # 敵がおらず、ボス死亡演出も無ければ勝利
                # (ボス死亡時にenemiesは空になるが、BossDeathEffectはall_spritesに残る)
                # (BossDeathEffect.finished が True になるか、オブジェクトが消滅したら勝利)
                if len(enemies) == 0 and len(death_effects) == 0:
                    # ただし、ボスがまだスポーンしていない段階で勝利にならないように
                    if self.boss_spawned:
                        self.game_state = config.STATE_WIN

            # --- 当たり判定 ---
            # 1. 弾 vs 敵
            hits = pygame.sprite.groupcollide(enemies, bullets, False, False)
            for e, b_list in hits.items():
                if not e.active: continue
                for b in b_list:
                    e.take_damage(b.damage, b.knockback_power, b.rect.centerx, b.rect.centery)
                    b.kill()
                    if e.hp <= 0: break

            # 2. 地雷 vs 敵
            hits = pygame.sprite.groupcollide(landmines, enemies, False, False)
            for m, e_list in hits.items():
                if any(e.active for e in e_list):
                    m.explode(enemies_group=enemies)

            # 3. 敵 vs プレイヤー
            hits = pygame.sprite.spritecollide(self.player, enemies, False)
            for e in hits:
                if not e.active: continue
                if self.player.take_damage(e.damage):
                    if self.player.stats['hp'] <= 0: self.game_state = config.STATE_GAMEOVER

            # 4. 敵弾 vs プレイヤー
            hits = pygame.sprite.spritecollide(self.player, enemy_bullets, True)
            for b in hits:
                if self.player.take_damage(b.damage):
                    if self.player.stats['hp'] <= 0: self.game_state = config.STATE_GAMEOVER

            # 5. アイテム vs プレイヤー
            hits = pygame.sprite.spritecollide(self.player, materials, True)
            for m in hits:
                if isinstance(m, HealthPack):
                    pass  # HealthPack自身がupdateで処理するためここでは何もしない
                else:
                    self.player.money += int(m.value)

    def draw(self):
        """描画処理"""
        if self.game_state == config.STATE_WAVE:
            self.screen.fill(config.BG_COLOR)
            utils.draw_grid(self.screen, self.camera)
            self.bg_deco.draw(self.screen, self.camera)

            # スプライト描画
            for mark in spawn_marks: self.screen.blit(mark.image, self.camera.apply(mark))
            for sprite in turrets: self.screen.blit(sprite.image, self.camera.apply(sprite))

            for sprite in swamps:
                self.screen.blit(sprite.image, self.camera.apply(sprite))

            # ★追加: 地雷の範囲描画
            for sprite in landmines:
                if hasattr(sprite, 'range_image'):
                    range_rect = sprite.range_image.get_rect(center=sprite.rect.center)
                    self.screen.blit(sprite.range_image, self.camera.apply_rect(range_rect))
                self.screen.blit(sprite.image, self.camera.apply(sprite))

            for sprite in materials: self.screen.blit(sprite.image, self.camera.apply(sprite))

            for sprite in missile_items: self.screen.blit(sprite.image, self.camera.apply(sprite))

            for e in enemies:
                self.screen.blit(e.image, self.camera.apply(e))
                e.draw_hp_bar(self.screen, self.camera)

            self.screen.blit(self.player.image, self.camera.apply(self.player))
            for w in self.player.visual_weapons:
                self.screen.blit(w.image, self.camera.apply(w))

            for b in bullets: self.screen.blit(b.image, self.camera.apply(b))

            for sprite in player_missiles: self.screen.blit(sprite.image, self.camera.apply(sprite))

            for b in enemy_bullets: self.screen.blit(b.image, self.camera.apply(b))

            # ★追加3: 爆発エフェクト (最前面層)
            for sprite in explosions: self.screen.blit(sprite.image, self.camera.apply(sprite))

            for dt in damage_texts: self.screen.blit(dt.image, self.camera.apply(dt))
            # HUD描画
            ui.hud.draw_hud(self.screen, self.player, self.wave_num, self.wave_timer)

        # (以下変更なし)
        elif self.game_state == config.STATE_SHOP:
            ui.menus.draw_shop(
                self.screen, self.player, self.wave_num, self.shop_inventory,
                self.reroll_cost, self.items_bought_count
            )

        elif self.game_state == config.STATE_PAUSE:
            # ポーズ時は直前の状態を描画（背景）
            self.screen.fill(config.BG_COLOR)
            utils.draw_grid(self.screen, self.camera)
            self.bg_deco.draw(self.screen, self.camera)
            for e in enemies: self.screen.blit(e.image, self.camera.apply(e))
            self.screen.blit(self.player.image, self.camera.apply(self.player))
            for w in self.player.visual_weapons: self.screen.blit(w.image, self.camera.apply(w))

            ui.menus.draw_pause(self.screen, self.player)

        elif self.game_state == config.STATE_CONFIRM_RESTART:
            # 背景となるゲーム画面を描画
            self.screen.fill(config.BG_COLOR)
            utils.draw_grid(self.screen, self.camera)
            self.bg_deco.draw(self.screen, self.camera)
            for e in enemies: self.screen.blit(e.image, self.camera.apply(e))
            self.screen.blit(self.player.image, self.camera.apply(self.player))
            for w in self.player.visual_weapons: self.screen.blit(w.image, self.camera.apply(w))

            # その上に確認用UIを重ねる
            ui.menus.draw_restart_confirm(self.screen)

        elif self.game_state == config.STATE_GAMEOVER:
            # ゲームオーバー画面を正しく描画する
            self.screen.fill(config.BG_COLOR)
            utils.draw_grid(self.screen, self.camera)
            self.bg_deco.draw(self.screen, self.camera)
            for e in enemies: self.screen.blit(e.image, self.camera.apply(e))
            self.screen.blit(self.player.image, self.camera.apply(self.player))
            ui.menus.draw_game_over(self.screen)

        elif self.game_state == config.STATE_WIN:
            self.screen.fill(config.BG_COLOR)
            utils.draw_grid(self.screen, self.camera)
            self.bg_deco.draw(self.screen, self.camera)
            for e in enemies: self.screen.blit(e.image, self.camera.apply(e))
            self.screen.blit(self.player.image, self.camera.apply(self.player))

            ui.menus.draw_win(self.screen)

        elif self.game_state == config.STATE_SELECT:
            # ★修正: 第2引数として self.selected_control_mode を渡す

            ui.menus.draw_select_screen(self.screen, self.selected_control_mode)

        pygame.display.flip()

    def run(self):
        """メイン実行ループ"""
        running = True
        while running:
            running = self.process_events()
            self.update()
            self.draw()
            self.clock.tick(config.FPS)

        pygame.quit()