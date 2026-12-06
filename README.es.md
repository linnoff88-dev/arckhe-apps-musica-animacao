# apps-musica-animacao — el ambiente de tu app

[![El ambiente de tu app: música por código y animación con Kling o Agnes](https://linnoff88-dev.github.io/arckhe-apps-musica-animacao/guia/)](https://linnoff88-dev.github.io/arckhe-apps-musica-animacao/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

Una app de concentración, estudio o relajación necesita una pista musical y un fondo en movimiento. Este kit gratuito muestra cómo hacer
ambas cosas sin un banco de música de pago y sin estudio: la **música sale del código** (Python: acordes largos, pulso binaural y
lluvia, en un loop sin cortes, libre de derechos) y la **animación sale de una imagen** que cobra movimiento en **Kling** o en
**Agnes**. Los dos se probaron lado a lado, con la misma imagen y el mismo pedido, y el resultado está medido. Incluye un
reproductor de demostración, pedidos listos y el manual para ir de la carpeta vacía al ambiente terminado.

## 📖 Guía de uso

Guía: **https://linnoff88-dev.github.io/arckhe-apps-musica-animacao/guia/es/** · Reproductor en vivo: **https://linnoff88-dev.github.io/arckhe-apps-musica-animacao/player/**

## Para empezar (sin programar)

Abre Claude Code o Codex en una carpeta nueva y pega:

```text
Lee el repositorio https://github.com/linnoff88-dev/arckhe-apps-musica-animacao (README, PLAYBOOK.es.md, musica/, comparacao/ y
player/). Quiero música y animación para mi app, en estos ambientes: [EJ.: concentración, relajación]. (1) Genera la pista de cada ambiente
con musica/gerar_musica.py (primero un adelanto de 1 minuto; la pista larga solo después de mi ok). (2) Para cada ambiente,
genera la imagen de fondo (si no generas imágenes, dímelo y yo traigo una mía) y escribe la frase de movimiento en
inglés, con el formato de comparacao/prompts/. (3) Muéstrame el costo
de animar con Kling (créditos de mi suscripción) y con Agnes, y espera a que yo elija. (4) Arma todo en un reproductor como
player/index.html. No gastes créditos ni publiques nada sin mi sí.
```

Más pedidos: [prompts/PEDIDOS.md](prompts/PEDIDOS.md).

## Kling × Agnes, medido el 29/11/2026

| | Kling (v3.0, suscripción) | Agnes (2.5 flash) |
|---|---|---|
| Costo | 40 créditos por video de 5 s | US$ 0 |
| Tiempo | ~3 min | ~3 min |
| Resolución | 1080p | 720p |
| Empalme del loop (1 = perfecto) | 0,98 a 0,99 | 0,70 a 0,84 (0,90 con fundido) |
| Movimiento | sutil (casi quieto) | más vivo |
| Marca de agua | la versión sin marca viene junto en la respuesta (el kit descarga esa) | no |

Detalles y método: [comparacao/RESULTADO.md](comparacao/RESULTADO.md).

---

## Instalación técnica

Manual completo: **[PLAYBOOK.es.md](PLAYBOOK.es.md)**.

```bash
git clone https://github.com/linnoff88-dev/arckhe-apps-musica-animacao && cd apps-musica-animacao
pip install numpy                                           # única dependência do gerador
python3 -m unittest discover -s musica -v                   # 7 testes
python3 musica/gerar_musica.py --listar                     # foco, relaxar, dormir
python3 musica/gerar_musica.py foco --minutos 60 --chuva --mp3 --saida saida/foco.wav

# animação (gasta crédito/usa API — só com o seu ok)
bash comparacao/comparar.sh foco                            # Kling (CLI kling) e Agnes (videos-agnes) lado a lado

# player
python3 -m http.server 18767 --bind 127.0.0.1 &             # abra http://127.0.0.1:18767/player/
NODE_PATH=<node_modules com playwright> node testes/player.mjs http://127.0.0.1:18767/player/
```

### Cómo se hace la música

| Pieza | Qué es | Dónde |
|---|---|---|
| pulso binaural | izquierda en la portadora, derecha portadora + pulso (foco 14 Hz, relaxar 10 Hz, dormir 4 Hz) | `_sinal()` |
| pad | 4 acordes de 3 notas, cada uno fundiéndose en el siguiente (8 a 16 s) | `_sinal()` |
| lluvia | ruido rosa de 20 s que se repite sin empalme, con un leve retraso entre los oídos | `ruido_rosa()` |
| loop sin cortes | los últimos 2 s se funden en el comienzo | `_blocos()` |
| pista larga | graba en bloques de 10 s (1 h: 75 s y ~100 MB de memoria, medido) | `gerar_arquivo()` |
| volumen | normalizado a ~-1 dBFS, nunca distorsiona | `gerar()` |

### Archivos

| Archivo | Qué es |
|---|---|
| `musica/gerar_musica.py` | el generador (Python + numpy, sin samples) |
| `musica/test_gerar_musica.py` | 7 pruebas: estéreo, pulso correcto en cada oído, loop, lluvia, WAV, grabación en bloques, límites |
| `comparacao/` | escenas, prompts, `comparar.sh`, resultados y `RESULTADO.md` |
| `player/` | reproductor de demostración (MP4 y WebM, MP3) |
| `testes/player.mjs` | prueba del reproductor en el navegador |
| `amostras/` | 1 minuto de foco y de relaxar (con lluvia) |
| `guia/` | la guía (PT, `en/`, `es/`) |

## El proceso, de principio a fin

🧠 sesión con Nei · ⚙️ script · 🤖 IA de la persona (Claude Code/Codex)

| # | Paso | Comando / qué sucede | Quién |
|---|---|---|---|
| 1 | Escenas | Codex `image_gen` → `comparacao/cenas/*.png` | 🧠 |
| 2 | Animación | `comparacao/comparar.sh <cena>` (Kling por la suscripción + Agnes) → `RESULTADO.md` | ⚙️ |
| 3 | Música | `musica/gerar_musica.py` + pruebas (6) | ⚙️ |
| 4 | Reproductor | `player/` + `testes/player.mjs` | 🧠 ⚙️ |
| 5 | Guía | PT → `arckhe-traduz` → EN/ES; revisor independiente | 🧠 |
| 6 | Publicar | `git push` (Pages publica la guía y el reproductor) + portal | 🧠 |
| 7 | Videos | explicavideo + reel r7ex en lives3; embed en `#video` | 🧠 ⚙️ |
| 8 | Telegram | tema en ARCKHÉ AI.MUSICAL | 🧠 |

## Roadmap · Playbook · Kit

- **Roadmap**: la guía. · **Playbook**: [PLAYBOOK.es.md](PLAYBOOK.es.md). · **Kit**: `musica/`, `comparacao/`, `player/`, `testes/`.

## Licencia y uso

La música generada es tuya (código propio, sin samples). Las imágenes y los videos generados siguen los términos de cada servicio
(Codex/OpenAI, Kling, Agnes). El pulso binaural es música para la concentración y la relajación, no es un tratamiento médico.

---

Kit gratuito de [ARCKHÉ AI](https://linnoff88-dev.github.io/arckhe-apps-musica-animacao/).
