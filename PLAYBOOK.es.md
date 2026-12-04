# PLAYBOOK — apps-musica-animacao: de la carpeta vacía al ambiente de tu app

## 1. Lo que vas a construir

Para cada ambiente de tu app (concentración, relajación, sueño…): una **pista** hecha con código, en loop sin cortes, y un **fondo
animado** de 5 s en loop, hecho a partir de una imagen en Kling o en Agnes. Al final, un reproductor que une los dos.

```
clima ──► musica/gerar_musica.py ──► foco.mp3 (1 min a 2 h, loop sem corte)
   │
   └──► imagem (Codex) ──► Kling ou Agnes ──► foco-<ferramenta>.mp4/.webm (5 s, loop)
                                                   │
                         player/index.html ◄───────┘  (vídeo de fundo + música + troca de clima)
```

## 2. Antes de empezar

| Necesitas | Versión probada |
|---|---|
| Python 3 + numpy | 3.12 / numpy 1.26 |
| ffmpeg | 6.x (mp3, mp4, webm) |
| Kling (opcional) | CLI `kling` 0.2.1, con sesión iniciada en tu cuenta (`kling login`) |
| Agnes (opcional) | proyecto `videos-agnes` con su clave de API |
| Claude Code o Codex | para armar tu ambiente a partir de los pedidos |

Costo (29/11/2026): música y reproductor, cero. Kling: 40 créditos por video de 5 s (v3.0, 1080p). Agnes: US$ 0.
Probado en Linux (Ubuntu). Kling y Agnes usan internet; el resto funciona sin conexión.

## 3. El árbol final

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

## 4. Pasos

### Paso 1 — Toma el kit y ejecuta las pruebas · 🧠 tú

```bash
git clone https://github.com/linnoff88-dev/arckhe-apps-musica-animacao ~/projetos/meu-clima && cd ~/projetos/meu-clima
python3 -m unittest discover -s musica
```
Verificación: `Ran 7 tests` y `OK`.

### Paso 2 — Genera la pista · ⚙️ script

```bash
python3 musica/gerar_musica.py --listar
python3 musica/gerar_musica.py foco --minutos 1 --saida saida/foco.wav --mp3
```
Verificación: `ok saida/foco.wav` y `ok saida/foco.mp3`. Escucha con audífonos: el ritmo binaural solo existe con los dos oídos.
Pista para todo el día: `--minutos 60` (medido el 29/11/2026: 75 s, ~100 MB de memoria, WAV de 635 MB y MP3 de 72 MB).
El generador graba en bloques de 10 s, así que la memoria no crece con la duración.

Lo que define cada ambiente (`musica/gerar_musica.py`, al inicio):
```python
CLIMAS = {
    "foco":    dict(portadora=200.0, batida=14.0, acordes=[...], pad=8.0,  chuva=0.10),
    "relaxar": dict(portadora=180.0, batida=10.0, acordes=[...], pad=12.0, chuva=0.14),
    "dormir":  dict(portadora=150.0, batida=4.0,  acordes=[...], pad=16.0, chuva=0.18),
}
```
`batida` = diferencia entre los oídos (Hz); `pad` = segundos de cada acorde. Ambiente nuevo: pedido 3 de `prompts/PEDIDOS.md`.

### Paso 3 — La imagen de cada ambiente · 🤖 Claude Code/Codex

```text
Genera una imagen 16:9 para el ambiente [foco], con estilo de ilustración cinematográfica suave, sin texto ni logotipo, con
composición estable (nada cortado en el borde), y guárdala en comparacao/cenas/foco.png. Escribe también
comparacao/prompts/foco.txt: una frase en inglés sobre lo que se mueve (ej.: lluvia en el vidrio, vapor de la taza), que termine
con "Static camera, no people, no text."
```
Verificación: `ls comparacao/cenas comparacao/prompts` muestra los dos archivos del ambiente.

### Paso 4 — La imagen cobra movimiento · ⚙️ script (gasta créditos: solo con tu visto bueno)

Kling (suscripción), un ambiente:
```bash
kling account -q                     # créditos antes
kling image_to_video --model kling-video-v3_0 --image comparacao/cenas/foco.png --tailImage comparacao/cenas/foco.png \
  --duration 5 --resolution 1080p --enable_audio false --poll 900 -q "$(cat comparacao/prompts/foco.txt)"
```
Agnes, el mismo ambiente:
```bash
cd ~/projetos/videos-agnes && python3 imagem_video.py ~/projetos/meu-clima/comparacao/cenas/foco.png \
  --segundos 5 --loop --saida ~/projetos/meu-clima/comparacao/resultados/foco/agnes --prompt "$(cat ~/projetos/meu-clima/comparacao/prompts/foco.txt)"
```
Los dos a la vez, midiendo el tiempo: `bash comparacao/comparar.sh foco`.
Verificación: `comparacao/resultados/foco/tempos.log` termina con `kling fim ok` y `agnes fim ok`.

Medir el empalme del loop (1 = perfecto):
```bash
f=comparacao/resultados/foco/kling/loop.mp4
ffmpeg -loglevel error -y -i $f -vframes 1 -s 1280x720 /tmp/a.png
ffmpeg -loglevel error -y -sseof -0.1 -i $f -vframes 1 -s 1280x720 /tmp/b.png
ffmpeg -i /tmp/a.png -i /tmp/b.png -lavfi ssim -f null - 2>&1 | grep -o "All:[0-9.]*"
```
Verificación: Kling dio `All:0.98`; por debajo de ~0,9 el empalme se nota. Para disimularlo, funde el final con el comienzo:
```bash
ffmpeg -i loop.mp4 -filter_complex "[0]split[a][b];[b]trim=0:0.5,setpts=PTS-STARTPTS[c];[a][c]xfade=transition=fade:duration=0.5:offset=4.5" -an loop-suave.mp4
```
Verificación: en Agnes (foco), el empalme subió de 0,70 a 0,90 con este comando (se mantuvieron los 5,0 s de duración).

### Paso 5 — Arma el reproductor · ⚙️ script

```bash
mkdir -p player/midia
for c in foco relaxar; do for t in kling agnes; do
  ffmpeg -loglevel error -y -i comparacao/resultados/$c/$t/loop.mp4 -an -vf scale=1280:-2 -c:v libx264 -crf 26 -pix_fmt yuv420p -movflags +faststart player/midia/$c-$t.mp4
  ffmpeg -loglevel error -y -i player/midia/$c-$t.mp4 -c:v libvpx-vp9 -b:v 0 -crf 36 -an player/midia/$c-$t.webm
done; cp saida/$c.mp3 player/midia/; done
python3 -m http.server 18767 --bind 127.0.0.1 &
NODE_PATH=<node_modules com playwright> node testes/player.mjs http://127.0.0.1:18767/player/
```
Verificación: tres líneas `ok` (el video carga, cambian el ambiente y la herramienta, la música suena).
Por qué MP4 **y** WebM: el Chromium abierto (sin H.264) solo reproduce el WebM; el reproductor elige solo con `canPlayType`.

### Paso 6 — Ponlo en tu app · 🤖 Claude Code/Codex

Pedido 6 de `prompts/PEDIDOS.md`. Si la app es de Claude, sigue el kit [apps-free](https://github.com/linnoff88-dev/arckhe-apps-free)
para que abra sin internet, en el celular y en la computadora.

## 5. Programación y monitoreo

Nada se ejecuta solo: la música y los videos se generan una vez y quedan como archivos. Publicación del reproductor: cada `git push`
ejecuta `.github/workflows/pages.yml` (`gh run list --limit 3` → `completed success`).

## 6. Cuando algo falle

| Síntoma | Causa | Corrección |
|---|---|---|
| Agnes: `HTTP 400 keyframe mode cannot set aspect_ratio` | la API cambió el 29/11/2026 | usa el `imagem_video.py` actualizado (no envía `aspect_ratio` en el keyframe) |
| Agnes: el video no vuelve a la imagen al final | sin `--loop`, solo los clips intermedios cierran en la imagen | ejecútalo con `--loop` |
| Kling: marca "KlingAI 3.0" en la esquina | se tomó el enlace `url` (con marca) | usa el `urlWithoutWatermark` de la respuesta; el `comparar.sh` ya lo hace |
| El reproductor muestra solo el color de fondo | navegador sin H.264 y sin el `.webm` | genera los dos formatos (paso 5) |
| La pista hace un chasquido al repetirse | archivo cortado a mano después de generarlo | usa la pista completa: el generador ya funde el final con el comienzo |

## 7. Próximos pasos

- Ambiente nuevo (pedido 3) y pista larga (pedido 2).
- Pon el reproductor en tu app personal con [apps-free](https://github.com/linnoff88-dev/arckhe-apps-free).
- Antes de depender de una app de Claude, mira qué la ata: [claudeapps-armadilha](https://github.com/linnoff88-dev/arckhe-claudeapps-armadilha).
