# src/rooms.py

import pygame
import random
from src.settings import *

class Room:
    tiles = None  # las imágenes se leen del disco una sola vez

    def __init__(self):
        self.tile_size = 64
        self.load_tiles()
        self.generate_room()
        self.image = self.paint_room()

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

    def generate_room(self):
        self.width = WINDOW_WIDTH // self.tile_size
        self.height = WINDOW_HEIGHT // self.tile_size

        # Mapa básico (0 = suelo, 1 = muro, 2 = roca)
        self.layout = [[0 for _ in range(self.width)] for _ in range(self.height)]

        # Bordes
        for x in range(self.width):
            self.layout[0][x] = 1
            self.layout[-1][x] = 1
        for y in range(self.height):
            self.layout[y][0] = 1
            self.layout[y][-1] = 1

        # Rocas aleatorias, nunca en el centro: ahí empieza el jugador y se quedaría atrapado
        start = pygame.Rect(0, 0, self.tile_size * 3, self.tile_size * 3)
        start.center = (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
        for _ in range(random.randint(5, 10)):
            x, y = random.randint(1, self.width-2), random.randint(1, self.height-2)
            if not start.colliderect(self.tile_rect(x, y)):
                self.layout[y][x] = 2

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
        return image

    def draw(self, screen):
        screen.blit(self.image, (0, 0))
