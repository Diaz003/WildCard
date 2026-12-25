# src/entities/boss.py
import pygame
from src.settings import *
from src.entities.animation import Animation
from src.entities.enemy import Enemy
from src.entities.looks import jack

class Boss(Enemy):
    # Más grande, más lento y con más vida; y te ve desde cualquier sitio de la sala
    size = 80
    image_size = 128
    sight = 2000

    def __init__(self, level, place):
        super().__init__(level, place)
        self.max_health = self.health = level.boss_health
        self.damage = level.boss_damage
        self.speed = ENEMY_SPEED * 0.6
        if level.boss_is_jack:
            size = (self.image_size, self.image_size)
            self.animation = Animation.from_frames([pygame.transform.scale(frame, size) for frame in jack("walk")])
