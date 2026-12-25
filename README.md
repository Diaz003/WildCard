# WildCard

![WildCard](Img/Portada.png)

Juego de mazmorras y cartas hecho en Python con Pygame. Eres Jack: recorres cinco salas y peleas contra tus demonios con manos de póker. Inspirado en Balatro y The Binding of Isaac.

![Una partida: Jack coge un comodín, gana con un trío, se enfrenta a dos jefes y cruza la sala a oscuras](Img/partida.webp)

## Los cinco niveles

| | |
|:---:|---|
| ![Sala gris con rocas en las esquinas](Img/nivel-1.webp) | **1. Negación**<br>Su jefe niega lo que ya ha visto: si repites mano, le haces la mitad. |
| ![Sala roja con hileras de rocas](Img/nivel-2.webp) | **2. Ira**<br>Corren más y pegan más fuerte. A su jefe, cada golpe le enfada más. |
| ![Sala dorada con rocas en medio](Img/nivel-3.webp) | **3. Negociación**<br>Antes de pelear te ofrecen un comodín a cambio de vida. |
| ![Sala a oscuras: solo se ven las sonrisas](Img/nivel-4.webp) | **4. Depresión**<br>Casi no se ve, tienes una carta menos y su jefe no avisa de cuánto va a pegar. |
| ![Sala abierta con los cuatro demonios de antes](Img/nivel-5.webp) | **5. Redención**<br>Vuelven los demonios de antes. El jefe eres tú, y juega con tus mismas cartas. |

## Cómo se juega

- Muévete con **W A S D**. Si tocas a un demonio, hay pelea. Pausa con **P** o **ESC**.
- Elige de una a cinco cartas y pulsa **Jugar**. También vale el teclado: los números eligen, **INTRO** juega y **C** cambia.
- El daño es lo que suman las cartas de la mano por lo que multiplica.
- Con cada victoria, Jack se corrompe un poco más.
- La partida se guarda sola al empezar cada nivel.

![El combate contra el jefe de Ira, con una escalera elegida](Img/combate.webp)

| Mano | Multiplica | Poder |
|---|:---:|---|
| Carta alta | x1 | |
| Pareja | x2 | |
| Doble pareja | x2 | Su próximo golpe te hace la mitad |
| Trío | x3 | Su próximo golpe te hace la mitad |
| Escalera | x3 | Te cura la mitad del daño |
| Full | x4 | Se queda sin atacar |
| Póker | x6 | Se queda sin atacar y te cura |
| Repóker | x8 | Se queda sin atacar y te cura |

Por el suelo hay comodines, que se guardan y se gastan en la pelea que quieras:

| ![Comodín](assets/Cartas/PNG/Comodín/0001.png) | ![Robar](assets/Cartas/PNG/Robar/0001.png) | ![Cambiar](assets/Cartas/PNG/Cambiar/0001.png) | ![Duplicar](assets/Cartas/PNG/Duplicar/0001.png) |
|:---:|:---:|:---:|:---:|
| **Comodín**<br>Vale por la carta que más convenga | **Robar**<br>Dos cartas más toda la pelea | **Cambiar**<br>Tres cambios más | **Duplicar**<br>La próxima mano hace el doble |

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
| `src/levels.py` | Los cinco niveles: las salas, dibujadas con letras, y sus números |
| `src/poker.py` | Qué mano es, cuánto daño hace y qué poder da |
| `src/combat.py` | Los turnos y las cartas |
| `src/game.py` | La partida: niveles, música y pantallas |
| `src/save.py` | Guardar y seguir otro día |
| `src/entities/` | Jack, los demonios, los jefes y las cartas |
| `src/database.py` | Guardar en MongoDB. El juego todavía no lo usa |

Para hacer otro nivel basta con añadirlo a la lista de `src/levels.py`.

## Qué falta

WildCard empezó como un póker en Java y pasó a Python a mitad de camino. Queda contar la historia de Jack.

## Créditos

- Cartas y personaje: pixel art hecho con Pixelorama. Los demonios y los comodines salen de esos mismos dibujos.
- Efectos de sonido: hechos para el juego.
- Música de la sala: «Devastation and Revenge», de Kevin MacLeod ([incompetech.com](https://incompetech.com)), con licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Música del jefe: «[Epic Boss Battle](https://opengameart.org/content/boss-battle-music)», de Juhani Junkala (SubspaceAudio), CC0.
