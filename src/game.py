# src/game.py
import math
import os
import pygame
from src.settings import *
from src.menu import Menu
from src.effects import Curtain
from src.entities.player import Player
from src.entities.enemy import Enemy
from src.entities.boss import Boss
from src.entities.cards import card_frames
from src.entities.looks import demon_frames, demon_head, jack
from src.combat import LIFE, Combat
from src.levels import LEVELS
from src.rooms import Room
from src.options_menu import OptionsMenu
from src.tutorial import Tutorial
from src.pause_menu import PauseMenu
from src.save import save_game, load_game, delete_game, load_options, save_options
from src.sounds import play_sound, set_volume
from src.ui import BLOOD, CREAM, MORTAR, UI, Button, ButtonList, heart, icon, panel, vignette

ROOM_MUSIC = "Devastation and Revenge.mp3"
BOSS_MUSIC = "Juhani Junkala - Epic Boss Battle [Seamlessly Looping].wav"


class Game:
    def __init__(self):
        # Inicialización de Pygame y audio
        pygame.init()
        self.init_audio()
        self.options = load_options(len(LEVELS))
        pygame.display.set_icon(pygame.image.load(ruta("Characters", "jack", "idle", "0001.png")))
        self.open_window()
        pygame.display.set_caption("WILDCARD")
        self.clock = pygame.time.Clock()
        self.dt = 0

        # Menú principal, opciones, tutorial y pausa
        self.menu = None
        self.options_menu = None
        self.tutorial = None
        self.pause_menu = PauseMenu(self)  # Ahora usamos PauseMenu con opciones
        self.retry_button = Button("Reintentar", 664, 560, 230, 52, "retry", BLOOD)
        self.menu_button = Button("Menú principal", 912, 560, 230, 52, "menu")
        self.end_buttons = {"GAME_OVER": ButtonList([self.retry_button, self.menu_button]), "VICTORY": ButtonList([self.menu_button])}
        self.curtain = Curtain()
        self.backs = {}  # los fondos de los menús, ya pintados

        # Niveles y enemigos
        self.current_level = 1
        self.max_levels = len(LEVELS)
        self.wins = 0  # combates ganados: con cada uno Jack se corrompe un poco más
        self.boss_spawned = False
        self.enemies = []
        self.demon_colors = []
        self.elapsed_time = 0  # segundos jugados, sin contar las pausas

        # Habitación y jugador
        self.room = Room(self.level)
        self.player = Player(self)
        self.level_wild_cards = []  # los comodines con los que entró en este nivel

        # El cartel que se ve al empezar un nivel y cuando sale el jefe
        self.poster = ("", "", "")
        self.poster_time = 0

        # Música
        self.apply_volume()
        self.music = None

        # Estado del juego
        self.combat = None
        self.combat_enemy = None
        self.state_before_pause = "PLAYING"
        self.game_state = "MENU"  # MENU, TUTORIAL, OPTIONS, POSTER, PLAYING, COMBAT, PAUSE, GAME_OVER, VICTORY
        self.go_to_menu()

    # ---- Ventana ----
    def open_window(self):
        """El juego se pinta siempre a 1280x720 y luego se ajusta a la ventana: así no se corta nada."""
        if self.options["fullscreen"]:
            self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.window = pygame.display.set_mode(self.options["resolution"])
        self.screen = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT)).convert()
        # Dónde cae dentro de la ventana: si no es 16:9, quedan bandas negras
        width, height = self.window.get_size()
        scale = min(width / WINDOW_WIDTH, height / WINDOW_HEIGHT)
        self.view = pygame.Rect(0, 0, round(WINDOW_WIDTH * scale), round(WINDOW_HEIGHT * scale))
        self.view.center = self.window.get_rect().center

    def toggle_fullscreen(self):
        self.options["fullscreen"] = not self.options["fullscreen"]
        self.open_window()
        save_options(self.options)

    def mouse_pos(self, pos=None):
        """Pasa la posición del ratón en la ventana a la del juego."""
        x, y = pygame.mouse.get_pos() if pos is None else pos
        return (x - self.view.x) * WINDOW_WIDTH // self.view.width, (y - self.view.y) * WINDOW_HEIGHT // self.view.height

    # ---- Música ----
    def init_audio(self):
        """Si el ordenador no tiene sonido, se juega sin música en vez de cerrarse."""
        try:
            pygame.mixer.init()
        except pygame.error:
            os.environ["SDL_AUDIODRIVER"] = "dummy"
            pygame.mixer.init()

    def apply_volume(self):
        pygame.mixer.music.set_volume(self.options["music"] / 12)
        set_volume(self.options["sounds"] / 12)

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
            self.dt = min(0.05, self.clock.tick(self.options["fps"]) / 1000)
            self.handle_events()
            self.update()
            self.draw()

    def quit(self):
        pygame.quit()
        raise SystemExit

    # ---- Eventos ----
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button != 1:  # la rueda y los otros botones no pulsan nada
                    continue
                event = pygame.event.Event(event.type, button=1, pos=self.mouse_pos(event.pos))

            if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                self.toggle_fullscreen()
                continue

            if self.curtain.closing:  # mientras se cierra la cortina no se toca nada
                continue

            # Pausa con P o ESC (dentro de la pausa manda PauseMenu)
            if self.game_state in ("PLAYING", "COMBAT") and event.type == pygame.KEYDOWN and event.key in (pygame.K_p, pygame.K_ESCAPE):
                self.state_before_pause = self.game_state
                self.game_state = "PAUSE"
                play_sound("card")
                continue

            # Eventos según estado
            if self.game_state == "PAUSE":
                self.pause_menu.handle_event(event)

            elif self.game_state == "MENU":
                action = self.menu.handle_event(event)
                if action == "play":
                    self.curtain.run(self.new_game)
                elif action == "continue":
                    self.curtain.run(self.continue_game)
                elif action == "tutorial":
                    self.game_state = "TUTORIAL"
                    self.tutorial = Tutorial(self)
                elif action == "options":
                    self.game_state = "OPTIONS"
                    self.options_menu = OptionsMenu(self)
                elif action == "quit":
                    self.quit()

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

            elif self.game_state in self.end_buttons:
                action = self.end_buttons[self.game_state].handle_event(event)
                if action == "retry":
                    self.curtain.run(self.retry_level)
                elif action == "menu":
                    self.curtain.run(self.go_to_menu)

    def resume(self):
        """Quita la pausa y deja la partida donde estaba: en la sala o en mitad de una pelea."""
        self.game_state = self.state_before_pause

    # ---- Lógica de juego ----
    def update(self):
        self.curtain.update(self.dt)
        if self.curtain.closing:
            return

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
                self.show_poster("Ha salido el jefe", self.level.name, self.level.boss_rule)
                return

            # Actualizar y colisionar todos los enemigos
            for e in list(self.enemies):
                e.update(self.player.rect, self.dt)
                if self.player.hitbox.colliderect(e.rect) and not self.curtain.closing:
                    play_sound("hurt")
                    self.curtain.run(lambda enemy=e: self.start_combat(enemy))

        elif self.game_state == "COMBAT":
            self.combat.update(self.dt, self.mouse_pos())
            if self.combat.state == "finished" and self.combat.transition_timer >= 1.1:
                self.curtain.run(self.end_combat)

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
        self.new_record = False
        if state == "VICTORY" and not 0 < self.options["record"] <= self.elapsed_time:
            self.new_record = True
            self.options["record"] = int(self.elapsed_time)
            save_options(self.options)

    # ---- Gestión de niveles ----
    @property
    def level(self):
        return LEVELS[self.current_level - 1]

    def new_game(self):
        self.current_level = 1
        self.elapsed_time = 0
        self.player.wild_cards = []
        self.player.best = None
        self.start_level()

    def continue_game(self):
        saved = load_game(self.max_levels)
        self.current_level = saved["level"]
        self.elapsed_time = saved["seconds"]
        self.player.wild_cards = saved["wild_cards"]
        self.player.best = saved["best"]
        self.start_level()

    def retry_level(self):
        self.player.wild_cards = list(self.level_wild_cards)
        self.start_level()

    def start_level(self):
        """Cada nivel empieza con Jack curado y se guarda, para poder seguir desde ahí."""
        self.level_wild_cards = list(self.player.wild_cards)
        save_game(self.current_level, self.elapsed_time, self.level_wild_cards, self.player.best)
        self.reset_level()
        self.play_music(ROOM_MUSIC)
        self.show_poster(f"Nivel {self.current_level} de {self.max_levels}", self.level.name, self.level.rule)

    def reset_level(self):
        self.room = Room(self.level)
        self.player.health = self.player.max_health
        self.player.go_to_center()
        self.enemies = []
        for i, place in enumerate(self.room.far_places(self.player.rect.center, 250)[:self.level.enemies]):
            # En el último nivel vuelven los demonios de los otros cuatro
            color = LEVELS[i].color if self.current_level == self.max_levels else self.level.color
            self.enemies.append(Enemy(self.level, place, color))
        self.demon_colors = [e.color for e in self.enemies]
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
    def draw_back(self, screen, level=None):
        """El fondo de los menús: una sala vacía, en penumbra."""
        level = level or LEVELS[self.options["background"]]
        if level.name not in self.backs:
            back = Room(level).image.copy()
            back.blit(vignette(245, 95), (0, 0))
            self.backs[level.name] = back
        screen.blit(self.backs[level.name], (0, 0))

    def draw_room(self):
        self.room.draw(self.screen)
        for e in self.enemies:
            e.draw(self.screen)
        self.player.draw(self.screen)
        if self.level.dark:
            self.room.draw_darkness(self.screen, self.player.rect.center)
        else:
            self.screen.blit(vignette(110), (0, 0))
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
        self.screen.blit(heart(), (16, 10))
        UI.health_bar(self.screen, (76, 22, 260, 20), self.player, self.player.health, LIFE)
        UI.write(self.screen, self.level.name, 48, self.level.color, "title", 3, center=(WINDOW_WIDTH//2, 32))
        # Los que quedan, encendidos. El último, con corona, es el jefe
        left = [e.color for e in self.enemies if not isinstance(e, Boss)]
        x = WINDOW_WIDTH - 60
        for i, color in enumerate([self.level.color] + self.demon_colors[::-1]):
            boss = i == 0
            alive = self.boss_spawned if boss else color in left
            if alive and not boss:
                left.remove(color)
            self.screen.blit(demon_head(color, alive), (x, 18 if boss else 12))
            if boss:
                crown = icon("corona").copy()
                crown.set_alpha(255 if alive else 90)
                self.screen.blit(crown, (x + 9, 1))
            x -= 62 if boss else 48
        for i, name in enumerate(self.player.wild_cards):
            self.screen.blit(card_frames(name)[0], (16 + 52 * i, 652))

    def draw(self):
        if self.game_state == "MENU":
            self.draw_back(self.screen)
            self.menu.draw(self.screen, self.mouse_pos())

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

        self.curtain.draw(self.screen)
        if self.window.get_size() == self.screen.get_size():
            self.window.blit(self.screen, (0, 0))
        elif self.view.size == self.window.get_size():
            pygame.transform.smoothscale(self.screen, self.view.size, self.window)
        else:
            self.window.fill(BLACK)
            self.window.blit(pygame.transform.smoothscale(self.screen, self.view.size), self.view)
        pygame.display.update()

    def draw_poster(self):
        height = int(280 * min(1, self.poster_time / 0.2)) // 2 * 2 + 2
        band = pygame.Rect(0, (WINDOW_HEIGHT - height) // 2, WINDOW_WIDTH, height)
        self.screen.fill(MORTAR, band)
        for y in (band.top, band.bottom - 6):
            self.screen.fill(self.level.color, (0, y, WINDOW_WIDTH, 6))
        if height < 280:
            return
        # Su demonio asoma por los dos lados
        frames = jack("idle") if self.boss_spawned and self.level.boss_is_jack else demon_frames("idle", 64, self.level.color)
        frame = pygame.transform.scale_by(frames[pygame.time.get_ticks() // 130 % len(frames)], 5 if self.boss_spawned else 4)
        for x, image in ((180, frame), (WINDOW_WIDTH - 180, pygame.transform.flip(frame, True, False))):
            self.screen.set_clip(band.inflate(0, -12))
            self.screen.blit(image, image.get_rect(center=(x, WINDOW_HEIGHT // 2 + 20)))
            self.screen.set_clip(None)
        small, big, rule = self.poster
        UI.write(self.screen, small, 30, GRAY, center=(WINDOW_WIDTH//2, 262))
        UI.write(self.screen, big, 144, self.level.color, "title", 4, center=(WINDOW_WIDTH//2, 334))
        UI.write(self.screen, rule, 30, CREAM, center=(WINDOW_WIDTH//2, 414))
        for i, level in enumerate(LEVELS):  # el camino que llevas
            place = pygame.Rect(WINDOW_WIDTH // 2 - 94 + 40 * i, 446, 28, 12)
            pygame.draw.rect(self.screen, BLACK, place.inflate(6, 6))
            pygame.draw.rect(self.screen, level.color if i < self.current_level else (58, 44, 54), place)

    def draw_ending(self, title, color, frames, lines):
        """Lo que tienen en común ganar y perder: Jack a un lado y, al otro, cómo ha ido la partida."""
        frame = pygame.transform.scale_by(frames[pygame.time.get_ticks() // 130 % len(frames)], 7)
        self.screen.blit(frame, frame.get_rect(center=(330, 380)))
        self.screen.blit(panel(560, 400), (620, 130))
        UI.write(self.screen, title, 96, color, "title", 3, midtop=(900, 136))
        for i, (name, text, value) in enumerate(lines):
            y = 276 + 58 * i
            drawing = icon(name)
            self.screen.blit(drawing, drawing.get_rect(center=(674, y)))
            UI.write(self.screen, text, 30, CREAM, midleft=(704, y))
            UI.write(self.screen, value, 30, GOLD, midright=(1144, y))
        self.end_buttons[self.game_state].draw(self.screen, self.mouse_pos())

    def summary(self):
        minutes, seconds = divmod(int(self.elapsed_time), 60)
        name, damage = self.player.best or ("Ninguna", 0)
        return [("espada", "Demonios vencidos", str(self.wins)),
                ("aturde", "Mejor golpe", f"{name}, {damage}"),
                ("reloj", "Tiempo", f"{minutes} min {seconds} s")]

    def draw_game_over(self):
        self.draw_back(self.screen, self.level)
        self.menu_button.rect.x = 912
        # Detrás, riéndose, el que ha podido con él
        color = getattr(self.combat_enemy, "color", self.level.color)
        frames = demon_frames("idle", 64, color)
        demon = pygame.transform.scale_by(frames[pygame.time.get_ticks() // 150 % len(frames)], 4)
        demon.fill((120, 120, 120), special_flags=pygame.BLEND_RGB_MULT)
        self.screen.blit(demon, (20, 110))
        self.draw_ending("Has caído", (240, 70, 60), self.player.animations["hurt"].frames,
                         [("corona", "Llegaste al nivel", f"{self.current_level}. {self.level.name}")] + self.summary())

    def draw_victory(self):
        # Redención: Jack vuelve a ser el del principio
        self.draw_back(self.screen, self.level)
        self.menu_button.rect.centerx = 900
        ticks = pygame.time.get_ticks()
        for i in range(26):  # y llueven cartas
            image = card_frames(("A", "K", "Q", "J", "10")[i % 5])[ticks // 110 % 11]
            y = (ticks * (0.10 + 0.012 * (i % 7)) + 97 * i) % (WINDOW_HEIGHT + 80) - 70
            self.screen.blit(image, (i * 211 % WINDOW_WIDTH + 16 * math.sin(ticks / 500 + i), y))
        minutes, seconds = divmod(self.options["record"], 60)
        record = ("corona", "¡Nuevo récord!" if self.new_record else "Récord", f"{minutes} min {seconds} s")
        self.draw_ending("Redención", GOLD, jack("idle"), self.summary() + [record])


if __name__ == "__main__":
    Game().run()
