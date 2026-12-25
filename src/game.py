# src/game.py
import os
import pygame
from src.settings import *
from src.menu import Menu
from src.entities.player import Player
from src.entities.enemy import Enemy
from src.entities.boss import Boss
from src.combat import Combat
from src.rooms import Room
from src.options_menu import OptionsMenu
from src.tutorial import Tutorial
from src.pause_menu import PauseMenu

class Game:
    def __init__(self):
        # Inicialización de Pygame y audio
        pygame.init()
        self.init_audio()
        self.fps = FPS
        self.set_resolution((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("WILDCARD")
        self.clock = pygame.time.Clock()

        # Fondo y color base
        self.current_bg_color = BG_COLOR

        # Menú principal, opciones, tutorial y pausa
        self.menu = Menu()
        self.options_menu = None
        self.tutorial = None
        self.pause_menu = PauseMenu(self)  # Ahora usamos PauseMenu con opciones

        # Jugador y habitación
        self.room = Room()
        self.player = Player(self)

        # Niveles y enemigos
        self.current_level = 1
        self.max_levels = 3
        self.boss_spawned = False
        self.enemies = []
        self.reset_level()

        # Música
        pygame.mixer.music.set_volume(0.5)
        self.play_general_music()

        # Estado del juego
        self.combat = None
        self.combat_enemy = None
        self.game_state = "MENU"  # MENU, TUTORIAL, OPTIONS, PLAYING, COMBAT, PAUSE, GAME_OVER, VICTORY
        self.elapsed_time = 0  # segundos jugados, sin contar las pausas
        self.game_over_button_rect = pygame.Rect(WINDOW_WIDTH//2 - 100, 500, 200, 50)

    # ---- Ventana ----
    def set_resolution(self, size):
        """El juego se pinta siempre a 1280x720 y luego se ajusta a la ventana: así no se corta nada."""
        self.window = pygame.display.set_mode(size)
        self.screen = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT)).convert()

    def mouse_pos(self, pos=None):
        """Pasa la posición del ratón en la ventana a la del juego."""
        x, y = pygame.mouse.get_pos() if pos is None else pos
        width, height = self.window.get_size()
        return x * WINDOW_WIDTH // width, y * WINDOW_HEIGHT // height

    # ---- Música ----
    def init_audio(self):
        """Si el ordenador no tiene sonido, se juega sin música en vez de cerrarse."""
        try:
            pygame.mixer.init()
        except pygame.error:
            os.environ["SDL_AUDIODRIVER"] = "dummy"
            pygame.mixer.init()

    def play_general_music(self):
        pygame.mixer.music.load(ruta("music", "Devastation and Revenge.mp3"))
        pygame.mixer.music.play(-1, fade_ms=1000)

    def play_boss_music(self):
        pygame.mixer.music.load(ruta("music", "Juhani Junkala - Epic Boss Battle [Seamlessly Looping].wav"))
        pygame.mixer.music.play(-1, fade_ms=1000)

    # ---- Bucle principal ----
    def run(self):
        while True:
            self.dt = self.clock.tick(self.fps) / 1000
            self.handle_events()
            self.update()
            self.draw()

    # ---- Eventos ----
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button != 1:  # la rueda y los otros botones no pulsan nada
                    continue
                event = pygame.event.Event(event.type, button=1, pos=self.mouse_pos(event.pos))

            # Pausa con P o ESC (dentro de la pausa manda PauseMenu)
            if self.game_state == "PLAYING" and event.type == pygame.KEYDOWN and event.key in (pygame.K_p, pygame.K_ESCAPE):
                self.game_state = "PAUSE"
                continue

            if self.game_state == "PAUSE":
                self.pause_menu.handle_event(event)
                continue

            # Eventos según estado
            if self.game_state == "MENU" and event.type == pygame.MOUSEBUTTONDOWN:
                for b in self.menu.buttons:
                    if b.rect.collidepoint(event.pos):
                        if b.action == "play":
                            self.game_state = "PLAYING"
                        elif b.action == "tutorial":
                            self.game_state = "TUTORIAL"
                            self.tutorial = Tutorial(self)
                        elif b.action == "options":
                            self.game_state = "OPTIONS"
                            self.options_menu = OptionsMenu(self)
                        elif b.action == "quit":
                            pygame.quit()
                            raise SystemExit

            elif self.game_state == "TUTORIAL":
                self.tutorial.handle_event(event)

            elif self.game_state == "OPTIONS":
                self.options_menu.handle_event(event)

            elif self.game_state == "COMBAT":
                self.combat.handle_events(event)

            elif self.game_state == "GAME_OVER" and event.type == pygame.MOUSEBUTTONDOWN:
                if self.game_over_button_rect.collidepoint(event.pos):
                    self.reset_game()
                    self.game_state = "MENU"

            elif self.game_state == "VICTORY" and event.type == pygame.MOUSEBUTTONDOWN:
                if self.game_over_button_rect.collidepoint(event.pos):
                    self.reset_game()
                    self.game_state = "MENU"

    # ---- Lógica de juego ----
    def update(self):
        if self.game_state in ("PLAYING", "COMBAT"):
            self.elapsed_time += self.dt

        if self.game_state == "PLAYING":
            self.player.update(self.dt)

            # Spawnear jefe cuando no hay enemigos normales
            if not self.enemies and not self.boss_spawned:
                boss = Boss(self.room, self.player.rect.center)
                boss.add_level((self.current_level - 1) * 50)
                self.enemies.append(boss)
                self.boss_spawned = True
                self.play_boss_music()

            # Actualizar y colisionar todos los enemigos
            for e in list(self.enemies):
                e.update(self.player.rect, self.dt)
                if self.player.rect.colliderect(e.rect) and self.game_state != "COMBAT":
                    self.start_combat(e)

        elif self.game_state == "COMBAT":
            self.combat.update(self.dt, self.mouse_pos())
            if self.combat.state == "finished" and self.combat.transition_timer >= 2.0:
                self.end_combat()

    def start_combat(self, enemy):
        self.game_state = "COMBAT"
        self.combat_enemy = enemy
        self.combat = Combat(self.player, enemy, "Jefe" if isinstance(enemy, Boss) else "Enemigo")

    def end_combat(self):
        self.combat = None
        if self.player.health <= 0:  # lo primero: si has perdido, da igual contra quién
            self.end_game("GAME_OVER")
        elif not isinstance(self.combat_enemy, Boss):
            self.enemies.remove(self.combat_enemy)
            self.game_state = "PLAYING"
        elif self.current_level >= self.max_levels:
            self.end_game("VICTORY")
        else:
            self.current_level += 1
            self.reset_level()
            self.game_state = "PLAYING"
            self.play_general_music()

    def end_game(self, state):
        self.game_state = state
        pygame.mixer.music.fadeout(1000)

    # ---- Gestión de niveles ----
    def reset_level(self):
        self.room = Room()
        self.player.go_to_center()
        self.enemies = []
        for _ in range(5):
            e = Enemy(self.room, self.player.rect.center)
            e.add_level((self.current_level - 1) * 10, (self.current_level - 1) * 0.05)
            self.enemies.append(e)
        self.boss_spawned = False

    def reset_game(self):
        self.player.health = self.player.max_health
        self.current_level = 1
        self.reset_level()
        self.elapsed_time = 0
        self.play_general_music()

    # ---- Dibujado ----
    def draw_room(self):
        self.room.draw(self.screen)
        self.player.draw(self.screen)
        for e in self.enemies:
            e.draw(self.screen)

    def draw(self):
        if self.game_state == "MENU":
            for b in self.menu.buttons:
                b.check_hover(self.mouse_pos())
            self.menu.draw(self.screen, self.current_bg_color)

        elif self.game_state == "TUTORIAL":
            self.tutorial.draw(self.screen)

        elif self.game_state == "OPTIONS":
            self.options_menu.draw(self.screen)

        elif self.game_state == "PLAYING":
            self.draw_room()
            font = pygame.font.Font(None, 36)
            lvl = font.render(f"Nivel: {self.current_level}", True, WHITE)
            self.screen.blit(lvl, (20, 20))

        elif self.game_state == "COMBAT":
            self.draw_room()
            self.combat.draw(self.screen)

        elif self.game_state == "PAUSE":
            # Escena congelada
            self.draw_room()
            # Overlay de pausa con opciones
            self.pause_menu.draw(self.screen)

        elif self.game_state == "GAME_OVER":
            self.draw_game_over()

        elif self.game_state == "VICTORY":
            self.draw_victory()

        if self.window.get_size() == self.screen.get_size():
            self.window.blit(self.screen, (0, 0))
        else:
            pygame.transform.smoothscale(self.screen, self.window.get_size(), self.window)
        pygame.display.update()

    def draw_game_over(self):
        self.screen.fill((0, 0, 0))
        f1 = pygame.font.Font(None, 72)
        go = f1.render("GAME OVER", True, WHITE)
        self.screen.blit(go, (WINDOW_WIDTH//2 - go.get_width()//2, 150))
        f2 = pygame.font.Font(None, 36)
        dt = f2.render(f"Duraste: {int(self.elapsed_time)}s", True, WHITE)
        self.screen.blit(dt, (WINDOW_WIDTH//2 - dt.get_width()//2, 250))
        pygame.draw.rect(self.screen, BUTTON_COLOR, self.game_over_button_rect)
        bt = f2.render("Volver al Menú", True, WHITE)
        self.screen.blit(bt, (self.game_over_button_rect.centerx - bt.get_width()//2,
                              self.game_over_button_rect.centery - bt.get_height()//2))

    def draw_victory(self):
        self.screen.fill((0, 0, 0))
        f1 = pygame.font.Font(None, 72)
        vt = f1.render("¡VICTORIA!", True, WHITE)
        self.screen.blit(vt, (WINDOW_WIDTH//2 - vt.get_width()//2, 150))
        f2 = pygame.font.Font(None, 36)
        dt = f2.render(f"Duraste: {int(self.elapsed_time)}s", True, WHITE)
        self.screen.blit(dt, (WINDOW_WIDTH//2 - dt.get_width()//2, 250))
        pygame.draw.rect(self.screen, BUTTON_COLOR, self.game_over_button_rect)
        bt = f2.render("Volver al Menú", True, WHITE)
        self.screen.blit(bt, (self.game_over_button_rect.centerx - bt.get_width()//2,
                              self.game_over_button_rect.centery - bt.get_height()//2))

if __name__ == "__main__":
    Game().run()
