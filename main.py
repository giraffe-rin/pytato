import sys
import pygame
from game_manager import GameManager

if __name__ == "__main__":
    # ゲーム管理クラスのインスタンス化と実行
    game = GameManager()
    game.run()