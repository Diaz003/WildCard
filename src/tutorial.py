# src/tutorial.py

import pygame
from src.settings import *
from src.deck import WILD_CARDS
from src.entities.cards import card_frames
from src.entities.looks import demon_frames, jack
from src.levels import LEVELS
from src.poker import HANDS, POWERS, WILD
from src.sounds import play_sound
from src.ui import BLOOD, CREAM, VEIN, UI, Button, icon, panel, slab

MIDDLE = WINDOW_WIDTH // 2

# Un ejemplo de cada mano
EXAMPLES = {
    "Carta alta": ("A",), "Pareja": ("8", "8"), "Doble pareja": ("5", "5", "K", "K"), "Trío": ("7", "7", "7"),
    "Escalera": ("6", "7", "8", "9", "10"), "Full": ("Q", "Q", "Q", "4", "4"), "Póker": ("J", "J", "J", "J"), "Repóker": ("9", "9", "9", "9", WILD),
}


def draw_hands(screen, top):
    """La chuleta: cada mano con sus cartas, por cuánto multiplica y qué poderes da."""
    UI.write(screen, "Las manos", 84, GOLD, "title", 3, midtop=(MIDDLE, top + 14))
    for i, (name, (times, powers)) in enumerate(HANDS.items()):
        x, y = 196 + 456 * (i // 4), top + 122 + 82 * (i % 4)
        for j, value in enumerate(EXAMPLES[name]):
            screen.blit(card_frames(value)[0], (x + 26 * j, y))
        UI.write(screen, name, 30, CREAM, topleft=(x + 172, y + 2))
        for j, power in enumerate(powers):
            screen.blit(icon(power), (x + 174 + 32 * j, y + 34))
        box = slab(64, 44, BLOOD)
        screen.blit(box, (x + 332, y + 10))
        UI.write(screen, f"x{times}", 30, WHITE, border=2, center=(x + 364, y + 33))
    x = 196
    for power, text in POWERS.items():
        x = UI.note(screen, power, text.capitalize(), CREAM, 20, topleft=(x, top + 470)).right + 30


class Tutorial:
    def __init__(self, game):
        self.game = game
        self.page = 0
        self.pages = [self.draw_moving, self.draw_fight, self.draw_hands_page, self.draw_wild_cards]
        self.back = Button("Anterior", 190, 622, 180, 48, "back")
        self.next = Button("Siguiente", 910, 622, 180, 48, "next", BLOOD)

    def turn_page(self, step):
        self.page += step
        play_sound("card")
        if not 0 <= self.page < len(self.pages):
            self.game.go_to_menu()

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.go_to_menu()
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                self.turn_page(-1)
            else:
                self.turn_page(1)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            for button, step in ((self.back, -1), (self.next, 1)):
                if button.rect.collidepoint(event.pos):
                    self.turn_page(step)

    def draw(self, screen):
        self.game.draw_back(screen)
        screen.blit(panel(980, 540), (150, 60))
        self.pages[self.page]()
        self.back.text = "Anterior" if self.page else "Volver"
        self.next.text = "Siguiente" if self.page < len(self.pages) - 1 else "Entendido"
        for button in (self.back, self.next):
            button.check_hover(self.game.mouse_pos())
            button.draw(screen)
        for i in range(len(self.pages)):  # por qué página vas
            pygame.draw.rect(screen, GOLD if i == self.page else (90, 80, 92), (MIDDLE - 54 + 30 * i, 640, 16, 12))

    def draw_title(self, text):
        UI.write(self.game.screen, text, 84, GOLD, "title", 3, midtop=(MIDDLE, 74))

    def draw_moving(self):
        screen, ticks = self.game.screen, pygame.time.get_ticks()
        self.draw_title("Muévete")
        for name, x, y in (("W", 300, 228), ("A", 236, 290), ("S", 300, 290), ("D", 364, 290)):
            UI.key(screen, name, 2, center=(x, y))
        walk = jack("walk")
        screen.blit(pygame.transform.scale_by(walk[ticks // 110 % len(walk)], 3), (446, 160))
        for i, level in enumerate(LEVELS[:3]):
            frames = demon_frames("walk", 128, level.color)
            screen.blit(frames[(ticks // 140 + i) % len(frames)], (690 + 110 * i, 200))
        UI.write(screen, "Si tocas a un demonio, hay pelea.", 40, CREAM, center=(MIDDLE, 420))
        UI.write(screen, "Acaba con todos y saldrá el jefe del nivel.", 30, GRAY, center=(MIDDLE, 466))
        rect = UI.key(screen, "ESC", midleft=(MIDDLE - 82, 526))
        UI.write(screen, "para la partida", 30, GRAY, midleft=(rect.right + 12, 526))

    def draw_fight(self):
        screen = self.game.screen
        self.draw_title("Pelea")
        for i, value in enumerate(("3", "8", "8", "8", "Q")):
            chosen = value == "8"
            screen.blit(card_frames(value, 2)[0], (222 + 84 * i, 214 - (18 if chosen else 0)))
        for x, text, material in ((760, "24", VEIN), (900, "3", BLOOD)):
            box = slab(92, 56, material).get_rect(center=(x, 262))
            screen.blit(slab(92, 56, material), box)
            UI.write(screen, text, 50, WHITE, border=2, center=box.center)
        UI.write(screen, "x", 50, CREAM, center=(830, 258))
        UI.write(screen, "= 72", 50, GOLD, border=2, midleft=(960, 262))
        UI.write(screen, "Trío", 40, GOLD, border=2, center=(830, 206))
        UI.write(screen, "Elige de una a cinco cartas y pulsa Jugar.", 40, CREAM, center=(MIDDLE, 392))
        UI.write(screen, "Las cartas suman y la mano multiplica. J, Q y K valen 10, y el as, 11.", 30, GRAY, center=(MIDDLE, 434))
        x = 226
        for name, text in (("1-9", "elegir"), ("INTRO", "jugar"), ("C", "cambiar, sin gastar turno"), ("V", "curarte: gasta turno")):
            rect = UI.key(screen, name, midleft=(x, 510))
            x = UI.write(screen, text, 20, CREAM, midleft=(rect.right + 8, 510)).right + 26

    def draw_hands_page(self):
        draw_hands(self.game.screen, 60)

    def draw_wild_cards(self):
        screen = self.game.screen
        self.draw_title("Los comodines")
        for i, (name, text) in enumerate(WILD_CARDS.items()):
            x = 290 + 232 * i
            frames = card_frames(name, 3)
            screen.blit(frames[(pygame.time.get_ticks() // 120 + 3 * i) % len(frames)], (x - 66, 166))
            UI.write(screen, name, 40, GOLD, center=(x, 384))
            words, line, y = text.split(), "", 416  # el texto, en líneas cortas
            for word in words + [None]:
                if word is None or len(line) + len(word) > 20:
                    UI.write(screen, line, 20, CREAM, midtop=(x, y))
                    line, y = "", y + 22
                line = f"{line} {word}".strip()
        UI.write(screen, "Están por el suelo de las salas. Se gastan en la pelea que quieras.", 30, GRAY, center=(MIDDLE, 536))
