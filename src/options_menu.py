# src/options_menu.py
import pygame
from src.settings import *
from src.levels import LEVELS
from src.save import save_options
from src.sounds import play_sound
from src.ui import CREAM, UI, Button, ButtonList, panel

MIDDLE = WINDOW_WIDTH // 2


class OptionsMenu:
    # Todas con la misma forma (16:9) para que el juego no se deforme
    resolutions = [(1280, 720), (960, 540), (1600, 900)]
    fps_options = [30, 60, 120]
    STEPS = 10  # los cuadraditos del volumen

    def __init__(self, game, volver_a="MENU"):
        self.game = game
        self.volver_a = volver_a  # la pantalla desde la que se han abierto las opciones
        names = ("music", "sounds", "fullscreen", "resolution", "fps", "background", "back")
        self.buttons = [Button("", MIDDLE - 260, 172 + 64 * i, 520, 52, name) for i, name in enumerate(names)]
        self.buttons[-1] = Button("Volver", MIDDLE - 100, 172 + 64 * 6 + 10, 200, 52, "back")
        self.list = ButtonList(self.buttons)

    @property
    def values(self):
        """Lo que está puesto de verdad."""
        options = self.game.options
        width, height = options["resolution"]
        return {
            "music": ("Música", options["music"]), "sounds": ("Efectos", options["sounds"]),
            "fullscreen": ("Pantalla completa", "Sí" if options["fullscreen"] else "No"),
            "resolution": ("Ventana", f"{width} x {height}"), "fps": ("Fotogramas por segundo", str(options["fps"])),
            "background": ("Sala del menú", LEVELS[options["background"]].name),
        }

    def draw(self, screen):
        self.game.draw_back(screen)
        screen.blit(panel(620, 600), (MIDDLE - 310, 60))
        UI.write(screen, "Opciones", 84, GOLD, "title", 3, midtop=(MIDDLE, 78))
        self.list.draw(screen, self.game.mouse_pos())
        for button in self.buttons[:-1]:
            name, value = self.values[button.action]
            rect = button.rect.move(0, -4 if button.hovered else 0)
            UI.write(screen, name, 30, GOLD if button.hovered else CREAM, border=2, midleft=(rect.x + 24, rect.centery + 1))
            if isinstance(value, int):
                for i in range(self.STEPS):
                    pygame.draw.rect(screen, BLACK, (*self.step_place(rect, i), 18, 24))
                    pygame.draw.rect(screen, GOLD if i < value else (62, 52, 60), (*self.step_place(rect, i), 14, 20))
            else:
                UI.write(screen, value, 30, WHITE, border=2, midright=(rect.right - 24, rect.centery + 1))

    def step_place(self, rect, i):
        return rect.right - 24 - 22 * (self.STEPS - i), rect.centery - 10

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.close()
            return
        action = self.list.handle_event(event)
        options = self.game.options
        if action == "back":
            self.close()
        elif action in ("music", "sounds"):
            if event.type == pygame.MOUSEBUTTONDOWN:  # se pone el cuadradito que se pulse
                button = self.buttons[0 if action == "music" else 1]
                x = event.pos[0] - self.step_place(button.rect, 0)[0]
                options[action] = max(0, min(self.STEPS, x // 22 + 1))
            else:
                options[action] = (options[action] + 1) % (self.STEPS + 1)
            self.game.apply_volume()
            play_sound("wild")
        elif action == "fullscreen":
            self.game.toggle_fullscreen()
        elif action == "resolution":
            options["resolution"] = self.siguiente(self.resolutions, tuple(options["resolution"]))
            options["fullscreen"] = False
            self.game.open_window()
        elif action == "fps":
            options["fps"] = self.siguiente(self.fps_options, options["fps"])
        elif action == "background":
            options["background"] = (options["background"] + 1) % len(LEVELS)

    def close(self):
        save_options(self.game.options)
        self.game.game_state = self.volver_a

    @staticmethod
    def siguiente(options, current):
        return options[(options.index(current) + 1) % len(options)] if current in options else options[0]
