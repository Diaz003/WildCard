# src/sounds.py

import pygame
from src.settings import ruta

sounds = {}   # cada uno se lee del disco una sola vez
volume = 0.5  # lo cambian las opciones


def set_volume(new_volume):
    global volume
    volume = new_volume
    for sound in sounds.values():
        sound.set_volume(volume)


def play_sound(name):
    if name not in sounds:
        sounds[name] = pygame.mixer.Sound(ruta("sfx", f"{name}.wav"))
        sounds[name].set_volume(volume)
    sounds[name].play()
