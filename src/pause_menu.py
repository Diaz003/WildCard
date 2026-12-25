# src/pause_menu.py
import pygame
from src.settings import *
from src.options_menu import OptionsMenu
from src.ui import BLOOD, UI, Button, ButtonList, panel, vignette


class PauseMenu:
    def __init__(self, game):
        self.game = game
        center_x, base_y, spacing = WINDOW_WIDTH // 2, 330, 68
        self.list = ButtonList([
            Button("Seguir", center_x - 130, base_y, 260, 52, "resume", BLOOD),
            Button("Opciones", center_x - 130, base_y + spacing, 260, 52, "options"),
            Button("Menú principal", center_x - 130, base_y + 2 * spacing, 260, 52, "menu"),
        ])
        self.buttons = self.list.buttons

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_p, pygame.K_ESCAPE):
            self.game.resume()
            return
        action = self.list.handle_event(event)
        if action == "resume":
            self.game.resume()
        elif action == "options":
            self.game.options_menu = OptionsMenu(self.game, volver_a="PAUSE")
            self.game.game_state = "OPTIONS"
        elif action == "menu":
            # El nivel ya se guardó al empezarlo
            self.game.go_to_menu()

    def draw(self, screen):
        screen.blit(vignette(230, 170), (0, 0))
        screen.blit(panel(420, 400), (WINDOW_WIDTH // 2 - 210, 160))
        UI.write(screen, "Pausa", 96, GOLD, "title", 3, midtop=(WINDOW_WIDTH // 2, 172))
        UI.write(screen, f"Nivel {self.game.current_level}: {self.game.level.name}", 30, self.game.level.color, midtop=(WINDOW_WIDTH // 2, 276))
        self.list.draw(screen, self.game.mouse_pos())
