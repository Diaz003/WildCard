# src/entities/boss.py
from src.settings import *
from src.entities.enemy import Enemy

class Boss(Enemy):
    # Más grande, púrpura, más lento y con más vida; y te ve desde más lejos
    size = 64
    color = (255, 0, 255)
    max_health = 200
    speed = ENEMY_SPEED * 0.5
    sight = 600
