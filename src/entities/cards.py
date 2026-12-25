# src/entities/cards.py

import math
import pygame
from src.settings import *
from src.entities.animation import Animation


def card_frames(name):
    """Los dibujos de una carta: las de corazones van por su número y los comodines, por su nombre."""
    folder = ("Corazón", name) if len(name) <= 2 else (name,)
    return Animation.load_frames(ruta("Cartas", "PNG", *folder))


class Card:
    WIDTH, HEIGHT = 96, 128  # el doble justo del dibujo, para que no se deforme
    RAISED = 26              # lo que sube al elegirla

    def __init__(self, value):
        self.value = value
        self.animation = Animation.from_frames(card_frames(value))
        self.rect = pygame.Rect(0, 0, self.WIDTH, self.HEIGHT)
        self.is_selected = False
        self.hovered = False
        self.lift = 0.0  # cuánto ha subido ya: 0 abajo, 1 arriba

    def update(self, dt, mouse_pos):
        self.animation.update(dt)
        self.hovered = self.rect.collidepoint(mouse_pos)
        goal = 1.0 if self.is_selected else 0.3 if self.hovered else 0.0
        step = min(abs(goal - self.lift), dt * 6)
        self.lift += step if goal > self.lift else -step

    def draw(self, screen, x, y):
        self.rect.topleft = (x, y - int(self.RAISED * self.lift))
        screen.blit(pygame.transform.scale(self.animation.get_current_frame(), self.rect.size), self.rect)
        if self.is_selected:
            pygame.draw.rect(screen, GOLD, self.rect.inflate(8, 8), 3, border_radius=6)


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
        screen.blit(self.animation.get_current_frame(), self.rect.move(0, int(5 * math.sin(self.time * 4))))
