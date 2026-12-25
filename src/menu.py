# src/menu.py
import math
import pygame
from src.settings import *
from src.entities.cards import card_frames
from src.entities.looks import demon_frames, jack, smile_frames
from src.levels import LEVELS
from src.poker import WILD
from src.ui import BLOOD, CREAM, STONE, Button, ButtonList, text_image

MIDDLE = WINDOW_WIDTH // 2

# Las ocho cartas del título: su letra y de qué carta sale cada una
TITLE = (("W", WILD), ("I", "A"), ("L", "A"), ("D", "A"), ("C", "Cambiar"), ("A", "A"), ("R", "Robar"), ("D", "Duplicar"))


def title_cards():
    """Cada letra, en grande encima de su carta."""
    cards = []
    for letter, name in TITLE:
        frames = []
        for frame in card_frames(name, 3):
            image = frame.copy()
            if name != "A":  # las de los comodines se oscurecen un poco, para que mande la letra
                image.fill((150, 150, 150), special_flags=pygame.BLEND_RGB_MULT)
            words = text_image(letter, 130, CREAM, "text", 6)
            image.blit(words, words.get_rect(center=(68, 96)))
            frames.append(image)
        cards.append(frames)
    return cards


class Menu:
    title = None  # las cartas del título se montan una sola vez

    def __init__(self, saved=None):
        self.saved = saved
        options = [("Jugar", "play"), ("Tutorial", "tutorial"), ("Opciones", "options"), ("Salir", "quit")]
        if saved:  # hay una partida a medias
            options[0] = ("Empezar de cero", "play")
            options.insert(0, (f"Seguir: nivel {saved['level']}", "continue"))
        width, gap = (234, 14) if saved else (214, 18)
        left = (WINDOW_WIDTH - len(options) * (width + gap) + gap) // 2
        self.list = ButtonList([Button(text, left + (width + gap) * i, 640, width, 52, action, BLOOD if i == 0 else STONE)
                                for i, (text, action) in enumerate(options)])
        self.buttons = self.list.buttons
        self.sure = False  # empezar de cero borra la partida guardada: se pregunta antes
        Menu.title = Menu.title or title_cards()
        # Jack en medio, y detrás sus demonios a oscuras
        self.demons = [(level.color, place, size) for level, place, size in zip(
            LEVELS, ((410, 440), (870, 440), (210, 470), (1070, 470)), (256, 256, 192, 192))]
        # Una escalera hasta el as, abierta en abanico delante de Jack
        self.fan = []
        for i, value in enumerate(("10", "J", "Q", "K", "A")):
            card = pygame.transform.rotate(card_frames(value, 2)[0], 24 - 12 * i)
            self.fan.append((card, card.get_rect(center=(MIDDLE - 124 + 62 * i, 580 + 9 * abs(i - 2) ** 2))))

    def handle_event(self, event):
        action = self.list.handle_event(event)
        if action == "play" and self.saved and not self.sure:
            self.sure = True
            next(b for b in self.buttons if b.action == "play").text = "¿Seguro?"
            return None
        return action

    def draw(self, screen, mouse_pos):
        ticks = pygame.time.get_ticks()
        for i, (color, place, size) in enumerate(self.demons):
            turn = (ticks // 160 + 2 * i) % 7
            body = demon_frames("idle", size, color)[turn].copy()
            body.fill((95, 95, 95), special_flags=pygame.BLEND_RGB_MULT)
            rect = body.get_rect(center=(place[0], place[1] + int(5 * math.sin(ticks / 700 + i * 2))))
            screen.blit(body, rect)
            if (ticks // 200 + 9 * i) % 23:  # de vez en cuando se les apaga la sonrisa
                screen.blit(smile_frames("idle", size)[turn], rect)
        frames = jack("idle")
        big = pygame.transform.scale_by(frames[ticks // 130 % len(frames)], 6)
        screen.blit(big, big.get_rect(center=(MIDDLE, 420)))
        for card, rect in self.fan:
            screen.blit(card, rect)
        for i, card in enumerate(self.title):
            x = 150 + 118 * i + (28 if i > 3 else 0)
            image = card[(ticks // 110 + 3 * i) % len(card)]
            screen.blit(image, (x, 22 + int(7 * math.sin(ticks / 420 + i * 0.7))))
        self.list.draw(screen, mouse_pos)
