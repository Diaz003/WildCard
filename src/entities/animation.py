# src/entities/animation.py

import pygame
import os

class Animation:
    loaded = {}  # cada carpeta se lee del disco una sola vez

    def __init__(self, sprite_folder, frame_duration=0.1):
        self.start(self.load_frames(sprite_folder), frame_duration)

    def start(self, frames, frame_duration):
        self.frames = frames
        self.frame_index = 0
        self.frame_duration = frame_duration
        self.timer = 0.0

    @classmethod
    def load_frames(cls, folder_path):
        if folder_path not in cls.loaded:
            try:
                files = sorted(
                    [f for f in os.listdir(folder_path) if f.endswith('.png')],
                    key=lambda x: int(x.split('_')[-1].split('.')[0])
                )
                if not files:
                    raise FileNotFoundError(f"no hay imágenes en {folder_path}")
                cls.loaded[folder_path] = [
                    pygame.image.load(os.path.join(folder_path, f)).convert_alpha() for f in files
                ]
            except (OSError, ValueError, pygame.error) as e:
                print(f"Error cargando animación: {e}")
                return [pygame.Surface((100, 140))]
        return cls.loaded[folder_path]

    def update(self, dt):
        self.timer += dt
        if self.timer >= self.frame_duration:
            self.timer = 0
            self.frame_index = (self.frame_index + 1) % len(self.frames)

    def get_current_frame(self):
        return self.frames[self.frame_index]

    @classmethod
    def from_surface(cls, surface, frame_duration=0.1):
        instance = cls.__new__(cls)
        instance.start([surface], frame_duration)
        return instance
