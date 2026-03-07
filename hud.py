import pygame
import config
import assets
import utils


def draw_hud(screen, player, wave_num, wave_timer):
    """
    ゲームプレイ中のHUD（ヘッドアップディスプレイ）を描画
    戻り値: ポーズボタンのRect
    """
    # 1. HPバー
    pct = min(1.0, max(0.0, player.stats['hp'] / player.stats['max_hp']))
    pygame.draw.rect(screen, config.BLACK, (20, 20, 350, 40))
    pygame.draw.rect(screen, config.RED, (20, 20, 350 * pct, 40))
    pygame.draw.rect(screen, config.WHITE, (20, 20, 350, 40), 3)

    hp_txt = assets.font_m.render(f"{int(player.stats['hp'])} / {player.stats['max_hp']}", True, config.WHITE)
    screen.blit(hp_txt, (130, 25))

    # 2. Wave情報
    wave_info = assets.font_l.render(f"Wave {wave_num}", True, config.WHITE)
    w_rect = wave_info.get_rect(midtop=(config.SCREEN_WIDTH // 2, 10))
    screen.blit(wave_info, w_rect)

    # 3. タイマー
    if wave_num != 20:
        t_str = str(wave_timer // 60)
        t_col = config.RED if wave_timer < 600 else config.WHITE
        t_txt = assets.font_l.render(t_str, True, t_col)
        t_rect = t_txt.get_rect(midtop=(config.SCREEN_WIDTH // 2, 60))
        screen.blit(t_txt, t_rect)
    else:
        # Wave 20用: BOSS BATTLE
        boss_txt = assets.font_l.render("BOSS BATTLE", True, config.RED)
        b_rect = boss_txt.get_rect(midtop=(config.SCREEN_WIDTH // 2, 60))
        screen.blit(boss_txt, b_rect)

    # 4. 所持金
    m_str = f"${int(player.money)}"
    utils.draw_right_aligned_text(screen, m_str, assets.font_l, config.YELLOW, (config.SCREEN_WIDTH - 80, 20))

    # ★追加/修正: 6. ミサイル所持数
    missile_txt = assets.font_m.render("MISSILES:", True, config.WHITE)
    # テキストのRectを取得して配置
    txt_rect = missile_txt.get_rect(topleft=(20, 70))
    screen.blit(missile_txt, txt_rect)

    max_ammo = config.MISSILE_MAX_CAPACITY
    current_ammo = getattr(player, 'missile_ammo', 0)

    # 四角形の描画起点を「テキストの右端から10ピクセル離れた位置」に動的に設定
    start_x = txt_rect.right + 10

    for i in range(max_ammo):
        box_rect = pygame.Rect(0, 0, 20, 20)
        # 縦の中心(centery)をテキストの中心と厳密に揃える
        box_rect.centery = txt_rect.centery
        box_rect.left = start_x + i * 25

        if i < current_ammo:
            # 所持している分は黄色（赤枠）のブロック
            pygame.draw.rect(screen, config.YELLOW, box_rect)
            pygame.draw.rect(screen, config.RED, box_rect, 2)
        else:
            # 未所持の分は暗いグレーの空枠
            pygame.draw.rect(screen, config.DARK_GRAY, box_rect)
            pygame.draw.rect(screen, config.GRAY, box_rect, 2)

    # 5. ポーズボタン
    pause_rect = pygame.Rect(config.SCREEN_WIDTH - 60, 20, 40, 40)
    pygame.draw.rect(screen, config.GRAY, pause_rect)
    pygame.draw.rect(screen, config.WHITE, pause_rect, 2)
    pygame.draw.rect(screen, config.WHITE, (pause_rect.x + 12, pause_rect.y + 10, 6, 20))
    pygame.draw.rect(screen, config.WHITE, (pause_rect.x + 22, pause_rect.y + 10, 6, 20))

    return pause_rect