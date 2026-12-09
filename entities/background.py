import pygame
import random
import config


class BackgroundDeco:
    def __init__(self):
        self.decos = []
        # 星？塵？のような背景装飾を150個生成
        for _ in range(150):
            x = random.randint(0, config.WORLD_WIDTH)
            y = random.randint(0, config.WORLD_HEIGHT)
            size = random.randint(3, 8)
            # 若干ランダムな色合い
            color = (random.randint(35, 55), random.randint(35, 55), random.randint(40, 60))
            self.decos.append((x, y, size, color))

    def draw(self, surface, camera):
        for x, y, size, color in self.decos:
            screen_x = x + camera.camera.x
            screen_y = y + camera.camera.y

            # 画面内（+マージン20px）にある場合のみ描画
            if -20 < screen_x < config.SCREEN_WIDTH + 20 and -20 < screen_y < config.SCREEN_HEIGHT + 20:
                pygame.draw.circle(surface, color, (screen_x, screen_y), size)