# src/combat.py
import math
import random
import pygame
from src.settings import *
from src.deck import Deck, WILD_CARDS
from src.effects import Effects
from src.entities.cards import Card, card_frames
from src.poker import POWERS, RANK, VALUES, WILD, best_hand
from src.sounds import play_sound
from src.tutorial import draw_hands
from src.ui import BLOOD, CREAM, MORTAR, MOSS, VEIN, UI, Button, heart, icon, panel, slab, vignette

LIFE = (84, 188, 84)


class Combat:
    MAX_CARDS = 5
    HEAL = 25
    JACK_PLACE = (230, 252)
    ENEMY_PLACE = (1050, 252)
    HAND_Y = 462
    COUNT_Y = 300    # dónde se cuentan las cartas jugadas
    COUNT = 0.11     # lo que tarda en contarse cada una

    def __init__(self, player, enemy, level, is_boss=False):
        self.player = player
        self.enemy = enemy
        self.level = level
        self.is_boss = is_boss
        self.enemy_name = level.name if is_boss else "Demonio"
        self.effects = Effects()
        self.shown = {player: player.health, enemy: enemy.health}  # la vida que enseñan las barras

        self.deck = Deck()
        self.cards = []
        self.hand_size = level.hand_size
        self.fill_hand()
        self.wild_rects = []   # dónde se han pintado los comodines guardados, para poder pulsarlos
        self.changes = 2       # las veces que puedes cambiar cartas en este combate
        self.heals = 1
        self.last_hand = ""    # la última mano que has jugado
        self.double = False    # la próxima mano hace el doble
        self.shield = False    # el próximo golpe te hace la mitad
        self.stunned = False   # el enemigo pierde su turno
        self.turn = 0
        self.enemy_cards = []  # solo el último jefe juega con cartas
        self.mouse = (0, 0)
        self.help = False      # la chuleta de las manos
        self.transition_timer = 0

        # La mano que se está contando: sus cartas, lo que suma cada una y lo que quita
        self.played = []
        self.played_hand = None
        self.played_points = []
        self.played_damage = 0
        self.played_times = ""
        self.counted = 0

        self.play_button = Button("Jugar", 330, 664, 200, 48, "play", BLOOD, "espada", "INTRO")
        self.change_button = Button("", 546, 664, 200, 48, "change", VEIN, "cambiar", "C")
        self.heal_button = Button("", 762, 664, 188, 48, "heal", MOSS, "vida", "V")
        self.help_button = Button("Manos", 1100, 664, 156, 48, "help", key="TAB")
        self.yes_button = Button("Acepto", 560, 330, 170, 48, "yes", BLOOD)
        self.no_button = Button("No, gracias", 742, 330, 170, 48, "no")

        # El trato solo se ofrece si te queda vida para pagarlo
        self.update_buttons()
        self.go_to("deal" if level.deal and player.health > level.deal else "player_turn")
        self.prepare_attack()

    # ---- El enemigo ----
    def prepare_attack(self):
        """Decide su próximo golpe. Se enseña antes de que juegues, para que puedas pensar."""
        if self.is_boss and self.level.boss_is_jack:
            self.enemy_cards = random.sample(VALUES * 4, 5)
            hand = best_hand(self.enemy_cards)
            self.attack = min(8 + hand.damage // 3, 45)
            self.attack_text = f"Tiene {hand.name.lower()}: {self.attack}"
        else:
            strong = self.turn % 3 == 2  # uno de cada tres es fuerte
            self.attack = self.enemy.damage * (2 if strong else 1)
            self.attack_text = f"¡Golpe fuerte: {self.attack}!" if strong else f"Va a pegar {self.attack}"
            if self.is_boss and self.level.dark:
                self.attack_text = "¿Cuánto va a pegar?"

    def enemy_hits(self):
        damage = self.attack // 2 if self.shield else self.attack
        self.shield = False
        self.player.health = max(0, self.player.health - damage)
        self.effects.number(f"-{damage}", self.JACK_PLACE, (255, 80, 70))
        self.effects.burst(self.JACK_PLACE, ((190, 0, 0), (120, 0, 10)), 14 + damage)
        self.effects.shake(5 + damage // 2)
        self.effects.flash = 1.0
        play_sound("hurt")

    # ---- Tu turno ----
    def chosen(self):
        return [card for card in self.cards if card.is_selected]

    def choose(self, card):
        if card.is_selected or len(self.chosen()) < self.MAX_CARDS:
            card.is_selected = not card.is_selected
            play_sound("card")

    def fill_hand(self):
        """Roba hasta tener la mano completa, y la ordena: así se ven mejor las parejas y las escaleras."""
        while len(self.cards) < self.hand_size:
            self.cards.append(self.deck.draw())
        self.cards.sort(key=lambda card: RANK.get(card.value, 99))

    def replace_chosen(self):
        for card in self.chosen():
            self.cards.remove(card)
            self.deck.discard(card)
        self.fill_hand()

    def hand_damage(self, hand):
        """Lo que quita esa mano ahora mismo, con lo que haya en juego."""
        damage = hand.damage * 2 if self.double else hand.damage
        return damage // 2 if self.is_denied(hand) else damage

    def hand_times(self, hand):
        """Por cuánto multiplica, contando el comodín de duplicar y lo que niega el primer jefe."""
        times = hand.times * (2 if self.double else 1)
        if not self.is_denied(hand):
            return str(times)
        return "1/2" if times == 1 else str(times // 2) if times % 2 == 0 else f"{times}/2"

    def is_denied(self, hand):
        return self.is_boss and self.level.boss_denies and hand.name == self.last_hand

    def play_hand(self):
        chosen = self.chosen()
        hand = best_hand([card.value for card in chosen])
        damage = self.hand_damage(hand)
        self.played = chosen
        self.played_hand = hand
        self.played_points = hand.count([card.value for card in chosen])
        self.played_damage = damage
        self.played_times = self.hand_times(hand)
        self.counted = 0
        self.last_hand = hand.name
        self.double = False
        self.player.note_hand(hand.name, damage)

        # Las cuentas se hacen ya; lo que se ve va un poco por detrás
        self.enemy.health = max(0, self.enemy.health - damage)
        if self.is_boss:
            self.enemy.damage += self.level.boss_anger
        if "escudo" in hand.powers:
            self.shield = True
        if "aturde" in hand.powers:
            self.stunned = True
        if "vida" in hand.powers:
            self.player.health = min(self.player.max_health, self.player.health + damage // 2)
        self.replace_chosen()
        self.go_to("player_attack")

    def change_cards(self):
        self.changes -= 1
        self.replace_chosen()
        play_sound("card")

    def heal(self, amount):
        amount = min(amount, self.player.max_health - self.player.health)
        self.player.health += amount
        self.show_heal(amount)

    def show_heal(self, amount):
        if amount > 0:
            self.effects.number(f"+{amount}", self.JACK_PLACE, (150, 240, 120))
            self.effects.burst(self.JACK_PLACE, ((110, 210, 80), (190, 255, 150)), 24, 200)

    def use_heal(self):
        self.heals -= 1
        self.heal(self.HEAL)
        play_sound("heal")
        self.go_to("enemy_turn")

    def accept_deal(self):
        """Pagas con vida y te llevas un comodín."""
        self.player.health -= self.level.deal
        self.effects.number(f"-{self.level.deal}", self.JACK_PLACE, (255, 80, 70))
        self.effects.shake(5)
        self.cards.append(Card(WILD))
        play_sound("wild")
        self.go_to("player_turn")

    def use_wild_card(self, name):
        """Gasta uno de los comodines que Jack ha cogido por las salas."""
        self.player.wild_cards.remove(name)
        if name == WILD:
            self.cards.append(Card(WILD))
        elif name == "Robar":
            self.hand_size += 2
            self.fill_hand()
        elif name == "Cambiar":
            self.changes += 3
        elif name == "Duplicar":
            self.double = True
        self.effects.number(name, self.JACK_PLACE, GOLD)
        self.effects.burst(self.JACK_PLACE, (GOLD, CREAM), 20)
        play_sound("wild")

    # ---- Eventos ----
    def handle_events(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_TAB:
            self.press(self.help_button)
        elif self.help:  # con la chuleta abierta, cualquier otra cosa la cierra
            if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                self.press(self.help_button)
        elif self.state == "deal" and event.type == pygame.MOUSEBUTTONDOWN:
            if self.yes_button.rect.collidepoint(event.pos):
                self.accept_deal()
            elif self.no_button.rect.collidepoint(event.pos):
                self.go_to("player_turn")
        elif self.state == "player_turn":
            self.update_buttons()
            if event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_click(event.pos)
            elif event.type == pygame.KEYDOWN:
                self.handle_key(event.key)

    def handle_click(self, pos):
        for card in reversed(self.cards):  # si se montan, la de encima es la última
            if card.rect.collidepoint(pos):
                self.choose(card)
                return
        for name, rect in self.wild_rects:
            if rect.collidepoint(pos):
                self.use_wild_card(name)
                return
        for button in (self.play_button, self.change_button, self.heal_button, self.help_button):
            if button.enabled and button.rect.collidepoint(pos):
                self.press(button)

    def handle_key(self, key):
        """Con el teclado: los números eligen, INTRO juega, C cambia y V cura."""
        if pygame.K_1 <= key < pygame.K_1 + min(9, len(self.cards)):
            self.choose(self.cards[key - pygame.K_1])
        elif key in (pygame.K_RETURN, pygame.K_SPACE) and self.play_button.enabled:
            self.press(self.play_button)
        elif key == pygame.K_c and self.change_button.enabled:
            self.press(self.change_button)
        elif key == pygame.K_v and self.heal_button.enabled:
            self.press(self.heal_button)

    def press(self, button):
        {"play": self.play_hand, "change": self.change_cards, "heal": self.use_heal, "help": self.toggle_help}[button.action]()

    def toggle_help(self):
        self.help = not self.help
        play_sound("card")

    def update_buttons(self):
        some = bool(self.chosen())
        self.play_button.enabled = some
        self.change_button.enabled = some and self.changes > 0
        self.change_button.text = f"Cambiar {self.changes}"
        self.heal_button.enabled = self.heals > 0 and self.player.health < self.player.max_health
        self.heal_button.text = f"Curar {self.HEAL}"

    # ---- El paso del tiempo ----
    def go_to(self, state):
        self.state = state
        self.timer = 0.0
        self.has_hit = False
        if state != "player_turn":
            for button in (self.play_button, self.change_button, self.heal_button):
                button.enabled = False

    @property
    def hit_time(self):
        """Cuándo llega el golpe: después de contar las cartas."""
        return 0.25 + self.COUNT * len(self.played) + 0.3

    def update(self, dt, mouse_pos):
        self.timer += dt
        self.mouse = mouse_pos
        self.effects.update(dt)
        self.move_cards(dt, mouse_pos)
        for button in (self.play_button, self.change_button, self.heal_button, self.help_button, self.yes_button, self.no_button):
            if self.state in ("player_turn", "deal"):
                button.check_hover(mouse_pos)
            else:
                button.hovered = False
        # La vida de las barras persigue a la de verdad, menos mientras se cuenta la mano
        if self.state != "player_attack" or self.has_hit:
            for fighter in self.shown:
                gap = fighter.health - self.shown[fighter]
                self.shown[fighter] = fighter.health if abs(gap) < 1 else self.shown[fighter] + gap * min(1, 6 * dt)

        if self.state == "player_turn":
            self.update_buttons()
        elif self.state == "player_attack":
            self.update_player_attack()
        elif self.state == "enemy_turn":
            self.update_enemy_turn()
        elif self.state == "finished":
            self.transition_timer += dt

    def move_cards(self, dt, mouse_pos):
        """Cada carta va sola hacia su sitio: las de la mano, en arco, y las jugadas, a que las cuenten."""
        gap = min(Card.WIDTH + 6, 900 // max(1, len(self.cards) - 1))  # cuantas más cartas, más juntas
        left = (WINDOW_WIDTH - gap * (len(self.cards) - 1) - Card.WIDTH) // 2 + 9
        middle = (len(self.cards) - 1) / 2
        for i, card in enumerate(self.cards):
            card.goal.update(left + i * gap, self.HAND_Y + 3 * abs(i - middle) ** 1.5)
            card.update(dt, mouse_pos)
        for i, card in enumerate(self.played):
            if self.state == "player_attack" and self.timer > self.hit_time - 0.12:
                card.goal.update(self.ENEMY_PLACE[0] - 70, self.ENEMY_PLACE[1] - 90)  # contra el enemigo
            else:
                card.goal.update(WINDOW_WIDTH // 2 + (i - (len(self.played) - 1) / 2) * 92 - 66, self.COUNT_Y - 70)
            card.is_selected = False
            card.update(dt)

    def update_player_attack(self):
        while self.counted < len(self.played) and self.timer >= 0.25 + self.COUNT * self.counted:
            self.count_card(self.counted)
            self.counted += 1
        if not self.has_hit and self.timer >= self.hit_time:
            self.has_hit = True
            self.show_hit()
        if self.timer >= self.hit_time + 0.55:
            self.played = []
            self.go_to("finished" if self.enemy.health <= 0 else "enemy_turn")

    def count_card(self, i):
        """La carta da un salto y suma lo suyo."""
        points = self.played_points[i]
        self.played[i].lift = 1.0 if points else 0.0
        if points:
            self.effects.number(f"+{points}", self.count_place(i), (150, 200, 255), 40, 0.5)
            play_sound(f"count-{min(i, 4) + 1}")

    def count_place(self, i):
        return WINDOW_WIDTH // 2 + (i - (len(self.played) - 1) / 2) * 92, self.COUNT_Y - 78

    def show_hit(self):
        """El golpe: cuanto más daño, más se nota."""
        damage = self.played_damage
        colors = (self.level.color, [c // 2 for c in self.level.color], CREAM)
        self.effects.number(f"-{damage}", self.ENEMY_PLACE, GOLD, 60 if damage < 60 else 80 if damage < 150 else 100)
        self.effects.burst(self.ENEMY_PLACE, colors, min(110, 20 + damage // 2), 300 + damage)
        self.effects.shake(min(22, 4 + damage / 12))
        play_sound("hit")
        if "vida" in self.played_hand.powers:
            self.show_heal(round(self.player.health - self.shown[self.player]))
        if self.enemy.health <= 0:  # se deshace
            self.effects.burst(self.ENEMY_PLACE, colors, 120, 520)

    def update_enemy_turn(self):
        if not self.has_hit and self.timer >= 0.35:
            self.has_hit = True
            if self.stunned:
                self.effects.number("Aturdido", self.ENEMY_PLACE, GRAY, 50)
            else:
                self.enemy_hits()
        if self.timer >= 0.85:
            self.stunned = False
            self.turn += 1
            self.prepare_attack()
            self.go_to("finished" if self.player.health <= 0 else "player_turn")

    # ---- Dibujado ----
    def draw(self, screen):
        screen.blit(vignette(250, 120), (0, 0))
        self.draw_fighters(screen)
        self.draw_bars(screen)
        # La mesa donde están las cartas
        pygame.draw.rect(screen, MORTAR, (0, 446, WINDOW_WIDTH, 274))
        pygame.draw.rect(screen, [c // 2 for c in self.level.color], (0, 442, WINDOW_WIDTH, 4))

        if self.state == "deal":
            self.draw_deal(screen)
        elif self.state == "finished":
            won = self.player.health > 0
            UI.write(screen, "¡Ganaste!" if won else "Has caído", 96, GOLD if won else (255, 80, 70), "title", 4, center=(WINDOW_WIDTH//2, 250))
        elif self.state == "player_attack":
            self.draw_count(screen)
        else:
            self.draw_choice(screen)
        for card in self.cards:
            card.draw(screen)
        self.draw_numbers(screen)
        for button in (self.play_button, self.change_button, self.heal_button, self.help_button):
            button.draw(screen)
        self.draw_wild_cards(screen)
        for card in self.played:
            card.draw(screen)
        self.effects.draw(screen)
        if self.help:
            self.draw_help(screen)

    def draw_fighters(self, screen):
        attacking = self.state == "player_attack"
        hit = attacking and self.has_hit                                                  # le acabas de dar
        hurt = self.state == "enemy_turn" and self.has_hit and not self.stunned           # te acaba de dar
        ticks = pygame.time.get_ticks()
        for place, size in ((self.JACK_PLACE, 170), (self.ENEMY_PLACE, 210 if self.is_boss else 170)):
            pygame.draw.ellipse(screen, (10, 3, 8), (place[0] - size // 2, 352, size, 28))

        # El que pega se echa hacia delante y el que recibe salta hacia atrás
        since = self.timer - self.hit_time if attacking else self.timer - 0.35
        push = int(70 * max(0, 1 - abs(since) / 0.16))
        back = int(26 * max(0, 1 - since / 0.3)) if since > 0 else 0
        action = "attack" if attacking else "hurt" if hurt else "idle"
        frames = self.player.animations[action].frames
        frame = frames[ticks // 110 % len(frames)]
        if self.state == "finished" and self.player.health <= 0:  # al suelo
            frame = pygame.transform.rotate(frame, 90)
        self.draw_big(screen, frame, 5, self.JACK_PLACE, (push if attacking else 0) - (back if hurt else 0), hurt and since < 0.08)

        if self.enemy.health > 0 or (attacking and not hit):
            frames = self.enemy.animation.frames
            lunge = -push if self.state == "enemy_turn" and not self.stunned else 0
            times = 3 if self.is_boss else 5  # el jefe ya viene al doble
            self.draw_big(screen, frames[ticks // 140 % len(frames)], times, self.ENEMY_PLACE, lunge + (back if hit else 0), hit and since < 0.08)

    def draw_big(self, screen, frame, times, place, move, white=False):
        image = pygame.transform.scale_by(frame, times)
        if white:  # un fogonazo cuando le dan
            image.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_ADD)
        breath = int(3 * math.sin(pygame.time.get_ticks() / 380 + place[0]))
        screen.blit(image, image.get_rect(center=(place[0] + move, place[1] + breath)))

    def draw_bars(self, screen):
        """Arriba, las dos vidas: la tuya a la izquierda y la suya a la derecha."""
        screen.blit(heart(), (22, 18))
        UI.write(screen, "Jack", 30, CREAM, border=2, topleft=(80, 6))
        UI.health_bar(screen, (82, 38, 340, 22), self.player, self.shown[self.player], LIFE)
        skull = icon("corona") if self.is_boss else icon("espada")
        screen.blit(skull, skull.get_rect(center=(1236, 40)))
        UI.write(screen, self.enemy_name, 30, self.level.color, border=2, topright=(1200, 6))
        UI.health_bar(screen, (858, 38, 340, 22), self.enemy, self.shown[self.enemy], [max(60, c * 3 // 4) for c in self.level.color])

        x = 82  # lo que llevas puesto
        for on, name, text in ((self.shield, "escudo", "Escudo"), (self.double, "espada", "La próxima, doble")):
            if on:
                x = UI.note(screen, name, text, GOLD, 20, topleft=(x, 70)).right + 20
        if self.enemy.health > 0 and self.state != "deal":  # y lo que va a hacer
            strong = "fuerte" in self.attack_text
            text = "Aturdido: no ataca" if self.stunned else self.attack_text
            UI.note(screen, "aturde" if self.stunned else "espada", text, GRAY if self.stunned else (255, 110, 90) if strong else WHITE, 30, topright=(1200, 68))
        for i, value in enumerate(self.enemy_cards):
            screen.blit(card_frames(value)[0], (1212, 108 + 62 * i))

        title = f"Jefe: {self.level.name}" if self.is_boss else self.level.name
        UI.write(screen, title, 48, self.level.color, "title", 3, center=(WINDOW_WIDTH//2, 34))
        if self.is_boss:
            UI.write(screen, self.level.boss_rule, 20, CREAM, border=2, center=(WINDOW_WIDTH//2, 72))

    def draw_sum(self, screen, y, name, points, times, damage):
        """La cuenta de la mano: lo que suma, por lo que multiplica."""
        UI.write(screen, name, 60, GOLD, border=3, center=(WINDOW_WIDTH//2, y))
        for x, text, material in ((-92, str(points), VEIN), (92, times, BLOOD)):
            box = slab(124, 56, material).get_rect(center=(WINDOW_WIDTH//2 + x, y + 58))
            screen.blit(slab(124, 56, material), box)
            UI.write(screen, text, 50, WHITE, border=2, center=(box.centerx, box.centery))
        UI.write(screen, "x", 50, CREAM, border=2, center=(WINDOW_WIDTH//2, y + 54))
        if damage is not None:
            UI.write(screen, f"{damage} de daño", 40, CREAM, border=2, center=(WINDOW_WIDTH//2, y + 112))

    def draw_choice(self, screen):
        chosen = self.chosen()
        if self.state == "enemy_turn":
            UI.write(screen, "Su turno", 50, GRAY, border=3, center=(WINDOW_WIDTH//2, 240))
        elif not chosen:
            UI.write(screen, "Elige hasta cinco cartas", 40, GRAY, border=2, center=(WINDOW_WIDTH//2, 240))
        else:
            hand = best_hand([card.value for card in chosen])
            self.draw_sum(screen, 150, hand.name, hand.points, self.hand_times(hand), self.hand_damage(hand))
            notes = [(power, f"{power.capitalize()}: {POWERS[power]}") for power in hand.powers]
            if self.is_denied(hand):
                notes.append(("espada", "Esa mano ya la ha visto: le hace la mitad"))
            for i, (name, text) in enumerate(notes):
                UI.note(screen, name, text, CREAM, 20, midtop=(WINDOW_WIDTH//2, 288 + 30 * i))

    def draw_count(self, screen):
        points = sum(self.played_points[:self.counted])
        self.draw_sum(screen, 110, self.played_hand.name, points, self.played_times if self.counted == len(self.played) else "?", None)

    def draw_numbers(self, screen):
        """Con qué número se elige cada carta."""
        if self.state == "player_turn":
            for i, card in enumerate(self.cards[:9]):
                UI.key(screen, str(i + 1), midbottom=(card.rect.x + 24, card.rect.bottom - 4))

    def draw_wild_cards(self, screen):
        """Los comodines guardados, a la izquierda. Con el ratón encima se lee lo que hacen."""
        self.wild_rects = []
        gap = min(70, 300 // max(1, len(self.player.wild_cards)))
        for i, name in enumerate(self.player.wild_cards):
            rect = pygame.Rect(16, 106 + gap * i, 48, 64)
            self.wild_rects.insert(0, (name, rect))  # si se montan, la de encima va primero
            over = rect.collidepoint(self.mouse) and self.state == "player_turn"
            screen.blit(card_frames(name)[0], rect.move(6 if over else 0, 0))
            if over:
                UI.write(screen, name, 30, GOLD, border=2, topleft=(rect.right + 16, rect.y + 4))
                UI.write(screen, WILD_CARDS[name], 20, CREAM, border=2, topleft=(rect.right + 16, rect.y + 32))

    def draw_deal(self, screen):
        frame = panel(620, 250).get_rect(center=(WINDOW_WIDTH//2, 270))
        screen.blit(panel(620, 250), frame)
        screen.blit(card_frames(WILD, 3)[pygame.time.get_ticks() // 100 % 11], (frame.x + 34, frame.y + 30))
        UI.write(screen, "Un trato", 72, self.level.color, "title", 3, topleft=(frame.x + 226, frame.y + 12))
        UI.write(screen, f"Un comodín por {self.level.deal} de tu vida.", 30, CREAM, topleft=(frame.x + 230, frame.y + 92))
        UI.write(screen, "Vale por la carta que tú quieras.", 20, GRAY, topleft=(frame.x + 230, frame.y + 128))
        for button in (self.yes_button, self.no_button):
            button.draw(screen)

    def draw_help(self, screen):
        screen.blit(panel(980, 560), panel(980, 560).get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2)))
        draw_hands(screen, 80)
