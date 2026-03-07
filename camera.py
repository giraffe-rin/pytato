import pygame
import config


class Camera:
    def __init__(self, width, height):
        self.camera = pygame.Rect(0, 0, width, height)
        self.width = width
        self.height = height

    def apply(self, entity):
        """エンティティのRectをカメラ座標に変換"""
        return entity.rect.move(self.camera.topleft)

    def apply_rect(self, rect):
        """Rectをカメラ座標に変換"""
        return rect.move(self.camera.topleft)

    def update(self, target):
        """ターゲット（プレイヤー）を追尾するようにカメラ位置を更新"""
        # 画面中心に来るように計算
        target_x = -target.rect.centerx + int(config.SCREEN_WIDTH / 2)
        target_y = -target.rect.centery + int(config.SCREEN_HEIGHT / 2)

        # 遅延追尾 (Lerp 0.1)
        self.camera.x += (target_x - self.camera.x) * 0.1
        self.camera.y += (target_y - self.camera.y) * 0.1

        self.camera.x = int(self.camera.x)
        self.camera.y = int(self.camera.y)