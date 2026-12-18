# apps-musica-animacao — o clima do seu app

[![O clima do seu app: música por código e animação com Kling ou Agnes](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-apps-musica-animacao/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

Um app de foco, estudo ou relaxamento precisa de trilha e de um fundo que se mexe. Este kit gratuito mostra como fazer
os dois sem banco de músicas pago e sem estúdio: a **música sai de código** (Python: acordes longos, batida binaural e
chuva, em loop sem corte, livre de direitos) e a **animação sai de uma imagem** que ganha movimento no **Kling** ou no
**Agnes**. Os dois foram testados lado a lado, com a mesma imagem e o mesmo pedido, e o resultado está medido. Traz um
player de demonstração, pedidos prontos e o manual da pasta vazia ao clima pronto.

## 📖 Guia de uso

Guia: **https://linnoff88-dev.github.io/arckhe-apps-musica-animacao/guia/** · Player ao vivo: **https://linnoff88-dev.github.io/arckhe-apps-musica-animacao/player/**

## Para começar (sem programar)

Abra o Claude Code ou o Codex numa pasta nova e cole:

```text
Leia o repositório https://github.com/linnoff88-dev/arckhe-apps-musica-animacao (README, PLAYBOOK.md, musica/, comparacao/ e
player/). Quero música e animação para o meu app, nestes climas: [EX.: foco, relaxar]. (1) Gere a trilha de cada clima
com musica/gerar_musica.py (uma prévia de 1 minuto primeiro; a faixa longa só depois do meu ok). (2) Para cada clima,
gere a imagem de fundo (se você não gera imagem, me diga e eu trago uma minha) e escreva a frase de movimento em
inglês, no formato de comparacao/prompts/. (3) Me mostre o custo
de animar com o Kling (créditos da minha assinatura) e com o Agnes, e espere eu escolher. (4) Monte tudo num player como
o player/index.html. Não gaste créditos nem publique nada sem o meu sim.
```

Mais pedidos: [prompts/PEDIDOS.md](prompts/PEDIDOS.md).

## Kling × Agnes, medido em 29/11/2026

| | Kling (v3.0, assinatura) | Agnes (2.5 flash) |
|---|---|---|
| Custo | 40 créditos por vídeo de 5 s | US$ 0 |
| Tempo | ~3 min | ~3 min |
| Resolução | 1080p | 720p |
| Emenda do loop (1 = perfeita) | 0,98 a 0,99 | 0,70 a 0,84 (0,90 com esmaecido) |
| Movimento | sutil (quase parado) | mais vivo |
| Marca d'água | a versão sem marca vem junto na resposta (o kit baixa essa) | não |

Detalhes e método: [comparacao/RESULTADO.md](comparacao/RESULTADO.md).

---

## Instalação técnica

Manual completo: **[PLAYBOOK.md](PLAYBOOK.md)**.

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

### Como a música é feita

| Peça | O que é | Onde |
|---|---|---|
| batida binaural | esquerda na portadora, direita portadora + batida (foco 14 Hz, relaxar 10 Hz, dormir 4 Hz) | `_sinal()` |
| pad | 4 acordes de 3 notas, cada um se fundindo no próximo (8 a 16 s) | `_sinal()` |
| chuva | ruído rosa de 20 s que repete sem emenda, com leve atraso entre os ouvidos | `ruido_rosa()` |
| loop sem corte | os últimos 2 s se fundem no começo | `_blocos()` |
| faixa longa | grava em blocos de 10 s (1 h: 75 s e ~100 MB de memória, medido) | `gerar_arquivo()` |
| volume | normalizado a ~-1 dBFS, nunca distorce | `gerar()` |

### Arquivos

| Arquivo | O que é |
|---|---|
| `musica/gerar_musica.py` | o gerador (Python + numpy, sem samples) |
| `musica/test_gerar_musica.py` | 7 testes: estéreo, batida certa em cada ouvido, loop, chuva, WAV, gravação em blocos, limites |
| `comparacao/` | cenas, prompts, `comparar.sh`, resultados e `RESULTADO.md` |
| `player/` | player de demonstração (MP4 e WebM, MP3) |
| `testes/player.mjs` | teste do player no navegador |
| `amostras/` | 1 minuto de foco e de relaxar (com chuva) |
| `guia/` | o guia (PT, `en/`, `es/`) |

## O processo, do início ao fim

🧠 sessão com o Nei · ⚙️ script · 🤖 IA da pessoa (Claude Code/Codex)

| # | Passo | Comando / o que acontece | Quem |
|---|---|---|---|
| 1 | Cenas | Codex `image_gen` → `comparacao/cenas/*.png` | 🧠 |
| 2 | Animação | `comparacao/comparar.sh <cena>` (Kling pela assinatura + Agnes) → `RESULTADO.md` | ⚙️ |
| 3 | Música | `musica/gerar_musica.py` + testes (6) | ⚙️ |
| 4 | Player | `player/` + `testes/player.mjs` | 🧠 ⚙️ |
| 5 | Guia | PT → `arckhe-traduz` → EN/ES; revisor independente | 🧠 |
| 6 | Publicar | `git push` (Pages publica guia e player) + portal | 🧠 |
| 7 | Vídeos | explicavideo + reel r7ex no lives3; embed no `#video` | 🧠 ⚙️ |
| 8 | Telegram | tópico no ARCKHÉ AI.MUSICAL | 🧠 |

## Roadmap · Playbook · Kit

- **Roadmap**: o guia. · **Playbook**: [PLAYBOOK.md](PLAYBOOK.md). · **Kit**: `musica/`, `comparacao/`, `player/`, `testes/`.

## Licença e uso

A música gerada é sua (código próprio, sem samples). Imagens e vídeos gerados seguem os termos de cada serviço
(Codex/OpenAI, Kling, Agnes). Batida binaural é música para concentração e relaxamento, não é tratamento médico.

---

Kit grátis do [ARCKHÉ AI](https://linnoff88-dev.github.io/arckhe-apps-musica-animacao/guia/).
