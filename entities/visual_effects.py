import pygame
import config
import assets

class DamageText(pygame.sprite.Sprite):
    def __init__(self, x, y, value, color=config.WHITE):
        super().__init__()
        text_str = str(int(value)) if isinstance(value, (int, float)) else str(value)
        # assetsからフォント読み込み
        self.image = assets.font_m.render(text_str, True, color)
        self.rect = self.image.get_rect(center=(x, y))
        self.timer = 40
        self.vy = -1.5

    def update(self, *args, **kwargs):
        self.rect.y += self.vy
        self.timer -= 1
        if self.timer <= 0:
            self.kill()