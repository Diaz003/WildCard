# src/settings.py
from pathlib import Path

# Carpeta del proyecto: así el juego encuentra sus archivos se arranque desde donde se arranque
RAIZ = Path(__file__).resolve().parent.parent

# Configuración general y constantes
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FPS = 60  # Valor por defecto, configurable en opciones
BG_COLOR = (30, 30, 30)
PLAYER_SPEED = 300  # píxeles/segundo
ENEMY_SPEED = 150

# Colores
RED = (255, 0, 0)
GREEN = (0, 255, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GOLD = (255, 215, 0)
GRAY = (165, 165, 165)
BUTTON_COLOR = (70, 70, 70)
BUTTON_HOVER_COLOR = (100, 100, 100)
BUTTON_OFF_COLOR = (42, 42, 42)


def ruta(*partes):
    """Ruta completa de algo que está en la carpeta assets."""
    return str(RAIZ.joinpath("assets", *partes))


def color_texto(fondo):
    """Letra blanca sobre fondo oscuro y letra oscura sobre fondo claro."""
    return WHITE if sum(fondo) < 380 else BG_COLOR
