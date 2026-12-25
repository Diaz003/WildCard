# src/rooms.py

import math
import random
import pygame
from src.settings import *
from src.entities.cards import FloorCard
from src.levels import WILD_LETTERS

class Room:
    tiles = None  # las imágenes se leen del disco una sola vez

    def __init__(self, level):
        self.level = level
        self.tile_size = 64
        self.load_tiles()
        self.read_plan()
        self.image = self.paint_room()
        self.darkness = self.make_darkness() if level.dark else None

    def load_tiles(self):
        if Room.tiles:
            return
        try:
            floor = pygame.image.load(ruta("Tiles", "floor.png")).convert()
            wall = pygame.image.load(ruta("Tiles", "wall.png")).convert()
            rock = pygame.image.load(ruta("Tiles", "rock.png")).convert_alpha()
        except (pygame.error, FileNotFoundError) as e:
            print(f"Error cargando tiles: {e}")
            floor, wall, rock = self.create_fallback_tiles()
        # El muro y el suelo son la misma piedra: el muro se oscurece para que se distingan
        wall.fill((95, 80, 105), special_flags=pygame.BLEND_RGB_MULT)
        # La roca es más grande que una casilla: se encoge sin deformarla
        rock = rock.subsurface(rock.get_bounding_rect())
        height = self.tile_size * rock.get_height() // rock.get_width()
        rock = pygame.transform.smoothscale(rock, (self.tile_size, height))
        Room.tiles = {'wall': wall, 'floor': floor, 'rock': rock}

    def create_fallback_tiles(self):
        """Crea tiles temporales si no se cargan los archivos"""
        floor = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT)).convert()
        floor.fill((200, 200, 200))   # Blanco roto
        rock = pygame.Surface((64, 64)).convert_alpha()
        rock.fill((80, 80, 80))       # Gris oscuro
        return floor, floor.copy(), rock

    def read_plan(self):
        """Pasa el dibujo del nivel a números: 0 = suelo, 1 = muro, 2 = roca. Las letras son comodines."""
        plan = self.level.room.split()
        self.layout = [[{"#": 1, "o": 2}.get(tile, 0) for tile in row] for row in plan]
        self.width = len(self.layout[0])
        self.height = len(self.layout)
        self.wild_cards = [FloorCard(WILD_LETTERS[tile], self.tile_rect(x, y).center)
                           for y, row in enumerate(plan) for x, tile in enumerate(row) if tile in WILD_LETTERS]

    def tile_rect(self, x, y):
        return pygame.Rect(x * self.tile_size, y * self.tile_size, self.tile_size, self.tile_size)

    def collides(self, rect):
        """True si el rectángulo toca un muro o una roca."""
        size = self.tile_size
        for y in range(rect.top // size, (rect.bottom - 1) // size + 1):
            for x in range(rect.left // size, (rect.right - 1) // size + 1):
                inside = 0 <= x < self.width and 0 <= y < self.height
                if not inside or self.layout[y][x] != 0:
                    return True
        return False

    def far_places(self, point, distance):
        """Las casillas de suelo que quedan lejos de ese punto, revueltas."""
        floor = [self.tile_rect(x, y).center for y in range(self.height) for x in range(self.width) if self.layout[y][x] == 0]
        places = [center for center in floor if math.dist(center, point) > distance]
        random.shuffle(places)
        return places

    def paint_room(self):
        """Pinta la sala una vez; luego solo hay que copiarla en cada fotograma."""
        image = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT)).convert()
        image.blit(self.tiles['wall'], (0, 0))
        for y in range(self.height):
            for x in range(self.width):
                if self.layout[y][x] != 1:
                    rect = self.tile_rect(x, y)
                    image.blit(self.tiles['floor'], rect, rect)
        for y in range(self.height):
            for x in range(self.width):
                if self.layout[y][x] == 2:
                    rock = self.tiles['rock']
                    image.blit(rock, rock.get_rect(midbottom=self.tile_rect(x, y).midbottom))
        # Toda la sala coge algo del color de su nivel
        image.fill([110 + c * 145 // 255 for c in self.level.color], special_flags=pygame.BLEND_RGB_MULT)
        return image

    def make_darkness(self):
        """Un velo negro con un hueco de luz en medio. Mide el doble que la pantalla para poder moverlo con Jack."""
        veil = pygame.Surface((WINDOW_WIDTH * 2, WINDOW_HEIGHT * 2), pygame.SRCALPHA)
        veil.fill((4, 6, 18, 244))
        for radius in range(250, 0, -5):
            pygame.draw.circle(veil, (4, 6, 18, int(244 * (radius / 250) ** 2)), (WINDOW_WIDTH, WINDOW_HEIGHT), radius)
        return veil

    def draw(self, screen):
        screen.blit(self.image, (0, 0))

    def draw_darkness(self, screen, light):
        """Todo a oscuras menos lo que rodea a la luz, que la lleva Jack."""
        if self.darkness:
            screen.blit(self.darkness, (light[0] - WINDOW_WIDTH, light[1] - WINDOW_HEIGHT))
