# src/game.py
import os
import pygame
from src.settings import *
from src.menu import Menu, Button
from src.entities.player import Player
from src.entities.enemy import Enemy
from src.entities.boss import Boss
from src.entities.cards import card_frames
from src.entities.looks import jack
from src.combat import Combat
from src.levels import LEVELS
from src.rooms import Room
from src.options_menu import OptionsMenu
from src.tutorial import Tutorial
from src.pause_menu import PauseMenu
from src.save import save_game, load_game, delete_game
from src.sounds import play_sound
from src.ui import UI

ROOM_MUSIC = "Devastation and Revenge.mp3"
BOSS_MUSIC = "Juhani Junkala - Epic Boss Battle [Seamlessly Looping].wav"


class Game:
    def __init__(self):
        # Inicialización de Pygame y audio
        pygame.init()
        self.init_audio()
        self.fps = FPS
        pygame.display.set_icon(pygame.image.load(ruta("Characters", "jack", "idle", "0001.png")))
        self.set_resolution((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("WILDCARD")
        self.clock = pygame.time.Clock()

        # Fondo y color base
        self.current_bg_color = BG_COLOR

        # Menú principal, opciones, tutorial y pausa
        self.menu = None
        self.options_menu = None
        self.tutorial = None
        self.pause_menu = PauseMenu(self)  # Ahora usamos PauseMenu con opciones
        self.retry_button = Button("Reintentar", WINDOW_WIDTH//2 - 230, 600, 220, 50, "retry")
        self.menu_button = Button("Volver al Menú", WINDOW_WIDTH//2 + 10, 600, 220, 50, "menu")

        # Niveles y enemigos
        self.current_level = 1
        self.max_levels = len(LEVELS)
        self.wins = 0  # combates ganados: con cada uno Jack se corrompe un poco más
        self.boss_spawned = False
        self.enemies = []
        self.elapsed_time = 0  # segundos jugados, sin contar las pausas

        # Habitación y jugador
        self.room = Room(self.level)
        self.player = Player(self)
        self.level_wild_cards = []  # los comodines con los que entró en este nivel

        # El cartel que se ve al empezar un nivel y cuando sale el jefe
        self.poster = ("", "", "")
        self.poster_time = 0

        # Música
        pygame.mixer.music.set_volume(0.5)
        self.music = None

        # Estado del juego
        self.combat = None
        self.combat_enemy = None
        self.state_before_pause = "PLAYING"
        self.game_state = "MENU"  # MENU, TUTORIAL, OPTIONS, POSTER, PLAYING, COMBAT, PAUSE, GAME_OVER, VICTORY
        self.go_to_menu()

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

    def play_music(self, name):
        if name != self.music:  # si ya está sonando, que no empiece otra vez
            self.music = name
            pygame.mixer.music.load(ruta("music", name))
            pygame.mixer.music.play(-1, fade_ms=1000)

    def stop_music(self):
        self.music = None
        pygame.mixer.music.fadeout(1000)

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
            if self.game_state in ("PLAYING", "COMBAT") and event.type == pygame.KEYDOWN and event.key in (pygame.K_p, pygame.K_ESCAPE):
                self.state_before_pause = self.game_state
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
                            self.new_game()
                        elif b.action == "continue":
                            self.continue_game()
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

            elif self.game_state == "POSTER":
                # El cartel se puede quitar, pero no con el mismo clic que lo ha sacado
                if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN) and self.poster_time > 0.5:
                    self.game_state = "PLAYING"

            elif self.game_state == "COMBAT":
                self.combat.handle_events(event)

            elif self.game_state in ("GAME_OVER", "VICTORY") and event.type == pygame.MOUSEBUTTONDOWN:
                if self.game_state == "GAME_OVER" and self.retry_button.rect.collidepoint(event.pos):
                    self.player.wild_cards = list(self.level_wild_cards)
                    self.start_level()
                elif self.menu_button.rect.collidepoint(event.pos):
                    self.go_to_menu()

    def resume(self):
        """Quita la pausa y deja la partida donde estaba: en la sala o en mitad de una pelea."""
        self.game_state = self.state_before_pause

    # ---- Lógica de juego ----
    def update(self):
        if self.game_state in ("PLAYING", "COMBAT"):
            self.elapsed_time += self.dt

        if self.game_state == "POSTER":
            self.poster_time += self.dt
            if self.poster_time >= 4:
                self.game_state = "PLAYING"

        elif self.game_state == "PLAYING":
            self.player.update(self.dt)
            self.pick_up_wild_cards()

            # Spawnear jefe cuando no hay enemigos normales
            if not self.enemies and not self.boss_spawned:
                self.enemies.append(Boss(self.level, self.room.far_places(self.player.rect.center, 350)[0]))
                self.boss_spawned = True
                self.play_music(BOSS_MUSIC)
                play_sound("boss")
                self.show_poster("Ha salido el jefe", self.level.name.upper(), self.level.boss_rule)
                return

            # Actualizar y colisionar todos los enemigos
            for e in list(self.enemies):
                e.update(self.player.rect, self.dt)
                if self.player.hitbox.colliderect(e.rect) and self.game_state != "COMBAT":
                    self.start_combat(e)

        elif self.game_state == "COMBAT":
            self.combat.update(self.dt, self.mouse_pos())
            if self.combat.state == "finished" and self.combat.transition_timer >= 1.5:
                self.end_combat()

    def pick_up_wild_cards(self):
        for card in list(self.room.wild_cards):
            card.update(self.dt)
            if self.player.hitbox.colliderect(card.rect):
                self.room.wild_cards.remove(card)
                self.player.wild_cards.append(card.name)
                play_sound("wild")

    def start_combat(self, enemy):
        self.game_state = "COMBAT"
        self.combat_enemy = enemy
        self.combat = Combat(self.player, enemy, self.level, isinstance(enemy, Boss))

    def end_combat(self):
        self.combat = None
        if self.player.health <= 0:  # lo primero: si has perdido, da igual contra quién
            self.end_game("GAME_OVER")
        elif not isinstance(self.combat_enemy, Boss):
            self.enemies.remove(self.combat_enemy)
            self.wins += 1
            self.corrupt_jack()
            # Los demás se apartan: así te da tiempo a respirar
            for e, place in zip(self.enemies, self.room.far_places(self.player.rect.center, 350)):
                e.go_to(place)
            self.game_state = "PLAYING"
        elif self.current_level >= self.max_levels:
            delete_game()
            play_sound("win")
            self.end_game("VICTORY")
        else:
            self.current_level += 1
            play_sound("win")
            self.start_level()

    def end_game(self, state):
        self.game_state = state
        self.stop_music()

    # ---- Gestión de niveles ----
    @property
    def level(self):
        return LEVELS[self.current_level - 1]

    def new_game(self):
        self.current_level = 1
        self.elapsed_time = 0
        self.player.wild_cards = []
        self.start_level()

    def continue_game(self):
        saved = load_game(self.max_levels)
        self.current_level = saved["level"]
        self.elapsed_time = saved["seconds"]
        self.player.wild_cards = saved["wild_cards"]
        self.start_level()

    def start_level(self):
        """Cada nivel empieza con Jack curado y se guarda, para poder seguir desde ahí."""
        self.level_wild_cards = list(self.player.wild_cards)
        save_game(self.current_level, self.elapsed_time, self.level_wild_cards)
        self.reset_level()
        self.play_music(ROOM_MUSIC)
        self.show_poster(f"Nivel {self.current_level} de {self.max_levels}", self.level.name.upper(), self.level.rule)

    def reset_level(self):
        self.room = Room(self.level)
        self.player.health = self.player.max_health
        self.player.go_to_center()
        self.enemies = []
        for i, place in enumerate(self.room.far_places(self.player.rect.center, 250)[:self.level.enemies]):
            # En el último nivel vuelven los demonios de los otros cuatro
            color = LEVELS[i].color if self.current_level == self.max_levels else self.level.color
            self.enemies.append(Enemy(self.level, place, color))
        self.boss_spawned = False
        self.wins = sum(level.enemies + 1 for level in LEVELS[:self.current_level - 1])
        self.corrupt_jack()

    def corrupt_jack(self):
        """Llega al último jefe corrompido del todo."""
        fights = sum(level.enemies + 1 for level in LEVELS) - 1
        self.player.set_corruption(self.wins / fights)

    def show_poster(self, *texts):
        self.poster = texts
        self.poster_time = 0
        self.game_state = "POSTER"

    def go_to_menu(self):
        self.menu = Menu(load_game(self.max_levels))
        self.game_state = "MENU"
        self.play_music(ROOM_MUSIC)

    # ---- Dibujado ----
    def draw_room(self):
        self.room.draw(self.screen)
        for e in self.enemies:
            e.draw(self.screen)
        self.player.draw(self.screen)
        self.room.draw_darkness(self.screen, self.player.rect.center)
        # A oscuras todavía brillan los comodines y las sonrisas
        for card in self.room.wild_cards:
            card.draw(self.screen)
        if self.level.dark:
            for e in self.enemies:
                e.draw_smile(self.screen)
        self.draw_hud()

    def draw_combat(self):
        self.room.draw(self.screen)
        self.combat.draw(self.screen)

    def draw_hud(self):
        UI.write(self.screen, f"{self.current_level}. {self.level.name}", 38, self.level.color, midleft=(20, 32))
        UI.health_bar(self.screen, (WINDOW_WIDTH//2 - 130, 36, 260, 14), "Jack", self.player, GREEN)
        left = "Jefe" if self.boss_spawned else f"Demonios: {len(self.enemies)}"
        UI.write(self.screen, left, 38, midright=(WINDOW_WIDTH - 20, 32))
        for i, name in enumerate(self.player.wild_cards):
            self.screen.blit(card_frames(name)[0], (20 + 56 * i, 642))

    def draw(self):
        if self.game_state == "MENU":
            for b in self.menu.buttons:
                b.check_hover(self.mouse_pos())
            self.menu.draw(self.screen, self.current_bg_color)

        elif self.game_state == "TUTORIAL":
            self.tutorial.draw(self.screen)

        elif self.game_state == "OPTIONS":
            self.options_menu.draw(self.screen)

        elif self.game_state == "POSTER":
            self.draw_room()
            self.draw_poster()

        elif self.game_state == "PLAYING":
            self.draw_room()

        elif self.game_state == "COMBAT":
            self.draw_combat()

        elif self.game_state == "PAUSE":
            # Escena congelada
            if self.state_before_pause == "COMBAT":
                self.draw_combat()
            else:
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

    def draw_poster(self):
        band = pygame.Surface((WINDOW_WIDTH, 240), pygame.SRCALPHA)
        band.fill((0, 0, 0, 215))
        self.screen.blit(band, (0, 240))
        small, big, rule = self.poster
        UI.write(self.screen, small, 36, GRAY, center=(WINDOW_WIDTH//2, 285))
        UI.write(self.screen, big, 100, self.level.color, center=(WINDOW_WIDTH//2, 350))
        UI.write(self.screen, rule, 36, center=(WINDOW_WIDTH//2, 420))

    def draw_ending(self, title, color, text, frames, buttons):
        """Lo que tienen en común ganar y perder: el título, Jack en grande y los botones."""
        self.screen.fill(BLACK)
        UI.write(self.screen, title, 90, color, center=(WINDOW_WIDTH//2, 90))
        UI.write(self.screen, text, 36, center=(WINDOW_WIDTH//2, 155))
        frame = pygame.transform.scale(frames[pygame.time.get_ticks() // 130 % len(frames)], (384, 384))
        self.screen.blit(frame, frame.get_rect(center=(WINDOW_WIDTH//2, 380)))
        for button in buttons:
            button.check_hover(self.mouse_pos())
            button.draw(self.screen)

    def draw_game_over(self):
        self.menu_button.rect.x = WINDOW_WIDTH//2 + 10
        self.draw_ending("JACK HA CAÍDO", RED, f"Nivel {self.current_level}: {self.level.name}",
                         self.player.animations["hurt"].frames, (self.retry_button, self.menu_button))

    def draw_victory(self):
        # Redención: Jack vuelve a ser el del principio
        self.menu_button.rect.centerx = WINDOW_WIDTH//2
        minutes, seconds = divmod(int(self.elapsed_time), 60)
        self.draw_ending("REDENCIÓN", GOLD, f"Jack vuelve a ser Jack. Has tardado {minutes} min y {seconds} s",
                         jack("idle"), (self.menu_button,))


if __name__ == "__main__":
    Game().run()
