import pygame
import config
import assets
import data
import utils


# ==========================================
# 武器選択画面 (初期画面)
# ==========================================
def draw_select_screen(screen, current_control_mode=config.CONTROL_MOUSE):
    screen.fill(config.DARK_GRAY)  # 全体背景

    # タイトル
    title = assets.font_l.render("初期武器を選択", True, config.WHITE)
    screen.blit(title, title.get_rect(center=(config.SCREEN_WIDTH // 2, 80)))

    mx, my = pygame.mouse.get_pos()

    # --- 操作系統選択 UI の描画 ---
    mode_text = assets.font_m.render("操作方法:", True, config.WHITE)
    screen.blit(mode_text, (config.SCREEN_WIDTH // 2 - 200, 125))

    btn_w, btn_h = 140, 40
    mouse_rect = pygame.Rect(config.SCREEN_WIDTH // 2 - 80, 122, btn_w, btn_h)
    kb_rect = pygame.Rect(config.SCREEN_WIDTH // 2 + 80, 122, btn_w, btn_h)

    # ★追加: ホバー判定
    m_border = config.YELLOW if mouse_rect.collidepoint(mx, my) else config.WHITE
    k_border = config.YELLOW if kb_rect.collidepoint(mx, my) else config.WHITE

    # マウスボタンの描画
    mouse_bg = config.GREEN if current_control_mode == config.CONTROL_MOUSE else config.GRAY
    pygame.draw.rect(screen, mouse_bg, mouse_rect)
    pygame.draw.rect(screen, m_border, mouse_rect, 2)
    m_txt = assets.font_m.render("マウス", True,
                                 config.BLACK if current_control_mode == config.CONTROL_MOUSE else config.WHITE)
    screen.blit(m_txt, m_txt.get_rect(center=mouse_rect.center))

    # キーボードボタンの描画
    kb_bg = config.GREEN if current_control_mode == config.CONTROL_KEYBOARD else config.GRAY
    pygame.draw.rect(screen, kb_bg, kb_rect)
    pygame.draw.rect(screen, k_border, kb_rect, 2)
    k_txt = assets.font_m.render("WASD/十字", True,
                                 config.BLACK if current_control_mode == config.CONTROL_KEYBOARD else config.WHITE)
    screen.blit(k_txt, k_txt.get_rect(center=kb_rect.center))

    rects = []

    # レイアウト定数 (デザイン案より)
    COLS = 4
    ROWS = 2
    CARD_W, CARD_H = 250, 220
    GAP = 20
    ICON_BOX_W, ICON_BOX_H = 170, 110
    ICON_BOX_Y_OFFSET = 60

    total_w = COLS * CARD_W + (COLS - 1) * GAP
    start_x = (config.SCREEN_WIDTH - total_w) // 2
    start_y = 180

    # config.SELECT_SCREEN_WEAPONS のリストに従って描画
    for i, wid in enumerate(config.SELECT_SCREEN_WEAPONS):
        r = i // COLS
        c = i % COLS
        x = start_x + c * (CARD_W + GAP)
        y = start_y + r * (CARD_H + GAP)
        rect = pygame.Rect(x, y, CARD_W, CARD_H)

        # ダミー判定
        is_dummy = (wid == "dummy")

        # カード背景
        if is_dummy:
            # ダミーは暗く表示
            pygame.draw.rect(screen, (20, 20, 25), rect)
            pygame.draw.rect(screen, (60, 60, 60), rect, 3)
            # ロック文字など
            lock_txt = assets.font_m.render("LOCKED", True, config.GRAY)
            screen.blit(lock_txt, lock_txt.get_rect(center=rect.center))
            continue  # ダミーはここで終了

        # 通常武器の描画
        # 武器データの取得
        target_item = next((item for item in data.SHOP_ITEMS if item["id"] == wid), None)
        if not target_item: continue  # データがない場合はスキップ

        # ホバー判定
        is_hover = rect.collidepoint(mx, my)
        border_col = config.YELLOW if is_hover else config.GRAY

        pygame.draw.rect(screen, config.CARD_BG, rect)
        pygame.draw.rect(screen, border_col, rect, 3)

        # 名前
        name = assets.font_m.render(f"{i + 1}. {target_item['name']}", True, config.WHITE)
        screen.blit(name, (rect.x + 14, rect.y + 14))

        # アイコンボックス
        icon_box = pygame.Rect(
            rect.centerx - ICON_BOX_W // 2,
            rect.y + ICON_BOX_Y_OFFSET,
            ICON_BOX_W,
            ICON_BOX_H
        )
        pygame.draw.rect(screen, config.ICON_BG, icon_box)
        pygame.draw.rect(screen, config.GRAY, icon_box, 2)

        # --- アイコン生成 ---
        # data.py の class_id を使用
        class_id = target_item["data"]["class_id"]

        # 枠線色 (選択画面ではデフォルトのグレー枠か、または武器固有のレアリティがあればそれを使う)
        # ここでは初期武器なのでコモン(GRAY)相当の枠を付ける
        rarity_color = config.GRAY

        # ★ utils.create_weapon_image を使用してアイコン生成
        icon = utils.create_weapon_image(class_id, rarity_color)

        # スケール調整 (Boxに収める)
        # デザイン案にあった scale_to_fit 相当の処理
        iw, ih = icon.get_size()
        scale = min((ICON_BOX_W - 24) / iw, (ICON_BOX_H - 24) / ih)
        nw, nh = max(1, int(iw * scale)), max(1, int(ih * scale))

        # SMG系など特定の武器は少し小さくする調整 (デザイン案より)
        if class_id in ("pistol", "smg", "sniper"):
            shrink = 0.7
            nw = int(nw * shrink)
            nh = int(nh * shrink)

        icon_fit = pygame.transform.smoothscale(icon, (nw, nh))

        ir = icon_fit.get_rect(center=icon_box.center)
        screen.blit(icon_fit, ir)

        # 説明文
        desc = assets.font_s.render(target_item["desc"], True, (210, 210, 210))
        desc_rect = desc.get_rect(center=(rect.centerx, rect.bottom - 28))
        screen.blit(desc, desc_rect)

        # クリック判定用にリストに追加 (ダミー以外のみ)
        rects.append((rect, wid))

    return rects, mouse_rect, kb_rect


# ... (draw_shop, draw_pause, draw_game_over, draw_win は変更なしのため省略)
# ファイル全体を書き換える際は、以下の既存関数も維持してください。
# ここではスペース省略のため記述しませんが、実際のファイル更新では消さないでください。

# ==========================================
# ショップ画面 (以下変更なし)
# ==========================================
def draw_shop(screen, player, wave_num, shop_inventory, reroll_cost, items_bought_count):
    # (既存のコードそのまま)
    screen.fill(config.BLACK)
    title = assets.font_l.render(f"ショップ (Wave {wave_num} クリア)", True, config.YELLOW)
    screen.blit(title, (50, 20))
    m_str = f"所持金: ${int(player.money)}"
    pygame.draw.rect(screen, config.DARK_GRAY, (config.SCREEN_WIDTH - 300, 25, 280, 50))
    pygame.draw.rect(screen, config.WHITE, (config.SCREEN_WIDTH - 300, 25, 280, 50), 2)
    utils.draw_right_aligned_text(screen, m_str, assets.font_m, config.GREEN, (config.SCREEN_WIDTH - 40, 35))
    rr_rect = pygame.Rect(config.SCREEN_WIDTH - 300, 85, 280, 50)
    pygame.draw.rect(screen, config.RED, rr_rect)
    pygame.draw.rect(screen, config.WHITE, rr_rect, 2)
    rr_txt = assets.font_m.render(f"リロール -${reroll_cost}", True, config.WHITE)
    tr_rect = rr_txt.get_rect(center=rr_rect.center)
    screen.blit(rr_txt, tr_rect)
    stat_rect = pygame.Rect(config.SCREEN_WIDTH - 300, 150, 280, 550)
    pygame.draw.rect(screen, (30, 30, 30), stat_rect)
    pygame.draw.rect(screen, config.GRAY, stat_rect, 2)
    regen_sec = round(player.stats['regen_cooldown'] / 60, 1)
    stats = [("最大HP", player.stats['max_hp'], config.GREEN), ("近接ダメ", player.stats['melee_dmg'], config.RED),
             ("遠距離ダメ", player.stats['ranged_dmg'], config.ORANGE),
             ("工学", player.stats['engineering'], config.BLUE),
             ("攻撃速度", f"{player.stats['atk_speed']}%", config.YELLOW),
             ("移動速度", player.stats['speed'], config.CYAN), ("自然治癒", f"{regen_sec}秒", config.PINK)]
    st_y = 170
    for label, val, col in stats:
        txt = assets.font_m.render(f"{label}: {val}", True, col)
        screen.blit(txt, (stat_rect.x + 20, st_y))
        st_y += 40
    mx, my = pygame.mouse.get_pos()
    card_w = 200
    spacing = 30
    start_x = 50

    def _get_price(item):
        base = item["cost"]
        if item.get("fixed_price"): return base
        rate = item.get("inflation_rate", 5)
        inflation = (wave_num * rate) + (items_bought_count * rate)
        return base + inflation

    for i, item in enumerate(shop_inventory):
        x = start_x + i * (card_w + spacing)
        y = 150
        rect = pygame.Rect(x, y, card_w, 320)

        if item["type"] == "sold":
            pygame.draw.rect(screen, config.SHOP_ITEM_BG, rect)
            pygame.draw.rect(screen, config.GRAY, rect, 2)
            sold = assets.font_l.render("SOLD", True, config.RED)
            s_rect = sold.get_rect(center=rect.center)
            screen.blit(sold, s_rect)
            continue

        rarity_color = config.GRAY
        if "rarity" in item and item["rarity"] in data.RARITY_SETTINGS:
            rarity_color = data.RARITY_SETTINGS[item["rarity"]]["color"]

        border_col = config.WHITE if rect.collidepoint(mx, my) else rarity_color
        pygame.draw.rect(screen, config.SHOP_ITEM_BG, rect)
        pygame.draw.rect(screen, border_col, rect, 2)

        name = assets.font_m.render(item["name"], True, rarity_color)
        screen.blit(name, (x + 10, y + 10))

        desc = assets.font_s.render(item["desc"], True, config.GRAY)
        screen.blit(desc, (x + 10, y + 50))

        # ★修正: プレースホルダーの四角を消し、実際の武器アイコンを描画する
        icon_box = pygame.Rect(x + 15, y + 90, card_w - 30, 120)
        pygame.draw.rect(screen, config.ICON_BG, icon_box)
        pygame.draw.rect(screen, config.GRAY, icon_box, 2)

        icon = utils.create_item_image(item, rarity_color)

        iw, ih = icon.get_size()
        scale = min((icon_box.width - 20) / iw, (icon_box.height - 20) / ih)
        nw, nh = max(1, int(iw * scale)), max(1, int(ih * scale))

        if item.get("type") == "weapon":
            class_id = item["data"]["class_id"]
            if class_id in ("pistol", "smg", "sniper"):
                nw, nh = int(nw * 0.7), int(nh * 0.7)

        icon_fit = pygame.transform.smoothscale(icon, (nw, nh))
        ir = icon_fit.get_rect(center=icon_box.center)
        screen.blit(icon_fit, ir)

        final_price = _get_price(item)
        can_buy = player.money >= final_price
        is_full = (item["type"] == "weapon" and len(player.weapon_data_list) >= config.MAX_WEAPONS)

        cost_bg = config.GREEN if can_buy and not is_full else config.RED
        price_rect = pygame.Rect(x + 10, y + 270, 100, 40)
        pygame.draw.rect(screen, cost_bg, price_rect)
        cost = assets.font_m.render(f"${final_price}", True, config.BLACK)
        c_rect = cost.get_rect(center=price_rect.center)
        screen.blit(cost, c_rect)

        if is_full:
            full = assets.font_s.render("FULL", True, config.RED)
            screen.blit(full, (x + 120, y + 280))
        elif not can_buy:
            lock = assets.font_s.render("不足", True, config.RED)
            screen.blit(lock, (x + 120, y + 280))

    go_rect = pygame.Rect(config.SCREEN_WIDTH - 250, config.SCREEN_HEIGHT - 80, 220, 60)
    pygame.draw.rect(screen, config.GREEN, go_rect)
    go_txt = assets.font_l.render("出発", True, config.BLACK)
    gr_rect = go_txt.get_rect(center=go_rect.center)
    screen.blit(go_txt, gr_rect)

    recycle_rects = []
    for i, w in enumerate(player.visual_weapons):
        bx = 50 + i * 70
        by = config.SCREEN_HEIGHT - 100
        rect = pygame.Rect(bx, by, 60, 60)
        col = config.RED if rect.collidepoint(mx, my) else config.GRAY
        pygame.draw.rect(screen, col, rect, 2)

        # ★修正: ただの四角ではなく、w.orig_image (レアリティ枠付きの武器画像) を縮小して描画
        # 背景としてICON_BGを敷く
        pygame.draw.rect(screen, config.ICON_BG, (rect.x + 2, rect.y + 2, rect.width - 4, rect.height - 4))

        iw, ih = w.orig_image.get_size()
        scale = min(50 / iw, 50 / ih)
        nw, nh = max(1, int(iw * scale)), max(1, int(ih * scale))
        icon_fit = pygame.transform.smoothscale(w.orig_image, (nw, nh))
        ir = icon_fit.get_rect(center=rect.center)
        screen.blit(icon_fit, ir)

        if rect.collidepoint(mx, my):
            sell_price = utils.calculate_sell_price(w.data, wave_num, items_bought_count)

            sell_txt = assets.font_s.render(f"売る ${sell_price}", True, config.RED)
            screen.blit(sell_txt, (bx, by - 20))

            # VisualWeapon (w) は data を持っているのでそこから class_id を取得
            w_name = ""
            if w.data["class_id"] == "pistol":
                w_name = "ピストル"
            elif w.data["class_id"] == "knife":
                w_name = "ナイフ"
            elif w.data["class_id"] == "smg":
                w_name = "SMG"
            elif w.data["class_id"] == "hammer":
                w_name = "ハンマー"
            elif w.data["class_id"] == "sniper":
                w_name = "スナイパー"

            name_txt = assets.font_s.render(w_name, True, config.WHITE)
            screen.blit(name_txt, (bx, by - 40))

        recycle_rects.append(rect)

    return go_rect, rr_rect, recycle_rects


# ui/menus.py 内に追加および修正

def draw_pause(screen, player):
    """
    ポーズ画面の描画。詳細ステータス、武器、アイテム、およびリスタートボタンを表示する。
    戻り値: restart_rect (リスタートボタンのRect)
    """
    overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
    overlay.set_alpha(200)
    overlay.fill(config.BLACK)
    screen.blit(overlay, (0, 0))

    txt = assets.font_l.render("一時停止", True, config.WHITE)
    rect = txt.get_rect(center=(config.SCREEN_WIDTH // 2, 60))
    screen.blit(txt, rect)

    # 画面を左右に分割して表示
    left_x = config.SCREEN_WIDTH // 2 - 350
    right_x = config.SCREEN_WIDTH // 2 + 50
    start_y = 150
    line_spacing = 35

    # --- 左側：詳細ステータス ---
    stat_head = assets.font_m.render("【プレイヤーステータス】", True, config.YELLOW)
    screen.blit(stat_head, (left_x, start_y))

    regen_sec = round(player.stats['regen_cooldown'] / 60, 1)
    stats_list = [
        ("HP", f"{int(player.stats['hp'])} / {player.stats['max_hp']}"),
        ("移動速度", str(player.stats['speed'])),
        ("近接ダメージ", str(player.stats['melee_dmg'])),
        ("遠距離ダメージ", str(player.stats['ranged_dmg'])),
        ("工学", str(player.stats['engineering'])),
        ("攻撃速度", f"{player.stats['atk_speed']}%"),
        ("ノックバック", str(player.stats['knockback'])),
        ("自然治癒間隔", f"{regen_sec}秒")
    ]

    for i, (label, val) in enumerate(stats_list):
        y = start_y + 50 + i * line_spacing
        label_txt = assets.font_s.render(label, True, config.GRAY)
        val_txt = assets.font_m.render(val, True, config.WHITE)
        screen.blit(label_txt, (left_x, y))
        utils.draw_right_aligned_text(screen, val, assets.font_m, config.WHITE, (left_x + 250, y))

    # --- 右側：所持武器とアイテム ---
    equip_head = assets.font_m.render("【所持武器】", True, config.YELLOW)
    screen.blit(equip_head, (right_x, start_y))

    for i, w in enumerate(player.weapon_data_list):
        # レアリティ色を取得（保存された枠線色を使用）
        r_color = w.get('rarity_border_color', config.GRAY)
        # 武器名の取得（データが存在しない場合のフォールバック含む）
        class_id = w.get('class_id', 'unknown')
        target_item = next((item for item in data.SHOP_ITEMS if item.get("id") == class_id), None)
        w_name = target_item["name"] if target_item else class_id

        w_txt = assets.font_s.render(f"- {w_name} (威力: {int(w['dmg'])})", True, r_color)
        screen.blit(w_txt, (right_x + 10, start_y + 40 + i * 30))

    item_head_y = start_y + 250
    item_head = assets.font_m.render("【構造物・アイテム】", True, config.YELLOW)
    screen.blit(item_head, (right_x, item_head_y))

    # 所持構造物の集計
    mine_count = player.structures.count("mine")
    turret_count = player.structures.count("turret")
    garden_count = player.structures.count("garden")

    structs = [
        ("地雷製造機", mine_count),
        ("タレット", turret_count),
        ("ガーデン", garden_count)
    ]

    for i, (name, count) in enumerate(structs):
        s_txt = assets.font_s.render(f"- {name} : {count} 個", True, config.WHITE)
        screen.blit(s_txt, (right_x + 10, item_head_y + 40 + i * 30))

    # --- 下部：操作案内とリスタートボタン ---
    sub = assets.font_m.render("ESC でゲームに戻る", True, config.GREEN)
    s_rect = sub.get_rect(center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT - 120))
    screen.blit(sub, s_rect)

    # リスタート（タイトルへ戻る）ボタン
    restart_rect = pygame.Rect(config.SCREEN_WIDTH // 2 - 100, config.SCREEN_HEIGHT - 70, 200, 50)
    pygame.draw.rect(screen, config.RED, restart_rect)
    pygame.draw.rect(screen, config.WHITE, restart_rect, 2)
    restart_txt = assets.font_m.render("リスタート", True, config.WHITE)
    rt_rect = restart_txt.get_rect(center=restart_rect.center)
    screen.blit(restart_txt, rt_rect)

    return restart_rect


def draw_restart_confirm(screen):
    """
    リスタート確認画面の描画。
    戻り値: (yes_rect, no_rect)
    """
    # 背景をさらに暗くする
    overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
    overlay.set_alpha(220)
    overlay.fill(config.BLACK)
    screen.blit(overlay, (0, 0))

    # 警告パネル
    panel_w, panel_h = 500, 300
    panel_rect = pygame.Rect(config.SCREEN_WIDTH // 2 - panel_w // 2, config.SCREEN_HEIGHT // 2 - panel_h // 2, panel_w,
                             panel_h)
    pygame.draw.rect(screen, config.DARK_GRAY, panel_rect)
    pygame.draw.rect(screen, config.RED, panel_rect, 4)

    warn_txt = assets.font_m.render("警告", True, config.RED)
    screen.blit(warn_txt, warn_txt.get_rect(center=(config.SCREEN_WIDTH // 2, panel_rect.y + 40)))

    msg1 = assets.font_s.render("現在の進捗はすべて失われます。", True, config.WHITE)
    msg2 = assets.font_s.render("本当にタイトルへ戻りますか？", True, config.WHITE)
    screen.blit(msg1, msg1.get_rect(center=(config.SCREEN_WIDTH // 2, panel_rect.y + 100)))
    screen.blit(msg2, msg2.get_rect(center=(config.SCREEN_WIDTH // 2, panel_rect.y + 140)))

    # YESボタン
    yes_rect = pygame.Rect(config.SCREEN_WIDTH // 2 - 160, panel_rect.bottom - 80, 120, 50)
    pygame.draw.rect(screen, config.RED, yes_rect)
    pygame.draw.rect(screen, config.WHITE, yes_rect, 2)
    yes_txt = assets.font_m.render("はい", True, config.WHITE)
    screen.blit(yes_txt, yes_txt.get_rect(center=yes_rect.center))

    # NOボタン
    no_rect = pygame.Rect(config.SCREEN_WIDTH // 2 + 40, panel_rect.bottom - 80, 120, 50)
    pygame.draw.rect(screen, config.GRAY, no_rect)
    pygame.draw.rect(screen, config.WHITE, no_rect, 2)
    no_txt = assets.font_m.render("いいえ", True, config.WHITE)
    screen.blit(no_txt, no_txt.get_rect(center=no_rect.center))

    return yes_rect, no_rect


def draw_game_over(screen):
    overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
    overlay.set_alpha(200)
    overlay.fill(config.BLACK)
    screen.blit(overlay, (0, 0))

    txt = assets.font_xl.render("GAME OVER", True, config.RED)
    tr = txt.get_rect(center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2))
    screen.blit(txt, tr)

    sub = assets.font_m.render("クリックでタイトルに戻る", True, config.WHITE)
    sr = sub.get_rect(center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2 + 80))
    screen.blit(sub, sr)


def draw_win(screen):
    overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
    overlay.set_alpha(200)
    overlay.fill(config.WHITE)
    screen.blit(overlay, (0, 0))
    txt = assets.font_xl.render("VICTORY!", True, config.YELLOW)
    tr = txt.get_rect(center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2))
    screen.blit(txt, tr)
    sub = assets.font_m.render("クリックで再挑戦", True, config.BLACK)
    sr = sub.get_rect(center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2 + 80))
    screen.blit(sub, sr)