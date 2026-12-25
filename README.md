<p align="center"><img src="Img/portada.webp" alt="WildCard: Jack, sus cartas y sus cuatro demonios" width="100%"></p>

<p align="center">Mazmorras y póker. Eres Jack y peleas contra tus demonios con manos de cartas.<br>Hecho en Python con Pygame. Inspirado en Balatro y The Binding of Isaac.</p>

<p align="center"><img src="Img/partida.webp" alt="Una partida: Jack gana con un trío, vence al jefe de Ira con una escalera, cruza la sala a oscuras y acaba con un repóker" width="100%"></p>

## Los cinco niveles

<p align="center">
<img src="Img/nivel-1.webp" width="49%" alt="Nivel 1, Negación. Si repites mano, al jefe le haces la mitad">
<img src="Img/nivel-2.webp" width="49%" alt="Nivel 2, Ira. Corren más y pegan más. Cada golpe enfada al jefe">
<img src="Img/nivel-3.webp" width="49%" alt="Nivel 3, Negociación. Te ofrecen un trato: un comodín por 10 de vida">
<img src="Img/nivel-4.webp" width="49%" alt="Nivel 4, Depresión. Casi no se ve, y tienes una carta menos">
<img src="Img/nivel-5.webp" width="99%" alt="Nivel 5, Redención. Vuelven los demonios de antes. El jefe eres tú, con tus mismas cartas">
</p>

Con cada victoria, Jack se corrompe un poco más. La partida se guarda sola al empezar cada nivel.

## Las manos

<p align="center"><img src="Img/manos.webp" alt="Carta alta, por 1. Pareja, por 2. Doble pareja, por 2, y escudo. Trío, por 3, y escudo. Escalera, por 3, y te cura. Full, por 4, y lo aturde. Póker, por 6, lo aturde y te cura. Repóker, por 8, lo aturde y te cura"></p>

Las cartas suman y la mano multiplica. J, Q y K valen 10, y el as, 11.

## Los comodines

<p align="center">
<img src="Img/comodin.webp" width="49%" alt="Comodín: vale por la carta que más convenga">
<img src="Img/robar.webp" width="49%" alt="Robar: dos cartas más toda la pelea">
<img src="Img/cambiar.webp" width="49%" alt="Cambiar: tres cambios más">
<img src="Img/duplicar.webp" width="49%" alt="Duplicar: la próxima mano hace el doble">
</p>

Están por el suelo de las salas. Se gastan en la pelea que quieras.

## Cómo se juega

<p align="center"><img src="Img/teclas.webp" alt="En la sala: W A S D para andar, ESC para la pausa y F11 para la pantalla completa. En la pelea: del 1 al 9 para elegir cartas, INTRO para jugar, C para cambiar, V para curarte y TAB para ver las manos" width="100%"></p>

Si tocas a un demonio, hay pelea. Ahí también vale el ratón.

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
| `src/levels.py` | Los cinco niveles: las salas, dibujadas con letras, y sus números. Para hacer otro, basta con añadirlo ahí |
| `src/poker.py` | Qué mano es, cuánto daño hace y qué poder da |
| `src/combat.py` | Los turnos y las cartas |
| `src/game.py` | La partida: niveles, música y pantallas |
| `src/ui.py` y `src/effects.py` | Los botones, los paneles, las letras y los efectos |
| `src/save.py` | Guardar la partida, las opciones y el récord |
| `src/entities/` | Jack, los demonios, los jefes y las cartas |
| `src/database.py` | Guardar en MongoDB. El juego todavía no lo usa |

WildCard empezó como un póker en Java y pasó a Python a mitad de camino. Queda contar la historia de Jack.

## Créditos

- **Cartas y personaje:** pixel art hecho con Pixelorama. Los demonios y los comodines salen de esos mismos dibujos.
- **Efectos de sonido:** hechos para el juego.
- **Música de la sala:** «Devastation and Revenge», de Kevin MacLeod ([incompetech.com](https://incompetech.com)), con licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Música del jefe:** «[Epic Boss Battle](https://opengameart.org/content/boss-battle-music)», de Juhani Junkala (SubspaceAudio), CC0.
- **Letras:** [Jersey 10](https://fonts.google.com/specimen/Jersey+10) y [Jacquard 12](https://fonts.google.com/specimen/Jacquard+12), con licencia OFL.
