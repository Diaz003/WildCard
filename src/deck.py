# src/deck.py

import random
from src.entities.cards import Card
from src.poker import VALUES, WILD

# Los comodines están por el suelo de las salas. Se guardan y se gastan en la pelea que quieras
WILD_CARDS = {
    WILD: "Vale por la carta que más convenga",
    "Robar": "Dos cartas más hasta el final de la pelea",
    "Cambiar": "Tres cambios más",
    "Duplicar": "Tu próxima mano hace el doble de daño",
}


class Deck:
    """La baraja de un combate: cuatro cartas de cada valor y dos comodines."""

    def __init__(self):
        self.cards = VALUES * 4 + [WILD] * 2
        self.used = []
        random.shuffle(self.cards)

    def draw(self):
        if not self.cards:  # se acabó: se barajan las que ya han salido
            self.cards, self.used = self.used, []
            random.shuffle(self.cards)
        return Card(self.cards.pop())

    def discard(self, card):
        self.used.append(card.value)
