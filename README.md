# WildCard

![WildCard](Img/Portada.png)

Juego de mazmorras y cartas hecho en Python con Pygame. Eres Jack: recorres una sala de piedra y, cuando un enemigo te alcanza, la pelea se decide con cartas. Inspirado en Balatro y The Binding of Isaac.

| La sala | El combate |
|:---:|:---:|
| ![Jack en la sala, con cinco enemigos y tres rocas](Img/partida.webp) | ![La mano de cinco cartas y las dos barras de vida](Img/combate.webp) |

## Cómo se juega

- Muévete con **W A S D**. Pausa con **P** o **ESC**.
- En el combate, elige una carta con el ratón:
  - del 2 al 10, quitan el doble de su número;
  - J, Q, K y A, quitan 15;
  - la verde te cura 20.
- Después ataca el enemigo, que quita 10.
- Al vencer a los cinco enemigos sale el jefe. Son tres niveles, cada uno más duro que el anterior.

## Cómo se arranca

Necesitas Python 3.10 o más nuevo.

```bash
git clone https://github.com/Diaz003/WildCard.git
cd WildCard
pip install -r requirements.txt
python -m src.main
```

Usa `pygame-ce`, que es Pygame puesto al día para los Python nuevos. Si ya tenías el otro, quítalo antes con `pip uninstall pygame`.

## Por dentro

| Archivo | Qué lleva |
|---|---|
| `src/game.py` | La partida: niveles, música y pantallas |
| `src/combat.py` | Los turnos y las cartas |
| `src/rooms.py` | La sala, que cambia en cada nivel |
| `src/entities/` | Jack, los enemigos, el jefe y las cartas |
| `src/options_menu.py` | Tamaño de ventana, color de fondo y FPS |
| `src/database.py` | Guardar en MongoDB. El juego todavía no lo usa |

## Qué falta

WildCard empezó como un póker en Java y pasó a Python a mitad de camino. Quedan la historia de Jack, las manos de póker con poderes, guardar la partida y los dibujos de los enemigos, que ahora son cuadrados.

## Créditos

- Cartas y personaje: pixel art hecho con Pixelorama.
- Música de la sala: «Devastation and Revenge», de Kevin MacLeod ([incompetech.com](https://incompetech.com)), con licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Música del jefe: «[Epic Boss Battle](https://opengameart.org/content/boss-battle-music)», de Juhani Junkala (SubspaceAudio), CC0.
