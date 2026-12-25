# src/combat.py
import random
import pygame
from src.settings import *
from src.deck import Deck, WILD_CARDS
from src.entities.cards import Card, card_frames
from src.menu import Button
from src.poker import HANDS, POWERS, RANK, VALUES, WILD, best_hand
from src.sounds import play_sound
from src.ui import UI


class Combat:
    MAX_CARDS = 5
    HEAL = 25
    JACK_PLACE = (250, 215)
    ENEMY_PLACE = (1030, 215)

    def __init__(self, player, enemy, level, is_boss=False):
        self.player = player
        self.enemy = enemy
        self.level = level
        self.is_boss = is_boss
        self.enemy_name = level.name if is_boss else "Demonio"
        self.background = self.load_background()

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
        self.timer = 0.0       # lo que lleva el estado de ahora
        self.has_hit = False
        self.messages = []     # los números y avisos que suben y se borran
        self.transition_timer = 0

        self.play_button = Button("Jugar", 360, 625, 160, 50, "play")
        self.change_button = Button("", 540, 625, 180, 50, "change")
        self.heal_button = Button("", 740, 625, 180, 50, "heal")
        self.yes_button = Button("Acepto", 430, 400, 200, 50, "yes")
        self.no_button = Button("No, gracias", 650, 400, 200, 50, "no")

        # El trato solo se ofrece si te queda vida para pagarlo
        self.state = "deal" if level.deal and player.health > level.deal else "player_turn"
        self.prepare_attack()

    def load_background(self):
        bg = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        bg.set_alpha(195)
        bg.fill(BLACK)
        return bg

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
        self.say(f"-{damage}", self.JACK_PLACE, RED)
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

    def is_denied(self, hand):
        return self.is_boss and self.level.boss_denies and hand.name == self.last_hand

    def play_hand(self):
        hand = best_hand([card.value for card in self.chosen()])
        damage = self.hand_damage(hand)
        self.last_hand = hand.name
        self.double = False

        self.enemy.health = max(0, self.enemy.health - damage)
        self.say(f"{hand.name}  -{damage}", self.ENEMY_PLACE, GOLD)
        if self.is_boss:
            self.enemy.damage += self.level.boss_anger
        if "escudo" in hand.powers:
            self.shield = True
        if "aturde" in hand.powers:
            self.stunned = True
        if "vida" in hand.powers:
            self.heal(damage // 2)
        play_sound("hit")
        self.replace_chosen()
        self.go_to("player_attack")

    def change_cards(self):
        self.changes -= 1
        self.replace_chosen()
        play_sound("card")

    def heal(self, amount):
        amount = min(amount, self.player.max_health - self.player.health)
        self.player.health += amount
        if amount > 0:
            self.say(f"+{amount}", self.JACK_PLACE, GREEN)

    def use_heal(self):
        self.heals -= 1
        self.heal(self.HEAL)
        play_sound("heal")
        self.go_to("enemy_turn")

    def accept_deal(self):
        """Pagas con vida y te llevas un comodín."""
        self.player.health -= self.level.deal
        self.say(f"-{self.level.deal}", self.JACK_PLACE, RED)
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
        self.say(name, self.JACK_PLACE, GOLD)
        play_sound("wild")

    # ---- Eventos ----
    def handle_events(self, event):
        if self.state == "deal" and event.type == pygame.MOUSEBUTTONDOWN:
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
        for button in (self.play_button, self.change_button, self.heal_button):
            if button.enabled and button.rect.collidepoint(pos):
                self.press(button)

    def handle_key(self, key):
        """Con el teclado: los números eligen, INTRO juega y C cambia."""
        if pygame.K_1 <= key < pygame.K_1 + len(self.cards):
            self.choose(self.cards[key - pygame.K_1])
        elif key in (pygame.K_RETURN, pygame.K_SPACE) and self.play_button.enabled:
            self.press(self.play_button)
        elif key == pygame.K_c and self.change_button.enabled:
            self.press(self.change_button)

    def press(self, button):
        {"play": self.play_hand, "change": self.change_cards, "heal": self.use_heal}[button.action]()

    def update_buttons(self):
        some = bool(self.chosen())
        self.play_button.enabled = some
        self.change_button.enabled = some and self.changes > 0
        self.change_button.text = f"Cambiar ({self.changes})"
        self.heal_button.enabled = self.heals > 0 and self.player.health < self.player.max_health
        self.heal_button.text = f"Curar +{self.HEAL} ({self.heals})"

    # ---- El paso del tiempo ----
    def go_to(self, state):
        self.state = state
        self.timer = 0.0
        self.has_hit = False

    def update(self, dt, mouse_pos):
        self.timer += dt
        self.mouse = mouse_pos
        for card in self.cards:
            card.update(dt, mouse_pos)
        for button in (self.play_button, self.change_button, self.heal_button, self.yes_button, self.no_button):
            button.check_hover(mouse_pos)
        for message in self.messages:
            message["life"] -= dt
        self.messages = [m for m in self.messages if m["life"] > 0]

        if self.state == "player_turn":
            self.update_buttons()
        elif self.state == "player_attack" and self.timer >= 0.8:
            self.go_to("finished" if self.enemy.health <= 0 else "enemy_turn")
        elif self.state == "enemy_turn":
            self.update_enemy_turn()
        elif self.state == "finished":
            self.transition_timer += dt

    def update_enemy_turn(self):
        if not self.has_hit and self.timer >= 0.4:
            self.has_hit = True
            if self.stunned:
                self.say("Aturdido", self.ENEMY_PLACE, GRAY)
            else:
                self.enemy_hits()
        if self.timer >= 1.0:
            self.stunned = False
            self.turn += 1
            self.prepare_attack()
            self.go_to("finished" if self.player.health <= 0 else "player_turn")

    def say(self, text, place, color):
        self.messages.append({"text": text, "place": place, "color": color, "life": 1.2})

    # ---- Dibujado ----
    def draw(self, screen):
        screen.blit(self.background, (0, 0))
        UI.write(screen, f"JEFE: {self.level.name.upper()}" if self.is_boss else "¡COMBATE!", 44, self.level.color, center=(WINDOW_WIDTH//2, 36))
        if self.is_boss:
            UI.write(screen, self.level.boss_rule, 28, center=(WINDOW_WIDTH//2, 72))
        self.draw_fighters(screen)

        if self.state == "deal":
            self.draw_deal(screen)
        elif self.state == "finished":
            text = "¡COMBATE GANADO!" if self.player.health > 0 else "JACK HA CAÍDO"
            UI.write(screen, text, 60, center=(WINDOW_WIDTH//2, 500))
        else:
            self.draw_hand(screen)

        for message in self.messages:
            x, y = message["place"]
            UI.write(screen, message["text"], 54, message["color"], outline=True, center=(x, y - int(70 * (1.2 - message["life"]))))

    def draw_fighters(self, screen):
        attacking = self.state == "player_attack"
        hitting = self.state == "enemy_turn" and self.has_hit and not self.stunned
        # El que pega se echa hacia delante y el que recibe tiembla
        push = int(60 * max(0, 1 - abs(self.timer - 0.2) / 0.2))
        shake = random.randint(-6, 6) if self.timer < 0.45 else 0
        recoil = random.randint(-6, 6) if hitting and self.timer < 0.75 else 0

        action = "attack" if attacking else "hurt" if hitting else "idle"
        jack = self.player.animations[action].frames
        frame = jack[pygame.time.get_ticks() // 110 % len(jack)]
        self.draw_big(screen, frame, 256, self.JACK_PLACE, (push if attacking else 0) + recoil)

        if self.enemy.health > 0 or attacking:
            frame = self.enemy.animation.frames[pygame.time.get_ticks() // 140 % len(self.enemy.animation.frames)]
            lunge = -push if self.state == "enemy_turn" and not self.stunned else 0
            self.draw_big(screen, frame, 300 if self.is_boss else 230, self.ENEMY_PLACE, lunge + (shake if attacking else 0))

        UI.health_bar(screen, (120, 372, 260, 16), "Jack", self.player, GREEN)
        UI.health_bar(screen, (900, 372, 260, 16), self.enemy_name, self.enemy, RED)
        states = [text for on, text in ((self.shield, "Con escudo"), (self.double, "La próxima, doble")) if on]
        UI.write(screen, "  ".join(states), 26, GOLD, midtop=(250, 396))
        if self.enemy.health > 0 and self.state != "deal":
            text = "Aturdido: no ataca" if self.stunned else self.attack_text
            UI.write(screen, text, 28, GRAY if self.stunned else WHITE, midtop=(1030, 396))
            for i, value in enumerate(self.enemy_cards):
                screen.blit(card_frames(value)[0], (1206, 90 + 50 * i))

    def draw_big(self, screen, frame, size, place, move):
        image = pygame.transform.scale(frame, (size, size))
        screen.blit(image, image.get_rect(center=(place[0] + move, place[1])))

    def draw_hand(self, screen):
        chosen = self.chosen()
        if self.state == "enemy_turn":
            UI.write(screen, "TURNO ENEMIGO...", 40, center=(WINDOW_WIDTH//2, 210))
        elif chosen:
            hand = best_hand([card.value for card in chosen])
            UI.write(screen, hand.name.upper(), 56, GOLD, center=(WINDOW_WIDTH//2, 200))
            sums = f"{hand.points} x {HANDS[hand.name][0]}" + (" x 2" if self.double else "") + (" : 2" if self.is_denied(hand) else "")
            UI.write(screen, f"{sums} = {self.hand_damage(hand)} de daño", 34, center=(WINDOW_WIDTH//2, 244))
            notes = [f"{power.capitalize()}: {POWERS[power]}" for power in hand.powers]
            if self.is_denied(hand):
                notes.append("Esa mano ya la ha visto: le hace la mitad")
            for i, note in enumerate(notes):
                UI.write(screen, note, 28, self.level.color, center=(WINDOW_WIDTH//2, 280 + i * 26))
        elif self.state == "player_turn":
            UI.write(screen, "Elige hasta cinco cartas", 34, GRAY, center=(WINDOW_WIDTH//2, 220))

        # Cuantas más cartas, más juntas
        gap = min(Card.WIDTH + 18, 800 // len(self.cards))
        start_x = (WINDOW_WIDTH - gap * (len(self.cards) - 1) - Card.WIDTH) // 2
        for i, card in enumerate(self.cards):
            card.draw(screen, start_x + i * gap, 465)
        for button in (self.play_button, self.change_button, self.heal_button):
            button.draw(screen)
        self.draw_wild_cards(screen)

    def draw_wild_cards(self, screen):
        """Los comodines guardados, a la izquierda. Con el ratón encima se lee lo que hacen."""
        self.wild_rects = []
        for i, name in enumerate(self.player.wild_cards):
            rect = pygame.Rect(24 + 56 * (i % 3), 470 + 72 * (i // 3), 48, 64)
            self.wild_rects.append((name, rect))
            screen.blit(card_frames(name)[0], rect)
            if rect.collidepoint(self.mouse) and self.state == "player_turn":
                pygame.draw.rect(screen, GOLD, rect.inflate(6, 6), 2, border_radius=4)
                UI.write(screen, f"{name}: {WILD_CARDS[name].lower()}", 28, GOLD, topleft=(24, 420))

    def draw_deal(self, screen):
        UI.write(screen, "Te ofrece un trato", 48, self.level.color, center=(WINDOW_WIDTH//2, 220))
        UI.write(screen, f"Un comodín a cambio de {self.level.deal} de vida", 34, center=(WINDOW_WIDTH//2, 270))
        UI.write(screen, "El comodín vale por la carta que tú quieras", 28, GRAY, center=(WINDOW_WIDTH//2, 304))
        for button in (self.yes_button, self.no_button):
            button.draw(screen)
