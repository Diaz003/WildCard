# src/entities/cards.py

import math
import random
from functools import lru_cache
import pygame
from src.settings import *
from src.entities.animation import Animation


@lru_cache(maxsize=None)
def card_frames(name, times=1):
    """Los dibujos de una carta: las de corazones van por su número y los comodines, por su nombre."""
    folder = ("Corazón", name) if len(name) <= 2 else (name,)
    frames = Animation.load_frames(ruta("Cartas", "PNG", *folder))
    return frames if times == 1 else [pygame.transform.scale_by(frame, times) for frame in frames]


class Card:
    TIMES = 3                # cada píxel del dibujo, por tres
    WIDTH, HEIGHT = 144, 192
    RAISED = 34              # lo que sube al elegirla
    DECK = (1400, 520)       # de dónde salen: de la baraja, fuera de la pantalla

    def __init__(self, value):
        self.value = value
        self.animation = Animation.from_frames(card_frames(value, self.TIMES))
        self.rect = pygame.Rect(self.DECK, (self.WIDTH, self.HEIGHT))
        self.place = pygame.math.Vector2(self.DECK)
        self.goal = pygame.math.Vector2(self.DECK)  # hacia dónde va
        self.is_selected = False
        self.hovered = False
        self.lift = 0.0  # cuánto ha subido ya: 0 abajo, 1 arriba
        self.rest = random.uniform(2, 8)  # lo que le queda quieta

    def animate(self, dt):
        """Casi siempre enseña su número. De vez en cuando se mueve entera."""
        self.rest -= dt
        if self.rest <= 0:
            before = self.animation.frame_index
            self.animation.update(dt)
            if before and self.animation.frame_index == 0:
                self.rest = random.uniform(3, 9)

    def update(self, dt, mouse_pos=(-1, -1)):
        self.animate(dt)
        self.hovered = self.rect.collidepoint(mouse_pos)
        self.place += (self.goal - self.place) * min(1, dt * 14)
        height = 1.0 if self.is_selected else 0.3 if self.hovered else 0.0
        step = min(abs(height - self.lift), dt * 8)
        self.lift += step if height > self.lift else -step
        self.rect.topleft = (round(self.place.x), round(self.place.y - self.RAISED * self.lift))

    def draw(self, screen):
        if self.is_selected:  # la luz de detrás, con la forma de la carta
            pygame.draw.rect(screen, GOLD, self.rect.inflate(-13, -7).move(-5, -2), border_radius=6)
        screen.blit(self.animation.get_current_frame(), self.rect)


class FloorCard:
    """Un comodín en el suelo de la sala, esperando a que Jack lo coja."""

    def __init__(self, name, center):
        self.name = name
        self.animation = Animation.from_frames(card_frames(name))
        self.rect = pygame.Rect(0, 0, 48, 64)
        self.rect.center = center
        self.time = 0.0

    def update(self, dt):
        self.time += dt
        self.animation.update(dt)

    def draw(self, screen):
        rise = int(5 * math.sin(self.time * 4))
        shadow = pygame.Rect(0, 0, 34 - rise, 10)
        shadow.center = (self.rect.centerx - 2, self.rect.bottom + 6)
        pygame.draw.ellipse(screen, (14, 6, 12), shadow)
        screen.blit(self.animation.get_current_frame(), self.rect.move(0, rise - 4))
