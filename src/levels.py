# src/levels.py
"""Los cinco niveles de Jack. Para cambiar uno, o hacer otro, basta con tocar esta lista."""

from dataclasses import dataclass

# Con qué letra se pone cada comodín en el suelo de una sala
WILD_LETTERS = {"W": "Comodín", "R": "Robar", "C": "Cambiar", "D": "Duplicar"}


@dataclass
class Level:
    name: str
    rule: str       # qué tiene de distinto, en una frase
    boss_rule: str  # y su jefe
    color: tuple    # el de sus demonios y el de la sala
    room: str       # la sala desde arriba: # muro, o roca, . suelo y las letras de WILD_LETTERS
    health: int
    damage: int
    boss_health: int
    boss_damage: int = 0
    enemies: int = 3
    speed: float = 1.0
    # Lo que cambia las reglas del combate
    hand_size: int = 7          # cuántas cartas tienes en la mano
    dark: bool = False          # solo se ve alrededor de Jack, y su jefe no dice cuánto va a pegar
    deal: int = 0               # antes de pelear te venden un comodín por esta vida
    boss_denies: bool = False   # repetir la misma mano le hace la mitad
    boss_anger: int = 0         # cuánto más pega después de cada golpe que recibe
    boss_is_jack: bool = False  # es el propio Jack, y ataca con sus manos de póker


LEVELS = [
    Level(
        name="Negación", color=(150, 160, 175),
        rule="Forma manos de póker: cuanto mejor es la mano, más daño",
        boss_rule="Niega lo que ya ha visto: si repites mano, le haces la mitad",
        health=70, damage=7, boss_health=170, boss_damage=10,
        boss_denies=True,
        room="""
####################
#..................#
#..oo..........oo..#
#..o............o..#
#..................#
#..................#
#..................#
#..o............o..#
#..oo..........oo..#
#C.................#
####################"""),
    Level(
        name="Ira", color=(235, 60, 40),
        rule="Corren más y pegan más fuerte",
        boss_rule="Cada golpe que le das le enfada más",
        health=80, damage=9, speed=1.5, boss_health=230, boss_damage=8,
        boss_anger=2,
        room="""
####################
#.................D#
#..ooo..oooo..ooo..#
#..................#
#.o..............o.#
#.o..............o.#
#.o..............o.#
#..................#
#..ooo..oooo..ooo..#
#..................#
####################"""),
    Level(
        name="Negociación", color=(225, 180, 60),
        rule="Antes de pelear te ofrecen un trato",
        boss_rule="También quiere negociar",
        health=100, damage=10, boss_health=300, boss_damage=12,
        deal=10,
        room="""
####################
#W.......oo........#
#........oo........#
#..oo..........oo..#
#..................#
#..................#
#..................#
#..oo..........oo..#
#........oo........#
#........oo........#
####################"""),
    Level(
        name="Depresión", color=(80, 110, 220),
        rule="Casi no se ve, y tienes una carta menos",
        boss_rule="Tampoco te deja ver lo que va a hacer",
        health=80, damage=10, speed=0.8, boss_health=180, boss_damage=12,
        hand_size=6, dark=True,
        room="""
####################
#...o........o.....#
#.o.o.oooooo.o.ooo.#
#.o............o...#
#.oooo........oo.o.#
#................o.#
#.oo........oooo.o.#
#...o............o.#
#.o.o.oooooo.ooo.o.#
#.o............o..R#
####################"""),
    Level(
        name="Redención", color=(240, 236, 225),
        rule="Vuelven los demonios de antes",
        boss_rule="Eres tú, y juega con tus mismas cartas",
        enemies=4, health=100, damage=10, boss_health=360,
        boss_is_jack=True,
        room="""
####################
#W................D#
#..................#
#.....o......o.....#
#..................#
#..................#
#..................#
#.....o......o.....#
#..................#
#..................#
####################"""),
]
