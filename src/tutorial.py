# src/tutorial.py

import pygame
from src.settings import *
from src.deck import WILD_CARDS
from src.poker import HANDS, POWERS
from src.ui import UI

STEPS = [
    "Muévete con W A S D. Si tocas a un demonio, hay pelea.",
    "Elige de una a cinco cartas y pulsa Jugar.",
    "Con el teclado: los números eligen, INTRO juega y C cambia.",
    "El daño es lo que suman las cartas de la mano",
    "por lo que multiplica. J, Q y K valen 10, y el as, 11.",
    "Cambiar no gasta turno. Curar, sí.",
    "En el suelo hay comodines: cógelos y gástalos",
    "en la pelea que quieras.",
    "P o ESC para pausar.",
]


class Tutorial:
    def __init__(self, game):
        self.game = game

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
            self.game.go_to_menu()

    def draw(self, screen):
        bg_color = self.game.current_bg_color
        color = color_texto(bg_color)
        screen.fill(bg_color)
        UI.write(screen, "Cómo se juega", 72, color, center=(WINDOW_WIDTH//2, 70))

        for i, line in enumerate(STEPS):
            UI.write(screen, line, 30, color, topleft=(60, 140 + i * 35))

        UI.write(screen, "Las manos", 40, color, topleft=(720, 136))
        for i, (name, (times, powers)) in enumerate(HANDS.items()):
            y = 180 + i * 34
            UI.write(screen, name, 30, color, topleft=(720, y))
            UI.write(screen, f"x{times}", 30, color, topleft=(890, y))
            UI.write(screen, " + ".join(powers), 30, color, topleft=(950, y))
        for i, (power, text) in enumerate(POWERS.items()):
            UI.write(screen, f"{power}: {text}", 26, color, topleft=(720, 462 + i * 28))

        UI.write(screen, "Los comodines", 40, color, topleft=(60, 480))
        for i, (name, text) in enumerate(WILD_CARDS.items()):
            UI.write(screen, f"{name}: {text}", 28, color, topleft=(60, 522 + i * 30))

        UI.write(screen, "Pulsa cualquier tecla o haz clic para volver", 30, color, center=(WINDOW_WIDTH//2, 685))
