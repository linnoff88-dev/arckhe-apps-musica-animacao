# PLAYBOOK — apps-musica-animacao: da pasta vazia ao clima do seu app

## 1. O que você vai construir

Para cada clima do seu app (foco, relaxar, dormir…): uma **trilha** feita por código, em loop sem corte, e um **fundo
animado** de 5 s em loop, feito a partir de uma imagem no Kling ou no Agnes. No fim, um player que junta os dois.

```
clima ──► musica/gerar_musica.py ──► foco.mp3 (1 min a 2 h, loop sem corte)
   │
   └──► imagem (Codex) ──► Kling ou Agnes ──► foco-<ferramenta>.mp4/.webm (5 s, loop)
                                                   │
                         player/index.html ◄───────┘  (vídeo de fundo + música + troca de clima)
```

## 2. Antes de começar

| Precisa | Versão testada |
|---|---|
| Python 3 + numpy | 3.12 / numpy 1.26 |
| ffmpeg | 6.x (mp3, mp4, webm) |
| Kling (opcional) | CLI `kling` 0.2.1, logada na sua conta (`kling login`) |
| Agnes (opcional) | projeto `videos-agnes` com a chave da API dele |
| Claude Code ou Codex | para montar o seu clima pelos pedidos |

Custo (29/11/2026): música e player, zero. Kling: 40 créditos por vídeo de 5 s (v3.0, 1080p). Agnes: US$ 0.
Testado no Linux (Ubuntu). Kling e Agnes usam a internet; o resto roda offline.

## 3. A árvore final

```
apps-musica-animacao/
├── musica/
│   ├── gerar_musica.py       o gerador (climas em CLIMAS no topo)
│   └── test_gerar_musica.py  7 testes
├── comparacao/
│   ├── cenas/<clima>.png     imagem de fundo (16:9)
│   ├── prompts/<clima>.txt   a frase de movimento, em inglês
│   ├── comparar.sh           anima a mesma cena no Kling e no Agnes e mede o tempo
│   ├── resultados/<clima>/{kling,agnes}/loop.mp4 e tempos.log
│   └── RESULTADO.md          a comparação medida
├── player/
│   ├── index.html            player: vídeo de fundo, música, troca de clima e de ferramenta
│   └── midia/                <clima>-<ferramenta>.mp4 e .webm, <clima>.mp3
└── testes/player.mjs         teste do player no navegador
```

## 4. Passos

### Passo 1 — Pegue o kit e rode os testes · 🧠 você

```bash
git clone https://github.com/linnoff88-dev/arckhe-apps-musica-animacao ~/projetos/meu-clima && cd ~/projetos/meu-clima
python3 -m unittest discover -s musica
```
Conferência: `Ran 7 tests` e `OK`.

### Passo 2 — Gere a trilha · ⚙️ script

```bash
python3 musica/gerar_musica.py --listar
python3 musica/gerar_musica.py foco --minutos 1 --saida saida/foco.wav --mp3
```
Conferência: `ok saida/foco.wav` e `ok saida/foco.mp3`. Ouça com fone: a batida binaural só existe com os dois ouvidos.
Faixa do dia todo: `--minutos 60` (medido em 29/11/2026: 75 s, ~100 MB de memória, WAV de 635 MB e MP3 de 72 MB).
O gerador grava em blocos de 10 s, então a memória não cresce com a duração.

O que define cada clima (`musica/gerar_musica.py`, topo):
```python
CLIMAS = {
    "foco":    dict(portadora=200.0, batida=14.0, acordes=[...], pad=8.0,  chuva=0.10),
    "relaxar": dict(portadora=180.0, batida=10.0, acordes=[...], pad=12.0, chuva=0.14),
    "dormir":  dict(portadora=150.0, batida=4.0,  acordes=[...], pad=16.0, chuva=0.18),
}
```
`batida` = diferença entre os ouvidos (Hz); `pad` = segundos de cada acorde. Clima novo: pedido 3 de `prompts/PEDIDOS.md`.

### Passo 3 — A imagem de cada clima · 🤖 Claude Code/Codex

```text
Gere uma imagem 16:9 para o clima [foco], estilo ilustração cinematográfica suave, sem texto nem logotipo, com
composição estável (nada cortado na borda), e salve em comparacao/cenas/foco.png. Escreva também
comparacao/prompts/foco.txt: uma frase em inglês do que se mexe (ex.: chuva no vidro, vapor da xícara), terminando
com "Static camera, no people, no text."
```
Conferência: `ls comparacao/cenas comparacao/prompts` mostra os dois arquivos do clima.

### Passo 4 — A imagem ganha movimento · ⚙️ script (gasta crédito: só com o seu ok)

Kling (assinatura), um clima:
```bash
kling account -q                     # créditos antes
kling image_to_video --model kling-video-v3_0 --image comparacao/cenas/foco.png --tailImage comparacao/cenas/foco.png \
  --duration 5 --resolution 1080p --enable_audio false --poll 900 -q "$(cat comparacao/prompts/foco.txt)"
```
Agnes, o mesmo clima:
```bash
cd ~/projetos/videos-agnes && python3 imagem_video.py ~/projetos/meu-clima/comparacao/cenas/foco.png \
  --segundos 5 --loop --saida ~/projetos/meu-clima/comparacao/resultados/foco/agnes --prompt "$(cat ~/projetos/meu-clima/comparacao/prompts/foco.txt)"
```
Os dois de uma vez, medindo o tempo: `bash comparacao/comparar.sh foco`.
Conferência: `comparacao/resultados/foco/tempos.log` termina com `kling fim ok` e `agnes fim ok`.

Medir a emenda do loop (1 = perfeita):
```bash
f=comparacao/resultados/foco/kling/loop.mp4
ffmpeg -loglevel error -y -i $f -vframes 1 -s 1280x720 /tmp/a.png
ffmpeg -loglevel error -y -sseof -0.1 -i $f -vframes 1 -s 1280x720 /tmp/b.png
ffmpeg -i /tmp/a.png -i /tmp/b.png -lavfi ssim -f null - 2>&1 | grep -o "All:[0-9.]*"
```
Conferência: Kling deu `All:0.98`; abaixo de ~0,9 a emenda aparece. Para disfarçar, cruze o fim com o começo:
```bash
ffmpeg -i loop.mp4 -filter_complex "[0]split[a][b];[b]trim=0:0.5,setpts=PTS-STARTPTS[c];[a][c]xfade=transition=fade:duration=0.5:offset=4.5" -an loop-suave.mp4
```
Conferência: no Agnes (foco), a emenda subiu de 0,70 para 0,90 com este comando (5,0 s de duração mantidos).

### Passo 5 — Monte o player · ⚙️ script

```bash
mkdir -p player/midia
for c in foco relaxar; do for t in kling agnes; do
  ffmpeg -loglevel error -y -i comparacao/resultados/$c/$t/loop.mp4 -an -vf scale=1280:-2 -c:v libx264 -crf 26 -pix_fmt yuv420p -movflags +faststart player/midia/$c-$t.mp4
  ffmpeg -loglevel error -y -i player/midia/$c-$t.mp4 -c:v libvpx-vp9 -b:v 0 -crf 36 -an player/midia/$c-$t.webm
done; cp saida/$c.mp3 player/midia/; done
python3 -m http.server 18767 --bind 127.0.0.1 &
NODE_PATH=<node_modules com playwright> node testes/player.mjs http://127.0.0.1:18767/player/
```
Conferência: três linhas `ok` (vídeo carrega, troca de clima e ferramenta, a música toca).
Por que MP4 **e** WebM: o Chromium aberto (sem H.264) só toca o WebM; o player escolhe sozinho com `canPlayType`.

### Passo 6 — Pôr no seu app · 🤖 Claude Code/Codex

Pedido 6 de `prompts/PEDIDOS.md`. Se o app é do Claude, siga o kit [apps-free](https://github.com/linnoff88-dev/arckhe-apps-free)
para ele abrir sem internet, no celular e no computador.

## 5. Agendamento e monitoramento

Nada roda sozinho: a música e os vídeos são gerados uma vez e ficam como arquivos. Publicação do player: cada `git push`
roda `.github/workflows/pages.yml` (`gh run list --limit 3` → `completed success`).

## 6. Quando der errado

| Sintoma | Causa | Correção |
|---|---|---|
| Agnes: `HTTP 400 keyframe mode cannot set aspect_ratio` | a API mudou em 29/11/2026 | use o `imagem_video.py` atualizado (não manda `aspect_ratio` no keyframe) |
| Agnes: o vídeo não volta à imagem no fim | sem `--loop`, só clipes do meio fecham na imagem | rode com `--loop` |
| Kling: marca "KlingAI 3.0" no canto | o link pego foi o `url` (com marca) | use o `urlWithoutWatermark` da resposta; o `comparar.sh` já faz isso |
| O player mostra só a cor de fundo | navegador sem H.264 e sem o `.webm` | gere os dois formatos (passo 5) |
| A faixa estala ao repetir | arquivo cortado à mão depois de gerado | use a faixa inteira: o gerador já funde o fim no começo |

## 7. Próximos passos

- Clima novo (pedido 3) e faixa longa (pedido 2).
- Ponha o player no app pessoal com o [apps-free](https://github.com/linnoff88-dev/arckhe-apps-free).
- Antes de depender de um app do Claude, veja o que o prende: [claudeapps-armadilha](https://github.com/linnoff88-dev/arckhe-claudeapps-armadilha).
