# src/save.py
"""Guarda por qué nivel vas y las opciones, para poder seguir otro día."""

import json
from pathlib import Path
import pygame
from src.deck import WILD_CARDS

# Las opciones de fábrica. El volumen va de 0 a 10, la sala del menú es el número de su nivel y el récord va en segundos
OPTIONS = {"music": 6, "sounds": 7, "fullscreen": False, "resolution": [1280, 720], "fps": 60, "background": 0, "record": 0}


def save_file():
    # La carpeta de datos del usuario, que cambia según sea Windows, Mac o Linux
    return Path(pygame.system.get_pref_path("Diaz003", "WildCard")) / "partida.json"


def options_file():
    return save_file().with_name("opciones.json")


def save_game(level, seconds, wild_cards, best=None):
    try:
        data = {"level": level, "seconds": int(seconds), "wild_cards": wild_cards, "best": best}
        save_file().write_text(json.dumps(data), encoding="utf-8")
    except (OSError, pygame.error) as e:  # sin sitio o sin permiso: se juega igual, pero no se guarda
        print(f"No se ha podido guardar la partida: {e}")


def load_game(max_level):
    """Lo que hay guardado, o None si no hay nada que sirva."""
    try:
        data = json.loads(save_file().read_text(encoding="utf-8"))
        level, seconds = int(data["level"]), int(data["seconds"])
        wild_cards = [name for name in data["wild_cards"] if name in WILD_CARDS]
        best = data.get("best")  # las partidas de antes no la llevan
        best = (str(best[0]), int(best[1])) if best else None
    except (OSError, pygame.error, ValueError, KeyError, TypeError, IndexError):  # no existe o está estropeado
        return None
    if 1 < level <= max_level and seconds >= 0:
        return {"level": level, "seconds": seconds, "wild_cards": wild_cards, "best": best}
    return None


def delete_game():
    try:
        save_file().unlink(missing_ok=True)
    except (OSError, pygame.error) as e:
        print(f"No se ha podido borrar la partida: {e}")


def save_options(options):
    try:
        options_file().write_text(json.dumps(options), encoding="utf-8")
    except (OSError, pygame.error) as e:
        print(f"No se han podido guardar las opciones: {e}")


def load_options(backgrounds):
    """Las opciones guardadas. Lo que falte o no tenga sentido se queda como de fábrica."""
    options = dict(OPTIONS)
    try:
        data = json.loads(options_file().read_text(encoding="utf-8"))
        saved = {name: data[name] for name in OPTIONS if type(data.get(name)) is type(OPTIONS[name])}
    except (OSError, pygame.error, ValueError, AttributeError):
        return options
    good = {"music": range(11), "sounds": range(11), "fps": (30, 60, 120), "background": range(backgrounds),
            "resolution": ([1280, 720], [960, 540], [1600, 900]), "fullscreen": (True, False), "record": range(10**6)}
    options.update({name: value for name, value in saved.items() if value in good[name]})
    return options
