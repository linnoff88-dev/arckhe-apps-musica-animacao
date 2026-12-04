# PLAYBOOK — apps-musica-animacao: from an empty folder to your app's mood

## 1. What you will build

For each mood in your app (focus, relax, sleep…): a **soundtrack** made with code, looping with no cut, and a 5 s looping
**animated background**, made from an image in Kling or Agnes. At the end, a player that puts the two together.

```
mood ──► musica/gerar_musica.py ──► foco.mp3 (1 min to 2 h, seamless loop)
   │
   └──► image (Codex) ──► Kling or Agnes ──► foco-<tool>.mp4/.webm (5 s, loop)
                                                   │
                         player/index.html ◄───────┘  (background video + music + mood switching)
```

## 2. Before you start

| You need | Tested version |
|---|---|
| Python 3 + numpy | 3.12 / numpy 1.26 |
| ffmpeg | 6.x (mp3, mp4, webm) |
| Kling (optional) | `kling` CLI 0.2.1, logged into your account (`kling login`) |
| Agnes (optional) | `videos-agnes` project with its API key |
| Claude Code or Codex | to build your own mood from the requests |

Cost (29/11/2026): music and player, zero. Kling: 40 credits per 5 s video (v3.0, 1080p). Agnes: US$ 0.
Tested on Linux (Ubuntu). Kling and Agnes use the internet; everything else runs offline.

## 3. The final tree

```
apps-musica-animacao/
├── musica/
│   ├── gerar_musica.py       the generator (moods in CLIMAS at the top)
│   └── test_gerar_musica.py  7 tests
├── comparacao/
│   ├── cenas/<clima>.png     background image (16:9)
│   ├── prompts/<clima>.txt   the motion sentence, in English
│   ├── comparar.sh           animates the same scene in Kling and Agnes and times it
│   ├── resultados/<clima>/{kling,agnes}/loop.mp4 and tempos.log
│   └── RESULTADO.md          the measured comparison
├── player/
│   ├── index.html            player: background video, music, mood and tool switching
│   └── midia/                <clima>-<ferramenta>.mp4 and .webm, <clima>.mp3
└── testes/player.mjs         player test in the browser
```

## 4. Steps

### Step 1 — Get the kit and run the tests · 🧠 you

```bash
git clone https://github.com/linnoff88-dev/arckhe-apps-musica-animacao ~/projetos/meu-clima && cd ~/projetos/meu-clima
python3 -m unittest discover -s musica
```
Check: `Ran 7 tests` and `OK`.

### Step 2 — Generate the soundtrack · ⚙️ script

```bash
python3 musica/gerar_musica.py --listar
python3 musica/gerar_musica.py foco --minutos 1 --saida saida/foco.wav --mp3
```
Check: `ok saida/foco.wav` and `ok saida/foco.mp3`. Listen with headphones: the binaural beat only exists with both ears.
All-day track: `--minutos 60` (measured on 29/11/2026: 75 s, ~100 MB of memory, 635 MB WAV and 72 MB MP3).
The generator writes in 10 s blocks, so memory does not grow with duration.

What defines each mood (`musica/gerar_musica.py`, top):
```python
CLIMAS = {
    "foco":    dict(portadora=200.0, batida=14.0, acordes=[...], pad=8.0,  chuva=0.10),
    "relaxar": dict(portadora=180.0, batida=10.0, acordes=[...], pad=12.0, chuva=0.14),
    "dormir":  dict(portadora=150.0, batida=4.0,  acordes=[...], pad=16.0, chuva=0.18),
}
```
`batida` = difference between the ears (Hz); `pad` = seconds for each chord. New mood: request 3 in `prompts/PEDIDOS.md`.

### Step 3 — The image for each mood · 🤖 Claude Code/Codex

```text
Generate a 16:9 image for the [foco] mood, soft cinematic illustration style, with no text or logo, with a
stable composition (nothing cut off at the edges), and save it to comparacao/cenas/foco.png. Also write
comparacao/prompts/foco.txt: one sentence in English describing what moves (e.g. rain on the window, steam from the cup), ending
with "Static camera, no people, no text."
```
Check: `ls comparacao/cenas comparacao/prompts` shows both files for the mood.

### Step 4 — The image gets motion · ⚙️ script (spends credits: only with your ok)

Kling (subscription), one mood:
```bash
kling account -q                     # créditos antes
kling image_to_video --model kling-video-v3_0 --image comparacao/cenas/foco.png --tailImage comparacao/cenas/foco.png \
  --duration 5 --resolution 1080p --enable_audio false --poll 900 -q "$(cat comparacao/prompts/foco.txt)"
```
Agnes, the same mood:
```bash
cd ~/projetos/videos-agnes && python3 imagem_video.py ~/projetos/meu-clima/comparacao/cenas/foco.png \
  --segundos 5 --loop --saida ~/projetos/meu-clima/comparacao/resultados/foco/agnes --prompt "$(cat ~/projetos/meu-clima/comparacao/prompts/foco.txt)"
```
Both at once, timing them: `bash comparacao/comparar.sh foco`.
Check: `comparacao/resultados/foco/tempos.log` ends with `kling fim ok` and `agnes fim ok`.

Measure the loop seam (1 = perfect):
```bash
f=comparacao/resultados/foco/kling/loop.mp4
ffmpeg -loglevel error -y -i $f -vframes 1 -s 1280x720 /tmp/a.png
ffmpeg -loglevel error -y -sseof -0.1 -i $f -vframes 1 -s 1280x720 /tmp/b.png
ffmpeg -i /tmp/a.png -i /tmp/b.png -lavfi ssim -f null - 2>&1 | grep -o "All:[0-9.]*"
```
Check: Kling gave `All:0.98`; below ~0.9 the seam shows. To hide it, crossfade the end into the beginning:
```bash
ffmpeg -i loop.mp4 -filter_complex "[0]split[a][b];[b]trim=0:0.5,setpts=PTS-STARTPTS[c];[a][c]xfade=transition=fade:duration=0.5:offset=4.5" -an loop-suave.mp4
```
Check: on Agnes (foco), the seam went up from 0.70 to 0.90 with this command (5.0 s duration kept).

### Step 5 — Build the player · ⚙️ script

```bash
mkdir -p player/midia
for c in foco relaxar; do for t in kling agnes; do
  ffmpeg -loglevel error -y -i comparacao/resultados/$c/$t/loop.mp4 -an -vf scale=1280:-2 -c:v libx264 -crf 26 -pix_fmt yuv420p -movflags +faststart player/midia/$c-$t.mp4
  ffmpeg -loglevel error -y -i player/midia/$c-$t.mp4 -c:v libvpx-vp9 -b:v 0 -crf 36 -an player/midia/$c-$t.webm
done; cp saida/$c.mp3 player/midia/; done
python3 -m http.server 18767 --bind 127.0.0.1 &
NODE_PATH=<node_modules com playwright> node testes/player.mjs http://127.0.0.1:18767/player/
```
Check: three `ok` lines (video loads, mood and tool switching, music plays).
Why MP4 **and** WebM: open-source Chromium (without H.264) only plays WebM; the player picks on its own with `canPlayType`.

### Step 6 — Put it in your app · 🤖 Claude Code/Codex

Request 6 in `prompts/PEDIDOS.md`. If the app is a Claude app, follow the [apps-free](https://github.com/linnoff88-dev/arckhe-apps-free) kit
so it opens without internet, on phone and computer.

## 5. Scheduling and monitoring

Nothing runs on its own: the music and videos are generated once and stay as files. Publishing the player: each `git push`
runs `.github/workflows/pages.yml` (`gh run list --limit 3` → `completed success`).

## 6. When things go wrong

| Symptom | Cause | Fix |
|---|---|---|
| Agnes: `HTTP 400 keyframe mode cannot set aspect_ratio` | the API changed on 29/11/2026 | use the updated `imagem_video.py` (it does not send `aspect_ratio` in keyframe mode) |
| Agnes: the video does not return to the image at the end | without `--loop`, only middle clips close on the image | run with `--loop` |
| Kling: "KlingAI 3.0" mark in the corner | the link taken was `url` (watermarked) | use `urlWithoutWatermark` from the response; `comparar.sh` already does this |
| The player shows only the background color | browser without H.264 and the `.webm` is missing | generate both formats (step 5) |
| The track clicks when it repeats | file trimmed by hand after being generated | use the whole track: the generator already blends the end into the beginning |

## 7. Next steps

- New mood (request 3) and long track (request 2).
- Put the player in your personal app with [apps-free](https://github.com/linnoff88-dev/arckhe-apps-free).
- Before depending on a Claude app, see what locks you into it: [claudeapps-armadilha](https://github.com/linnoff88-dev/arckhe-claudeapps-armadilha).
