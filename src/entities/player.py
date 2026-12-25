# src/entities/player.py

import pygame
from src.settings import *
from src.entities.animation import Animation
from src.entities.looks import corrupted_frames

class Player:
    def __init__(self, game):
        self.game = game
        self.direction = pygame.math.Vector2()
        self.status = "idle"
        self.speed = PLAYER_SPEED
        self.health = 100
        self.max_health = 100
        self.wild_cards = []  # los comodines que ha cogido y no ha gastado
        self.best = None      # la mano que más daño ha hecho en esta partida: (nombre, daño)
        self.set_corruption(0)
        self.current_animation = self.animations["idle"]
        self.image = self.current_animation.get_current_frame()
        self.rect = self.image.get_rect()
        # Lo que choca es el cuerpo, sin los bordes vacíos del dibujo
        self.hitbox = pygame.Rect(0, 0, 36, 46)
        self.go_to_center()

    def set_corruption(self, corruption):
        """Cada victoria le pasa factura: de 0, como nuevo, a 1, corrompido del todo."""
        self.animations = {
            action: Animation.from_frames(corrupted_frames(action, corruption)) for action in ("idle", "walk", "attack", "hurt")
        }

    def note_hand(self, name, damage):
        if self.best is None or damage > self.best[1]:
            self.best = (name, damage)

    def go_to_center(self):
        """Vuelve al centro, el único sitio donde seguro que no hay rocas."""
        self.pos = pygame.math.Vector2(WINDOW_WIDTH//2, WINDOW_HEIGHT//2)
        self.update_rects()

    def update_rects(self):
        self.rect.center = self.hitbox.center = (round(self.pos.x), round(self.pos.y))

    def handle_input(self):
        keys = pygame.key.get_pressed()
        self.direction.x = keys[pygame.K_d] - keys[pygame.K_a]
        self.direction.y = keys[pygame.K_s] - keys[pygame.K_w]
        if self.direction.magnitude() > 0:
            self.direction = self.direction.normalize()
            self.status = "walk"
        else:
            self.status = "idle"

    def animate(self, dt):
        self.current_animation = self.animations[self.status]
        self.current_animation.update(dt)
        self.image = self.current_animation.get_current_frame()

    def move(self, dx, dy):
        """Se mueve si puede. Se llama una vez por eje para poder resbalar por las paredes."""
        old_pos = self.pos.copy()
        self.pos += (dx, dy)
        self.update_rects()
        if self.game.room.collides(self.hitbox):
            self.pos = old_pos
            self.update_rects()

    def update(self, dt):
        self.handle_input()
        # pos guarda los decimales: con el rect solo, iría más rápido hacia un lado que hacia el otro
        self.move(self.direction.x * self.speed * dt, 0)
        self.move(0, self.direction.y * self.speed * dt)
        self.animate(dt)

    def draw(self, screen):
        pygame.draw.ellipse(screen, SHADOW, (self.rect.x + 15, self.rect.bottom - 13, 34, 10))
        screen.blit(self.image, self.rect)
