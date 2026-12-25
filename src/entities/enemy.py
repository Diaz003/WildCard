# src/entities/enemy.py

import pygame
from src.settings import *
from src.entities.animation import Animation
from src.entities.looks import demon_frames, smile_frames


class Enemy:
    """Uno de los demonios de Jack. Atraviesa las rocas: no es de este mundo."""
    size = 40        # lo que choca contigo
    image_size = 64  # lo que se dibuja
    sight = 500      # a qué distancia te ve

    def __init__(self, level, place, color=None):
        self.color = color or level.color
        self.max_health = self.health = level.health
        self.damage = level.damage
        self.speed = ENEMY_SPEED * level.speed
        self.animation = Animation.from_frames(demon_frames("walk", self.image_size, self.color))
        self.smile = smile_frames("walk", self.image_size)
        self.rect = pygame.Rect(0, 0, self.size, self.size)
        self.go_to(place)

    def go_to(self, place):
        self.pos = pygame.math.Vector2(place)
        self.rect.center = place

    def update(self, player_rect, dt):
        self.animation.update(dt)
        path = pygame.math.Vector2(player_rect.center) - self.pos
        if 0 < path.length() < self.sight:
            # Sin pasarse de largo, y guardando los decimales para ir igual de rápido a todos los lados
            path.scale_to_length(min(self.speed * dt, path.length()))
            self.pos += path
            self.rect.center = (round(self.pos.x), round(self.pos.y))

    def draw(self, screen):
        image = self.animation.get_current_frame()
        times = self.image_size / 64
        pygame.draw.ellipse(screen, SHADOW, (self.rect.centerx - 17 * times, self.rect.centery + 19 * times, 34 * times, 10 * times))
        screen.blit(image, image.get_rect(center=self.rect.center))

    def draw_smile(self, screen):
        image = self.smile[self.animation.frame_index]
        screen.blit(image, image.get_rect(center=self.rect.center))
