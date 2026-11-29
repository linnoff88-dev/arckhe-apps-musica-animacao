#!/usr/bin/env bash
# Kling × Agnes: a MESMA imagem e o MESMO prompt de movimento, loop de 5 s (o vídeo começa e termina na imagem).
# Kling pela assinatura do Nei (CLI `kling`, modelo kling-video-v3_0, primeiro = último quadro);
# Agnes pela skill videos-agnes (imagem_video.py, clipe que começa e termina na imagem). Mede o tempo de cada um.
# Uso: comparar.sh <cena>   (cena = foco | relaxar; imagem em cenas/<cena>.png, prompt em prompts/<cena>.txt)
set -uo pipefail
export PATH="$HOME/.npm-global/bin:$PATH"
C=$(cd "$(dirname "$0")" && pwd); CENA=$1
IMG=$C/cenas/$CENA.png; PROMPT=$(cat "$C/prompts/$CENA.txt"); OUT=$C/resultados/$CENA
mkdir -p "$OUT"/kling "$OUT"/agnes
reg(){ echo "$(date +%s) $*" >> "$OUT/tempos.log"; }

( reg "kling inicio"
  kling image_to_video --model kling-video-v3_0 --image "$IMG" --tailImage "$IMG" --duration 5 --resolution 1080p \
        --enable_audio false --poll 900 -q "$PROMPT" > "$OUT/kling/resposta.json" 2>&1
  # a resposta traz "url" (com marca d'água) e "urlWithoutWatermark": baixa o sem marca
  URL=$(grep -o '"urlWithoutWatermark": *"[^"]*"' "$OUT/kling/resposta.json" | head -1 | sed 's/.*: *"//; s/"$//')
  [ -n "$URL" ] && curl -sL "$URL" -o "$OUT/kling/loop.mp4"
  reg "kling fim $([ -s "$OUT/kling/loop.mp4" ] && echo ok || echo falhou)" ) &

( reg "agnes inicio"
  cd "$HOME/projetos/videos-agnes" && python3 imagem_video.py "$IMG" --segundos 5 --loop --saida "$OUT/agnes" \
        --prompt "$PROMPT" > "$OUT/agnes/log.txt" 2>&1
  M=$(ls -t "$OUT"/agnes/*.mp4 2>/dev/null | head -1); [ -n "$M" ] && cp "$M" "$OUT/agnes/loop.mp4" 2>/dev/null
  reg "agnes fim $([ -s "$OUT/agnes/loop.mp4" ] && echo ok || echo falhou)" ) &
wait
cat "$OUT/tempos.log"
