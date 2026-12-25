# src/save.py
"""Guarda por qué nivel vas, para poder seguir otro día."""

import json
from pathlib import Path
import pygame
from src.deck import WILD_CARDS


def save_file():
    # La carpeta de datos del usuario, que cambia según sea Windows, Mac o Linux
    return Path(pygame.system.get_pref_path("Diaz003", "WildCard")) / "partida.json"


def save_game(level, seconds, wild_cards):
    try:
        save_file().write_text(json.dumps({"level": level, "seconds": int(seconds), "wild_cards": wild_cards}), encoding="utf-8")
    except (OSError, pygame.error) as e:  # sin sitio o sin permiso: se juega igual, pero no se guarda
        print(f"No se ha podido guardar la partida: {e}")


def load_game(max_level):
    """Lo que hay guardado, o None si no hay nada que sirva."""
    try:
        data = json.loads(save_file().read_text(encoding="utf-8"))
        level, seconds = int(data["level"]), int(data["seconds"])
        wild_cards = [name for name in data["wild_cards"] if name in WILD_CARDS]
    except (OSError, pygame.error, ValueError, KeyError, TypeError):  # no existe o está estropeado
        return None
    if 1 < level <= max_level and seconds >= 0:
        return {"level": level, "seconds": seconds, "wild_cards": wild_cards}
    return None


def delete_game():
    try:
        save_file().unlink(missing_ok=True)
    except (OSError, pygame.error) as e:
        print(f"No se ha podido borrar la partida: {e}")
