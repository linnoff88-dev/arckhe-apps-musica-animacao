# apps-musica-animacao — your app's mood

[![Your app's mood: music from code and animation with Kling or Agnes](guia/assets/banner-en.jpg)](https://inematds.github.io/apps-musica-animacao/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

A focus, study or relaxation app needs a soundtrack and a moving background. This free kit shows how to make both
without a paid music library and without a studio: the **music comes from code** (Python: long chords, binaural beat and
rain, in a seamless loop, royalty-free) and the **animation comes from an image** that is set in motion by **Kling** or
**Agnes**. The two were tested side by side, with the same image and the same request, and the result is measured. It
includes a demo player, ready-made requests and the manual that takes you from an empty folder to a finished mood.

## 📖 User guide

Guide: **https://inematds.github.io/apps-musica-animacao/guia/en/** · Live player: **https://inematds.github.io/apps-musica-animacao/player/**

## Getting started (no coding)

Open Claude Code or Codex in a new folder and paste:

```text
Read the repository https://github.com/inematds/apps-musica-animacao (README, PLAYBOOK.en.md, musica/, comparacao/ and
player/). I want music and animation for my app, in these moods: [E.G.: focus, relax]. (1) Generate the track for each
mood with musica/gerar_musica.py (a 1-minute preview first; the long track only after my ok). (2) For each mood,
generate the background image (if you can't generate images, tell me and I'll bring one of mine) and write the motion
sentence in English, in the format of comparacao/prompts/. (3) Show me the cost
of animating with Kling (credits from my subscription) and with Agnes, and wait for me to choose. (4) Put everything
together in a player like player/index.html. Don't spend credits or publish anything without my yes.
```

More requests: [prompts/PEDIDOS.md](prompts/PEDIDOS.md).

## Kling × Agnes, measured on 2026-11-29

| | Kling (v3.0, subscription) | Agnes (2.5 flash) |
|---|---|---|
| Cost | 40 credits per 5 s video | US$ 0 |
| Time | ~3 min | ~3 min |
| Resolution | 1080p | 720p |
| Loop seam (1 = perfect) | 0.98 to 0.99 | 0.70 to 0.84 (0.90 with crossfade) |
| Motion | subtle (almost still) | livelier |
| Watermark | yes, "KlingAI 3.0" | no |

Details and method: [comparacao/RESULTADO.md](comparacao/RESULTADO.md).

---

## Technical setup

Full manual: **[PLAYBOOK.en.md](PLAYBOOK.en.md)**.

```bash
git clone https://github.com/inematds/apps-musica-animacao && cd apps-musica-animacao
pip install numpy                                           # the generator's only dependency
python3 -m unittest discover -s musica -v                   # 7 tests
python3 musica/gerar_musica.py --listar                     # foco, relaxar, dormir
python3 musica/gerar_musica.py foco --minutos 60 --chuva --mp3 --saida saida/foco.wav

# animation (spends credits/uses an API — only with your ok)
bash comparacao/comparar.sh foco                            # Kling (kling CLI) and Agnes (videos-agnes) side by side

# player
python3 -m http.server 18767 --bind 127.0.0.1 &             # open http://127.0.0.1:18767/player/
NODE_PATH=<node_modules with playwright> node testes/player.mjs http://127.0.0.1:18767/player/
```

### How the music is made

| Part | What it is | Where |
|---|---|---|
| binaural beat | left on the carrier, right on carrier + beat (focus 14 Hz, relax 10 Hz, sleep 4 Hz) | `_sinal()` |
| pad | 4 three-note chords, each one blending into the next (8 to 16 s) | `_sinal()` |
| rain | 20 s of pink noise that repeats seamlessly, with a slight delay between the ears | `ruido_rosa()` |
| seamless loop | the last 2 s blend into the beginning | `_blocos()` |
| long track | written in 10 s blocks (1 h: 75 s and ~100 MB of memory, measured) | `gerar_arquivo()` |
| volume | normalized to ~-1 dBFS, never distorts | `gerar()` |

### Files

| File | What it is |
|---|---|
| `musica/gerar_musica.py` | the generator (Python + numpy, no samples) |
| `musica/test_gerar_musica.py` | 7 tests: stereo, correct beat in each ear, loop, rain, WAV, block writing, limits |
| `comparacao/` | scenes, prompts, `comparar.sh`, results and `RESULTADO.md` |
| `player/` | demo player (MP4 and WebM, MP3) |
| `testes/player.mjs` | browser test of the player |
| `amostras/` | 1 minute of focus and of relax (with rain) |
| `guia/` | the guide (PT, `en/`, `es/`) |

## The process, from start to finish

🧠 session with Nei · ⚙️ script · 🤖 the person's AI (Claude Code/Codex)

| # | Step | Command / what happens | Who |
|---|---|---|---|
| 1 | Scenes | Codex `image_gen` → `comparacao/cenas/*.png` | 🧠 |
| 2 | Animation | `comparacao/comparar.sh <cena>` (Kling via subscription + Agnes) → `RESULTADO.md` | ⚙️ |
| 3 | Music | `musica/gerar_musica.py` + tests (6) | ⚙️ |
| 4 | Player | `player/` + `testes/player.mjs` | 🧠 ⚙️ |
| 5 | Guide | PT → `inema-traduz` → EN/ES; independent reviewer | 🧠 |
| 6 | Publish | `git push` (Pages publishes the guide and player) + portal | 🧠 |
| 7 | Videos | explicavideo + r7ex reel on lives3; embed in `#video` | 🧠 ⚙️ |
| 8 | Telegram | topic in INEMA.MUSICAL | 🧠 |

## Roadmap · Playbook · Kit

- **Roadmap**: the guide. · **Playbook**: [PLAYBOOK.en.md](PLAYBOOK.en.md). · **Kit**: `musica/`, `comparacao/`, `player/`, `testes/`.

## License and use

The generated music is yours (own code, no samples). Generated images and videos follow the terms of each service
(Codex/OpenAI, Kling, Agnes). A binaural beat is music for concentration and relaxation, it is not medical treatment.

---

Free kit from [INEMA.CLUB](https://inema.club).
