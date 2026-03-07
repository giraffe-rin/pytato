import pygame
import config
import math
import data


def get_nearest_enemy(center_rect, enemies_group, max_range):
    """
    指定範囲内で最も近い敵を返す
    """
    nearest_dist = float('inf')
    nearest_enemy = None
    cx, cy = center_rect.centerx, center_rect.centery

    for enemy in enemies_group:
        if not enemy.active: continue
        dx = enemy.rect.centerx - cx
        dy = enemy.rect.centery - cy
        dist_sq = dx * dx + dy * dy

        if dist_sq < max_range ** 2:
            if dist_sq < nearest_dist:
                nearest_dist = dist_sq
                nearest_enemy = enemy
    return nearest_enemy


def draw_grid(surface, camera):
    """
    背景のグリッドを描画する
    """
    grid_size = config.GRID_SIZE
    start_x = camera.camera.x % grid_size
    start_y = camera.camera.y % grid_size

    # 縦線
    for x in range(start_x, config.SCREEN_WIDTH, grid_size):
        pygame.draw.line(surface, config.GRID_COLOR, (x, 0), (x, config.SCREEN_HEIGHT))

    # 横線
    for y in range(start_y, config.SCREEN_HEIGHT, grid_size):
        pygame.draw.line(surface, config.GRID_COLOR, (0, y), (config.SCREEN_WIDTH, y))

    # 世界の境界線
    border_rect = pygame.Rect(0, 0, config.WORLD_WIDTH, config.WORLD_HEIGHT)
    screen_border = camera.apply_rect(border_rect)
    pygame.draw.rect(surface, config.BORDER_COLOR, screen_border, 5)


def draw_right_aligned_text(surface, text, font, color, topright_pos):
    """
    右揃えでテキストを描画する
    """
    surf = font.render(text, True, color)
    rect = surf.get_rect(topright=topright_pos)
    surface.blit(surf, rect)
    return rect


# 武器描画ユーティリティ
def apply_rarity_border(icon: pygame.Surface, color, width: int = 2) -> pygame.Surface:
    """
    アイコンの形状に沿った外枠を生成し、合成して返す
    """
    if width <= 0:
        return icon

    pad = width + 1
    w, h = icon.get_size()
    out = pygame.Surface((w + pad * 2, h + pad * 2), pygame.SRCALPHA)

    # マスク取得
    mask = pygame.mask.from_surface(icon)
    pts = mask.outline()
    if not pts:
        out.blit(icon, (pad, pad))
        return out

    # アウトライン描画
    base = [(x + pad, y + pad) for (x, y) in pts]
    for ox in range(-width, width + 1):
        for oy in range(-width, width + 1):
            if ox == 0 and oy == 0:
                continue
            pygame.draw.lines(out, color, True, [(x + ox, y + oy) for (x, y) in base], 1)

    # アイコン本体を合成
    out.blit(icon, (pad, pad))
    return out


def draw_smg_like(w, h, body_color, muzzle_w, muzzle_h):
    """ピストル・SMG・スナイパー系の基本形"""
    surf = pygame.Surface((w + 2, h + 2), pygame.SRCALPHA)
    pygame.draw.rect(surf, body_color, (1, 1, w, h))
    muzzle_x = 1 + w - muzzle_w
    muzzle_y = 1 + (h - muzzle_h) // 2
    pygame.draw.rect(surf, config.BLACK, (muzzle_x, muzzle_y, muzzle_w, muzzle_h))
    return surf


def draw_hammer():
    """ハンマーの描画"""
    w, h = config.WEAPON_HAMMER_SIZE  # 48, 48
    surf = pygame.Surface((w + 2, h + 2), pygame.SRCALPHA)
    cy = (h // 2) + 1

    # handle
    pygame.draw.rect(surf, config.HAMMER_COLOR, pygame.Rect(1, cy - 3, 34, 6))
    # head
    pygame.draw.rect(surf, (200, 200, 200), pygame.Rect(29, cy - 15, 16, 30))
    return surf


def draw_katana_knife():
    """新しいナイフ（カタナ）の描画"""
    w, h = 50, 22
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    cy = h // 2

    handle = pygame.Rect(2, cy - 3, 14, 4)
    pygame.draw.rect(surf, config.HANDLE_FILL, handle)

    tsuba = pygame.Rect(handle.right - 1, cy - 6, 4, 11)
    pygame.draw.rect(surf, config.TSUBA_FILL, tsuba)

    x0 = tsuba.right
    x1 = w - 4

    y_top = cy - 4
    base_th = 5

    top, bot = [], []
    step = 8
    for i in range(step):
        t = i / (step - 1)
        x = int(x0 + (x1 - x0) * t)
        thickness = base_th - int(2 * (t ** 1.5))
        y_bot = y_top + thickness
        top.append((x, y_top))
        bot.append((x, y_bot))

    tip = (x1, y_top)
    blade_poly = top + [tip] + list(reversed(bot))
    pygame.draw.polygon(surf, config.KNIFE_COLOR, blade_poly)

    hl_pts = [(x, y + 1) for (x, y) in top[:-2]]
    if len(hl_pts) >= 2:
        pygame.draw.lines(surf, config.HIGHLIGHT, False, hl_pts, 1)

    return surf


def create_weapon_image(class_id, rarity_color=None):
    """
    武器IDに基づいて画像を生成し、レアリティ枠を適用して返す統合関数
    """
    # 1. ベース画像の生成
    if class_id == "pistol":
        base_img = draw_smg_like(40, 14, config.PISTOL_COLOR, muzzle_w=7, muzzle_h=8)
    elif class_id == "smg":
        base_img = draw_smg_like(40, 14, config.SMG_COLOR, muzzle_w=7, muzzle_h=8)
    elif class_id == "sniper":
        base_img = draw_smg_like(50, 11, config.SNIPER_COLOR, muzzle_w=9, muzzle_h=5)
    elif class_id == "knife":
        base_img = draw_katana_knife()
    elif class_id == "hammer":
        base_img = draw_hammer()
    else:
        # フォールバック
        base_img = draw_smg_like(40, 14, config.GRAY, 7, 8)

    # 2. レアリティ枠の適用
    # 指定がない場合はデフォルト色(グレー)で枠を付ける
    if rarity_color is None:
        rarity_color = config.GRAY

    final_img = apply_rarity_border(base_img, rarity_color, width=2)
    return final_img


def create_item_image(item, rarity_color=None):
    """
    アイテムのタイプとID/Keyに基づいてアイコン(Surface)を生成する。
    武器の場合は既存の create_weapon_image に委譲する。
    """
    item_type = item.get("type")

    # 武器の場合は既存のロジックに委譲
    if item_type == "weapon":
        class_id = item["data"]["class_id"]
        return create_weapon_image(class_id, rarity_color)

    # 基本キャンバスサイズ (64x64)
    size = 64
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    cx, cy = size // 2, size // 2

    if item_type == "structure":
        struct_id = item.get("id")
        if struct_id == "mine":
            # 地雷: 黒背景に赤とオレンジの円
            pygame.draw.circle(surf, config.BLACK, (cx, cy), 24)
            pygame.draw.circle(surf, config.RED, (cx, cy), 16)
            pygame.draw.circle(surf, config.ORANGE, (cx, cy), 6)
        elif struct_id == "turret":
            # タレット: グレーの台座に青い砲身
            pygame.draw.rect(surf, config.GRAY, (12, 12, 40, 40))
            pygame.draw.rect(surf, config.BLUE, (24, 24, 16, 32))
            pygame.draw.circle(surf, config.DARK_GRAY, (cx, cy), 10)
        elif struct_id == "garden":
            # ガーデン: 緑の茂みに赤い実
            pygame.draw.circle(surf, config.GREEN, (cx, cy), 24)
            pygame.draw.circle(surf, config.RED, (cx - 10, cy - 10), 6)
            pygame.draw.circle(surf, config.RED, (cx + 12, cy - 4), 5)
            pygame.draw.circle(surf, config.RED, (cx - 4, cy + 12), 6)

    elif item_type == "stat":
        stat_key = item.get("key")
        if stat_key == "max_hp":
            # おにぎり: 白い三角形に黒い海苔
            pygame.draw.polygon(surf, config.WHITE, [(cx, 10), (10, 54), (54, 54)])
            pygame.draw.rect(surf, config.BLACK, (cx - 10, 40, 20, 14))
        elif stat_key == "melee_dmg":
            # プロテイン: グレーの円柱にラベル
            pygame.draw.rect(surf, config.GRAY, (16, 12, 32, 40))
            pygame.draw.rect(surf, config.RED, (16, 26, 32, 12))
            pygame.draw.rect(surf, config.DARK_GRAY, (20, 8, 24, 4))
        elif stat_key == "ranged_dmg":
            # スコープ: 円と十字線
            pygame.draw.circle(surf, config.BLACK, (cx, cy), 24, 4)
            pygame.draw.circle(surf, config.RED, (cx, cy), 2)
            pygame.draw.line(surf, config.BLACK, (cx, 10), (cx, 54), 2)
            pygame.draw.line(surf, config.BLACK, (10, cy), (54, cy), 2)
        elif stat_key == "engineering":
            # レンチ: 斜めのシルバー形状
            pygame.draw.line(surf, (192, 192, 192), (14, 50), (50, 14), 12)
            pygame.draw.circle(surf, (192, 192, 192), (14, 50), 10)
            pygame.draw.circle(surf, (192, 192, 192), (50, 14), 12)
            pygame.draw.circle(surf, config.BG_COLOR, (50, 14), 6)  # 凹み
        elif stat_key == "atk_speed":
            # コーヒー: 茶色いカップ
            pygame.draw.rect(surf, config.WHITE, (16, 20, 32, 28), border_radius=4)
            pygame.draw.rect(surf, (139, 69, 19), (18, 22, 28, 24), border_radius=4)
            pygame.draw.arc(surf, config.WHITE, (40, 24, 16, 16), -math.pi / 2, math.pi / 2, 4)
        elif stat_key == "speed":
            # スニーカー: シアンの靴状ポリゴン
            pygame.draw.polygon(surf, config.CYAN, [(16, 40), (24, 20), (48, 30), (48, 48), (16, 48)])
            pygame.draw.rect(surf, config.WHITE, (16, 44, 32, 4))
        elif stat_key == "knockback":
            # グローブ: 赤い丸みを帯びた形状
            pygame.draw.circle(surf, config.RED, (cx + 4, cy - 4), 20)
            pygame.draw.rect(surf, config.DARK_GRAY, (12, 36, 16, 20), border_radius=2)
        elif stat_key == "regen_cooldown":
            # 絆創膏: ピンクの斜め矩形
            # 一旦水平に描画して回転させる
            temp = pygame.Surface((48, 20), pygame.SRCALPHA)
            pygame.draw.rect(temp, (210, 150, 140), (0, 0, 48, 20), border_radius=10)
            pygame.draw.rect(temp, config.WHITE, (16, 2, 16, 16))
            pygame.draw.circle(temp, config.RED, (24, 10), 3)
            rotated = pygame.transform.rotate(temp, 45)
            surf.blit(rotated, rotated.get_rect(center=(cx, cy)))

    elif item_type == "heal":
        # ポーション: フラスコ状の形状
        pygame.draw.polygon(surf, config.WHITE, [(28, 12), (36, 12), (36, 24), (48, 48), (16, 48), (28, 24)])
        pygame.draw.polygon(surf, config.PINK, [(28, 26), (36, 26), (46, 46), (18, 46)])

    # 枠線の適用 (レアリティカラーが指定されている場合)
    if rarity_color:
        surf = apply_rarity_border(surf, rarity_color, width=2)
    else:
        # デフォルトのコモン枠
        surf = apply_rarity_border(surf, config.GRAY, width=2)

    return surf


def calculate_sell_price(weapon_data, wave_num, items_bought_count):
    """
    現在のショップ販売価格の50%を算出する。
    販売価格 = 基準コスト + (Wave数 × インフレ率) + (購入回数 × インフレ率)
    """
    base_cost = weapon_data.get("cost", 25)
    class_id = weapon_data.get("class_id")

    # 元のアイテムデータからインフレ率を取得 (デフォルトは5)
    target_item = next((item for item in data.SHOP_ITEMS if item.get("id") == class_id), None)
    rate = target_item.get("inflation_rate", 5) if target_item else 5

    # 現在のショップ価格を算出し、その50%を返す
    current_shop_price = base_cost + (wave_num * rate) + (items_bought_count * rate)
    return int(current_shop_price * 0.5)