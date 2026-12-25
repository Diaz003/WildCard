# src/ui.py
"""Las piezas de la interfaz: letras, losas de piedra, botones, barras e iconos."""

import random
from functools import lru_cache
import pygame
from src.settings import *
from src.sounds import play_sound

# Dos letras pixeladas: una para leer y otra para los títulos
FONTS = {"text": "Jersey10-Regular.ttf", "title": "Jacquard12-Regular.ttf"}

# Cada material es luz, color y sombra: la piedra de las salas y los colores de las cartas
STONE = ((114, 114, 114), (73, 73, 73), (41, 41, 41))
BLOOD = ((229, 60, 50), (150, 8, 8), (79, 0, 0))
VEIN = ((70, 145, 255), (0, 76, 183), (0, 36, 90))
MOSS = ((130, 210, 95), (45, 125, 55), (18, 62, 36))
OFF = ((62, 58, 64), (44, 40, 46), (30, 26, 32))
KEY = ((255, 255, 255), (206, 206, 206), (134, 134, 134))
MORTAR = (23, 4, 12)
CREAM = (255, 240, 214)


@lru_cache(maxsize=None)
def font(size, kind="text"):
    return pygame.font.Font(ruta("fonts", FONTS[kind]), size)


@lru_cache(maxsize=600)
def text_image(text, size, color, kind="text", border=0):
    """El texto ya pintado. Con borde se lee encima de cualquier dibujo."""
    if kind == "title":  # las mayúsculas de esta letra se confunden unas con otras
        text = text.lower()
    letters = font(size, kind).render(text, False, color)
    if not border:
        return letters
    image = pygame.Surface((letters.get_width() + 2 * border, letters.get_height() + 3 * border), pygame.SRCALPHA)
    shadow = font(size, kind).render(text, False, BLACK)
    for x in (0, border, 2 * border):
        for y in (0, border, 2 * border, 3 * border):  # abajo, uno más: hace de sombra
            image.blit(shadow, (x, y))
    image.blit(letters, (border, border))
    return image


@lru_cache(maxsize=None)
def icon(name, faded=False):
    image = pygame.transform.scale2x(pygame.image.load(ruta("UI", f"{name}.png")).convert_alpha())
    image.set_alpha(80 if faded else 255)
    return image


@lru_cache(maxsize=None)
def heart():
    """El corazón de las cartas, recortado: es la vida de Jack."""
    card = pygame.image.load(ruta("Cartas", "PNG", "Corazón", "A", "0001.png")).convert_alpha()
    cut = card.subsurface((11, 22, 23, 21)).copy()
    # Fuera lo que no es corazón: lo que queda por fuera de su borde negro
    for y in range(cut.get_height()):
        row = [x for x in range(cut.get_width()) if cut.get_at((x, y))[:3] == BLACK]
        for x in range(cut.get_width()):
            if not row or x < row[0] or x > row[-1]:
                cut.set_at((x, y), (0, 0, 0, 0))
    return pygame.transform.scale_by(cut, 2)


@lru_cache(maxsize=None)
def slab(width, height, material=STONE):
    """Una losa como las piedras de las salas. Se dibuja pequeña y se dobla, para que el píxel sea igual de gordo."""
    light, base, dark = material
    w, h = width // 2, height // 2
    dice = random.Random(w * 1000 + h)
    image = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(image, BLACK, (0, 0, w, h), border_radius=3)
    pygame.draw.rect(image, base, (1, 1, w - 2, h - 2), border_radius=2)
    for y, color, deep in ((1, light, (1, 1, 2)), (h - 2, dark, (2, 2, 3))):  # luz arriba y sombra abajo, a bocados
        x = 3
        while x < w - 3:
            step = min(dice.randint(3, 10), w - 3 - x)
            thick = dice.choice(deep)
            pygame.draw.rect(image, color, (x, y if y == 1 else y - thick + 1, step, thick))
            x += step
    pygame.draw.line(image, dark, (w - 2, 3), (w - 2, h - 4))
    pygame.draw.line(image, light, (1, 3), (1, h // 2))
    for _ in range(w * h // 110):  # motas
        image.set_at((dice.randrange(3, w - 3), dice.randrange(4, h - 4)), dice.choice((light, dark)))
    return pygame.transform.scale(image, (w * 2, h * 2))


@lru_cache(maxsize=None)
def panel(width, height):
    """Un marco de piedra con el fondo oscuro, para leer dentro."""
    image = slab(width, height).copy()
    hole = pygame.Rect(0, 0, width, height).inflate(-20, -20)
    pygame.draw.rect(image, BLACK, hole.inflate(4, 4), border_radius=4)
    pygame.draw.rect(image, MORTAR, hole)
    return image


@lru_cache(maxsize=None)
def vignette(strength, middle=0, color=(8, 2, 6)):
    """Sombra que se cierra hacia los bordes. middle es lo oscuro que queda el centro."""
    small = pygame.Surface((WINDOW_WIDTH // 8, WINDOW_HEIGHT // 8), pygame.SRCALPHA)
    w, h = small.get_size()
    for y in range(h):
        for x in range(w):
            far = ((x / w - 0.5) ** 2 + (y / h - 0.5) ** 2) * 2
            small.set_at((x, y), (*color, int(middle + (strength - middle) * min(1, far) ** 0.8)))
    return pygame.transform.smoothscale(small, (WINDOW_WIDTH, WINDOW_HEIGHT))


class UI:
    """Lo que se usa en todas las pantallas."""

    @staticmethod
    def write(screen, text, size, color=WHITE, kind="text", border=0, **place):
        """Escribe un texto. El sitio se dice como en un Rect: center=(x, y), topleft=(x, y)..."""
        image = text_image(text, size, tuple(color), kind, border)
        rect = image.get_rect(**place)
        screen.blit(image, rect)
        return rect

    @staticmethod
    def health_bar(screen, rect, fighter, shown, color):
        """La vida que queda y, en claro, la que se acaba de ir."""
        rect = pygame.Rect(rect)
        pygame.draw.rect(screen, BLACK, rect.inflate(8, 8), border_radius=4)
        pygame.draw.rect(screen, (52, 34, 44), rect)
        for amount, tone in ((shown, CREAM), (min(shown, fighter.health), color)):
            part = pygame.Rect(rect.topleft, (int(rect.width * amount / fighter.max_health) // 2 * 2, rect.height))
            pygame.draw.rect(screen, tone, part)
        lit = pygame.Rect(rect.topleft, (part.width, 4))  # un brillo arriba y una sombra abajo
        pygame.draw.rect(screen, [min(255, c + 60) for c in color], lit)
        pygame.draw.rect(screen, [c * 2 // 3 for c in color], lit.move(0, rect.height - 4))
        UI.write(screen, f"{round(shown)}/{fighter.max_health}", 20, WHITE, border=2, center=rect.center)

    @staticmethod
    def note(screen, name, text, color=WHITE, size=30, **place):
        """Un icono y su texto al lado."""
        drawing = icon(name)
        image = text_image(text, size, tuple(color), "text", 2)
        rect = pygame.Rect(0, 0, drawing.get_width() + 8 + image.get_width(), max(drawing.get_height(), image.get_height()))
        for side, value in place.items():
            setattr(rect, side, value)
        screen.blit(drawing, drawing.get_rect(midleft=rect.midleft))
        screen.blit(image, image.get_rect(midright=rect.midright))
        return rect

    @staticmethod
    def key(screen, name, times=1, **place):
        """Una tecla."""
        width = max(28, font(20).size(name)[0] + 14)
        image = pygame.transform.scale_by(slab(width // 2 * 2, 28, KEY), times)
        rect = image.get_rect(**place)
        screen.blit(image, rect)
        UI.write(screen, name, 20 * times, (30, 20, 28), center=(rect.centerx + times, rect.centery - times))
        return rect


class Button:
    """Un botón de piedra. Se levanta al pasar por encima, y apagado no se puede pulsar."""

    def __init__(self, text, x, y, width, height, action=None, material=STONE, icon=None, key=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.material = material
        self.icon = icon
        self.key = key  # la tecla que hace lo mismo
        self.hovered = False
        self.enabled = True

    def check_hover(self, mouse_pos):
        was = self.hovered
        self.hovered = self.enabled and self.rect.collidepoint(mouse_pos)
        if self.hovered and not was:
            play_sound("tick")

    def draw(self, screen):
        rect = self.rect.move(0, -4 if self.hovered else 0)
        if self.hovered:  # la luz de detrás
            pygame.draw.rect(screen, GOLD, rect.inflate(8, 8), border_radius=8)
        screen.blit(slab(*self.rect.size, self.material if self.enabled else OFF), rect)
        color = GOLD if self.hovered else CREAM if self.enabled else (120, 112, 122)
        words = text_image(self.text, 30, color, "text", 2 if self.enabled else 0)
        drawing = icon(self.icon, not self.enabled) if self.icon else None
        cap = 34 if self.key else 0
        width = words.get_width() + (drawing.get_width() + 8 if drawing else 0)
        x = rect.x + (rect.width - cap - width) // 2
        if drawing:
            screen.blit(drawing, drawing.get_rect(midleft=(x, rect.centery)))
            x += drawing.get_width() + 8
        screen.blit(words, words.get_rect(midleft=(x, rect.centery + 1)))
        if self.key and self.enabled:
            UI.key(screen, self.key, midright=(rect.right - 8, rect.centery))


class ButtonList:
    """Un grupo de botones que se maneja con el ratón o con las flechas e INTRO."""

    def __init__(self, buttons):
        self.buttons = buttons
        self.current = None  # el elegido con el teclado
        self.mouse = None

    def handle_event(self, event):
        """Devuelve la acción del botón que se ha pulsado, o None."""
        if event.type == pygame.MOUSEBUTTONDOWN:
            for button in self.buttons:
                if button.enabled and button.rect.collidepoint(event.pos):
                    play_sound("card")
                    return button.action
        elif event.type == pygame.KEYDOWN:
            step = {pygame.K_DOWN: 1, pygame.K_s: 1, pygame.K_RIGHT: 1, pygame.K_d: 1,
                    pygame.K_UP: -1, pygame.K_w: -1, pygame.K_LEFT: -1, pygame.K_a: -1}.get(event.key)
            if step:
                first = 0 if step > 0 else -1
                self.current = first if self.current is None else self.current + step
                self.current %= len(self.buttons)
                play_sound("tick")
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and self.current is not None:
                play_sound("card")
                return self.buttons[self.current].action
        return None

    def draw(self, screen, mouse_pos):
        if mouse_pos != self.mouse:  # si se mueve el ratón, manda el ratón
            if self.mouse is not None:
                self.current = None
            self.mouse = mouse_pos
        for i, button in enumerate(self.buttons):
            if self.current is None:
                button.check_hover(mouse_pos)
            else:
                button.hovered = i == self.current
            button.draw(screen)
