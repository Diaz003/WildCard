# src/settings.py
from pathlib import Path

# Carpeta del proyecto: así el juego encuentra sus archivos se arranque desde donde se arranque
RAIZ = Path(__file__).resolve().parent.parent

# Configuración general y constantes
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
PLAYER_SPEED = 300  # píxeles/segundo
ENEMY_SPEED = 150

# Colores
RED = (255, 0, 0)
GREEN = (0, 255, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GOLD = (255, 215, 0)
GRAY = (165, 165, 165)
SHADOW = (18, 8, 14)  # la que echan los personajes en el suelo


def ruta(*partes):
    """Ruta completa de algo que está en la carpeta assets."""
    return str(RAIZ.joinpath("assets", *partes))

