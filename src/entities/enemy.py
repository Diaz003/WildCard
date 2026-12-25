# src/entities/enemy.py

import pygame
import random
from src.settings import *

class Enemy:
    size = 32
    color = RED
    max_health = 50
    speed = ENEMY_SPEED
    sight = 500  # a qué distancia te ve

    def __init__(self, room, player_pos=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2), min_distance=200):
        self.room = room
        self.image = pygame.Surface((self.size, self.size))
        self.image.fill(self.color)
        self.rect = self.image.get_rect()
        self.health = self.max_health
        self.find_place(player_pos, min_distance)

    def find_place(self, player_pos, min_distance):
        """Busca un hueco de suelo que no esté cerca del jugador."""
        player_pos = pygame.math.Vector2(player_pos)
        while True:
            self.rect.center = (random.randint(50, WINDOW_WIDTH - 50), random.randint(50, WINDOW_HEIGHT - 50))
            self.pos = pygame.math.Vector2(self.rect.center)
            if self.pos.distance_to(player_pos) > min_distance and not self.room.collides(self.rect):
                return

    def add_level(self, extra_health, extra_speed=0.0):
        """Más vida y más velocidad según el nivel."""
        self.max_health += extra_health
        self.health = self.max_health
        self.speed *= 1 + extra_speed

    def update(self, player_rect, dt):
        path = pygame.math.Vector2(player_rect.center) - self.pos
        if 0 < path.length() < self.sight:
            # Sin pasarse de largo, y guardando los decimales para ir igual de rápido a todos los lados
            path.scale_to_length(min(self.speed * dt, path.length()))
            self.pos += path
            self.rect.center = (round(self.pos.x), round(self.pos.y))

    def draw(self, screen):
        screen.blit(self.image, self.rect)
