import pygame
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
IMAGES_DIR = os.path.join(ASSETS_DIR, "images")
SOUNDS_DIR = os.path.join(ASSETS_DIR, "sounds")

WIDTH = 800
HEIGHT = 600
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 130, 255)
YELLOW = (255, 255, 80)
PURPLE = (180, 50, 255)
ORANGE = (255, 150, 50)
CYAN = (50, 255, 255)
DARK_BLUE = (10, 10, 40)
GRAY = (100, 100, 100)

PLAYER_SPEED = 6
BULLET_SPEED = -10
ENEMY_BULLET_SPEED = 5
MAX_LIVES = 3
BOSS_WAVE_INTERVAL = 5
TOTAL_WAVES = 10
