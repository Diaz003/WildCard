# src/menu.py
import pygame
from src.settings import *
from src.entities.cards import Card
from src.entities.looks import jack
from src.poker import WILD

class Button:
    def __init__(self, text, x, y, width, height, action=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.color = BUTTON_COLOR
        self.hovered = False
        self.enabled = True  # apagado se ve gris y no se puede pulsar

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect)
        font = pygame.font.Font(None, 36)
        text_surf = font.render(self.text, True, WHITE if self.enabled else GRAY)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)

    def check_hover(self, mouse_pos):
        self.hovered = self.enabled and self.rect.collidepoint(mouse_pos)
        self.color = BUTTON_HOVER_COLOR if self.hovered else BUTTON_COLOR if self.enabled else BUTTON_OFF_COLOR

class Menu:
    def __init__(self, saved=None):
        options = [("Jugar", "play"), ("Tutorial", "tutorial"), ("Opciones", "options"), ("Salir", "quit")]
        if saved:  # hay una partida a medias
            options[0] = ("Empezar de cero", "play")
            options.insert(0, (f"Seguir: nivel {saved['level']}", "continue"))
        self.buttons = [Button(text, WINDOW_WIDTH//2 - 120, 200 + 70 * i, 240, 50, action) for i, (text, action) in enumerate(options)]
        self.jack = [pygame.transform.scale(frame, (384, 384)) for frame in jack("idle")]
        # Tres cartas abiertas en abanico
        self.fan = []
        for value, angle, center in (("K", 16, (960, 330)), (WILD, 0, (1050, 310)), ("A", -16, (1140, 330))):
            card = pygame.transform.scale(Card(value).animation.get_current_frame(), (144, 192))
            card = pygame.transform.rotate(card, angle)
            self.fan.append((card, card.get_rect(center=center)))

    def draw(self, screen, bg_color=BG_COLOR):
        screen.fill(bg_color)
        font = pygame.font.Font(None, 72)
        title = font.render("WILDCARD", True, color_texto(bg_color))
        title_rect = title.get_rect(center=(WINDOW_WIDTH//2, 100))
        screen.blit(title, title_rect)
        frame = self.jack[pygame.time.get_ticks() // 120 % len(self.jack)]
        screen.blit(frame, frame.get_rect(center=(250, 320)))
        for card, rect in self.fan:
            screen.blit(card, rect)
        for button in self.buttons:
            button.draw(screen)
