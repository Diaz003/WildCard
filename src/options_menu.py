# src/options_menu.py
import pygame
from src.settings import *
from src.menu import Button

class OptionsMenu:
    # Todas con la misma forma (16:9) para que el juego no se deforme
    resolutions = [(1280, 720), (960, 540), (1600, 900)]
    bg_colors = {"Oscuro": BG_COLOR, "Claro": (200, 200, 200)}
    fps_options = [30, 60, 120]

    def __init__(self, game, volver_a="MENU"):
        self.game = game
        self.volver_a = volver_a  # la pantalla desde la que se han abierto las opciones
        self.resolution_button = Button("", WINDOW_WIDTH//2 - 150, 200, 300, 50, "toggle_resolution")
        self.bg_color_button = Button("", WINDOW_WIDTH//2 - 150, 270, 300, 50, "toggle_bg")
        self.fps_button = Button("", WINDOW_WIDTH//2 - 150, 340, 300, 50, "toggle_fps")
        self.back_button = Button("Volver", WINDOW_WIDTH//2 - 100, 410, 200, 50, "back")
        self.buttons = [self.resolution_button, self.bg_color_button, self.fps_button, self.back_button]
        self.update_texts()

    def update_texts(self):
        """Los botones enseñan siempre lo que está puesto de verdad."""
        width, height = self.game.window.get_size()
        self.resolution_button.text = f"Resolución: {width}x{height}"
        name = next(k for k, v in self.bg_colors.items() if v == self.game.current_bg_color)
        self.bg_color_button.text = f"Color Fondo: {name}"
        self.fps_button.text = f"FPS: {self.game.fps}"

    def draw(self, screen):
        screen.fill(self.game.current_bg_color)
        font = pygame.font.Font(None, 72)
        title = font.render("Opciones", True, color_texto(self.game.current_bg_color))
        title_rect = title.get_rect(center=(WINDOW_WIDTH//2, 100))
        screen.blit(title, title_rect)
        for button in self.buttons:
            button.check_hover(self.game.mouse_pos())
            button.draw(screen)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.game_state = self.volver_a
        elif event.type == pygame.MOUSEBUTTONDOWN:
            for button in self.buttons:
                if button.rect.collidepoint(event.pos):
                    if button.action == "toggle_resolution":
                        self.toggle_resolution()
                    elif button.action == "toggle_bg":
                        self.toggle_bg()
                    elif button.action == "toggle_fps":
                        self.toggle_fps()
                    elif button.action == "back":
                        self.game.game_state = self.volver_a

    @staticmethod
    def siguiente(options, current):
        return options[(options.index(current) + 1) % len(options)]

    def toggle_resolution(self):
        self.game.set_resolution(self.siguiente(self.resolutions, self.game.window.get_size()))
        self.update_texts()

    def toggle_bg(self):
        self.game.current_bg_color = self.siguiente(list(self.bg_colors.values()), self.game.current_bg_color)
        self.update_texts()

    def toggle_fps(self):
        self.game.fps = self.siguiente(self.fps_options, self.game.fps)
        self.update_texts()
