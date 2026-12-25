# src/sounds.py

import pygame
from src.settings import ruta

sounds = {}  # cada uno se lee del disco una sola vez


def play_sound(name):
    if name not in sounds:
        sounds[name] = pygame.mixer.Sound(ruta("sfx", f"{name}.wav"))
        sounds[name].set_volume(0.5)
    sounds[name].play()
