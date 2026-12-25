# src/effects.py
"""Lo que hace que los golpes se noten: números que saltan, trocitos de píxel, temblores y la cortina de cartas."""

import math
import random
import pygame
from src.settings import *
from src.entities.cards import card_frames
from src.ui import text_image, vignette


class Effects:
    def __init__(self):
        self.numbers = []
        self.bits = []
        self.strength = 0.0  # cuánto tiembla la pantalla
        self.flash = 0.0     # el destello rojo de cuando te dan

    def number(self, text, place, color, size=60, life=1.1):
        """Un número o un aviso que salta, sube y se borra."""
        self.numbers.append({"text": text, "place": place, "color": tuple(color), "size": size, "life": life, "total": life})

    def burst(self, place, colors, amount=30, force=260):
        """Trocitos que salen disparados."""
        for _ in range(amount):
            angle, speed = random.uniform(0, math.tau), random.uniform(0.2, 1) * force
            self.bits.append({"pos": pygame.Vector2(place), "move": pygame.Vector2(math.cos(angle), math.sin(angle) - 0.5) * speed,
                              "color": random.choice(colors), "size": random.choice((4, 6, 8)), "life": random.uniform(0.35, 0.8)})

    def shake(self, strength):
        self.strength = max(self.strength, strength)

    def update(self, dt):
        self.strength = max(0.0, self.strength - 40 * dt)
        self.flash = max(0.0, self.flash - 2.5 * dt)
        for number in self.numbers:
            number["life"] -= dt
        for bit in self.bits:
            bit["life"] -= dt
            bit["move"].y += 900 * dt  # caen
            bit["pos"] += bit["move"] * dt
        self.numbers = [n for n in self.numbers if n["life"] > 0]
        self.bits = [b for b in self.bits if b["life"] > 0]

    def draw(self, screen):
        for bit in self.bits:
            pygame.draw.rect(screen, bit["color"], (*bit["pos"], bit["size"], bit["size"]))
        for number in self.numbers:
            age = number["total"] - number["life"]
            image = text_image(number["text"], number["size"], number["color"], "text", 4)
            if age < 0.12:  # entra grande y se asienta
                image = pygame.transform.scale_by(image, 1.6 - 5 * age)
            x, y = number["place"]
            screen.blit(image, image.get_rect(center=(x, y - int(60 * age))))
        if self.flash > 0:
            red = vignette(150, 0, (170, 0, 0))
            red.set_alpha(int(255 * self.flash))
            screen.blit(red, (0, 0))
        if self.strength >= 1:
            force = int(self.strength)
            screen.blit(screen.copy(), (random.randint(-force, force), random.randint(-force, force)))


class Curtain:
    """El cambio de pantalla: las cartas tapan la mesa, y al quitarse ya estás en otro sitio."""
    CLOSE = 0.30
    OPEN = 0.34
    STEP = (128, 180)  # lo que ocupa una carta a tres por uno, sin su borde vacío

    def __init__(self):
        self.time = None
        self.action = None

    @property
    def closing(self):
        return self.action is not None

    def run(self, action):
        """Tapa la pantalla, hace lo que se le pide y la destapa."""
        if not self.closing:
            self.time = 0.0
            self.action = action

    def update(self, dt):
        if self.time is None:
            return
        self.time += dt
        if self.closing and self.time >= self.CLOSE:
            action, self.action = self.action, None
            self.time = self.CLOSE
            action()
        elif self.time >= self.CLOSE + self.OPEN:
            self.time = None

    def draw(self, screen):
        if self.time is None:
            return
        columns = WINDOW_WIDTH // self.STEP[0]
        if self.time < self.CLOSE:
            done = self.time / self.CLOSE
        else:
            done = 1 - (self.time - self.CLOSE) / self.OPEN
        card = card_frames("A", 3)[0]
        for i in range(columns):
            grown = min(1.0, max(0.0, done * 2 - i / columns))  # las columnas van una detrás de otra
            if grown == 0:
                continue
            image = card if grown == 1 else pygame.transform.scale_by(card, grown)
            for j in range(WINDOW_HEIGHT // self.STEP[1]):
                center = (self.STEP[0] * (i + 0.5), self.STEP[1] * (j + 0.5))
                if grown == 1:
                    screen.fill(BLACK, (self.STEP[0] * i, self.STEP[1] * j, *self.STEP))
                screen.blit(image, image.get_rect(center=center))
