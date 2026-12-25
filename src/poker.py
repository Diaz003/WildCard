# src/poker.py
"""Las manos de póker. En esta baraja solo hay corazones, así que el color no cuenta."""

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations_with_replacement

WILD = "Comodín"
VALUES = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
RANK = {value: i for i, value in enumerate(VALUES)}  # el orden, para las escaleras
POINTS = {value: int(value) if value.isdigit() else 10 for value in VALUES}
POINTS["A"] = 11

# Cada mano: por cuánto multiplica sus puntos y qué poderes da
HANDS = {
    "Carta alta": (1, ()),
    "Pareja": (2, ()),
    "Doble pareja": (2, ("escudo",)),
    "Trío": (3, ("escudo",)),
    "Escalera": (3, ("vida",)),
    "Full": (4, ("aturde",)),
    "Póker": (6, ("aturde", "vida")),
    "Repóker": (8, ("aturde", "vida")),
}

POWERS = {
    "escudo": "su próximo golpe te hace la mitad",
    "aturde": "se queda sin atacar",
    "vida": "te cura la mitad del daño",
}


@dataclass
class Hand:
    name: str
    used: tuple  # las cartas que forman la mano: solo puntúan esas

    @property
    def points(self):
        return sum(POINTS[value] for value in self.used)

    @property
    def times(self):
        return HANDS[self.name][0]

    @property
    def damage(self):
        return self.points * self.times

    @property
    def powers(self):
        return HANDS[self.name][1]

    def count(self, values):
        """Lo que suma cada una de estas cartas. Los comodines, lo de la carta por la que valen."""
        left = list(self.used)
        points = [None if value == WILD else 0 for value in values]
        for i, value in enumerate(values):
            if value in left:
                left.remove(value)
                points[i] = POINTS[value]
        return [POINTS[left.pop()] if p is None and left else p or 0 for p in points]


def is_straight(values):
    ranks = sorted(RANK[v] for v in values)
    if ranks == [0, 1, 2, 3, 12]:  # el as también vale de uno: A 2 3 4 5
        return True
    return len(set(ranks)) == 5 and ranks[4] - ranks[0] == 4


def read_hand(values):
    """Qué mano forman estas cartas. Aquí no se entiende de comodines."""
    groups = sorted(Counter(values).items(), key=lambda g: (g[1], RANK[g[0]]), reverse=True)
    counts = [count for _, count in groups]
    if counts[0] == 5:
        name, used = "Repóker", groups
    elif counts[0] == 4:
        name, used = "Póker", groups[:1]
    elif counts == [3, 2]:
        name, used = "Full", groups
    elif is_straight(values):
        name, used = "Escalera", groups
    elif counts[0] == 3:
        name, used = "Trío", groups[:1]
    elif counts[:2] == [2, 2]:
        name, used = "Doble pareja", groups[:2]
    elif counts[0] == 2:
        name, used = "Pareja", groups[:1]
    else:
        name, used = "Carta alta", groups[:1]
    return Hand(name, tuple(value for value, count in used for _ in range(count)))


def best_hand(values):
    """La mano que forman, con cada comodín valiendo por la carta que más convenga."""
    return find_best(tuple(sorted(values)))


@lru_cache(maxsize=2000)
def find_best(values):
    known = [v for v in values if v != WILD]
    wilds = len(values) - len(known)
    return max((read_hand(known + list(extra)) for extra in combinations_with_replacement(VALUES, wilds)), key=lambda h: h.damage)
