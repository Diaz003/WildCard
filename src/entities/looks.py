# src/entities/looks.py
"""Los aspectos de Jack. Los demonios y la corrupción se sacan de sus propios dibujos, píxel a píxel."""

import random
from functools import lru_cache
import pygame
from src.settings import *
from src.entities.animation import Animation

SMILE = (255, 240, 200)


def jack(action):
    return Animation.load_frames(ruta("Characters", "jack", action))


def repaint(frame, paint):
    """Copia el dibujo cambiando el color de cada píxel."""
    copy = pygame.Surface(frame.get_size(), pygame.SRCALPHA)
    for y in range(frame.get_height()):
        for x in range(frame.get_width()):
            color = frame.get_at((x, y))
            if color.a:
                copy.set_at((x, y), paint(x, y, color))
    return copy


def is_mouth(color):
    """Lo rojo de Jack: la boca, la nariz y la sangre."""
    return color.r > 150 and color.g < 90 and color.b < 110


@lru_cache(maxsize=None)
def demon_frames(action, size, tint):
    """Un demonio: Jack en un solo color y con la sonrisa encendida."""
    if size != 64:
        return [pygame.transform.scale(frame, (size, size)) for frame in demon_frames(action, 64, tint)]

    def paint(x, y, color):
        if is_mouth(color):
            return SMILE
        light = 0.12 + 0.75 * (3 * color.r + 5 * color.g + 2 * color.b) / 2550
        return tuple(int(c * light) for c in tint)
    return [repaint(frame, paint) for frame in jack(action)]


@lru_cache(maxsize=None)
def smile_frames(action, size):
    """Solo la sonrisa: lo único que se ve de un demonio a oscuras."""
    if size != 64:
        return [pygame.transform.scale(frame, (size, size)) for frame in smile_frames(action, 64)]
    return [repaint(frame, lambda x, y, color: SMILE if is_mouth(color) else (0, 0, 0, 0)) for frame in jack(action)]


@lru_cache(maxsize=None)
def demon_head(tint, alive):
    """La cabeza de un demonio, para contar los que quedan. Si ya no está, solo se ve su sombra."""
    head = demon_frames("idle", 64, tint)[0].subsurface((10, 4, 44, 38)).copy()
    if not alive:
        head.fill((60, 45, 60), special_flags=pygame.BLEND_RGB_MULT)
    return head


@lru_cache(maxsize=8)
def corrupted_frames(action, corruption):
    """Jack después de unas cuantas victorias: 0 es como nuevo y 1, corrompido del todo."""
    if corruption == 0:
        return jack(action)
    spots = [(x, y) for x in range(64) for y in range(64)]
    random.Random(5).shuffle(spots)  # siempre las mismas manchas, para que no bailen
    stained = set(spots[:int(450 * corruption)])

    def paint(x, y, color):
        if (x, y) in stained:
            return (70, 0, 12)
        gray = (color.r + color.g + color.b) // 3
        fade = 0.65 * corruption
        return tuple(int(c * (1 - fade) + gray * tone * fade) for c, tone in ((color.r, 1), (color.g, 0.72), (color.b, 0.82)))
    return [repaint(frame, paint) for frame in jack(action)]
