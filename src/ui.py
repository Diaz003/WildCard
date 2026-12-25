# src/ui.py

import pygame
from src.settings import *


class UI:
    """Los textos y las barras de vida."""
    fonts = {}

    @classmethod
    def write(cls, screen, text, size, color=WHITE, outline=False, **place):
        """Escribe un texto. El sitio se dice como en un Rect: center=(x, y), topleft=(x, y)..."""
        if size not in cls.fonts:
            cls.fonts[size] = pygame.font.Font(None, size)
        image = cls.fonts[size].render(text, True, color)
        rect = image.get_rect(**place)
        if outline:  # un borde negro, para que se lea encima de cualquier dibujo
            border = cls.fonts[size].render(text, True, BLACK)
            for move in ((-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, -2), (-2, 2), (2, 2)):
                screen.blit(border, rect.move(move))
        screen.blit(image, rect)

    @classmethod
    def health_bar(cls, screen, rect, name, fighter, color):
        """El nombre, la vida que queda y la barra."""
        rect = pygame.Rect(rect)
        cls.write(screen, name, 30, bottomleft=(rect.left, rect.top - 4))
        cls.write(screen, f"{fighter.health}/{fighter.max_health}", 30, bottomright=(rect.right, rect.top - 4))
        pygame.draw.rect(screen, BUTTON_COLOR, rect)
        pygame.draw.rect(screen, color, (*rect.topleft, rect.width * fighter.health // fighter.max_health, rect.height))
