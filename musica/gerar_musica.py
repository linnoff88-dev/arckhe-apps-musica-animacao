#!/usr/bin/env python3
"""Gera a trilha de um clima (foco, relaxar, dormir) só com código: acordes longos (pad), batida binaural e
chuva opcional. Sem modelo de IA, sem samples, sem internet: a música é sua e livre de direitos.

Uso:
    python3 musica/gerar_musica.py foco --minutos 1 --saida saida/foco.wav [--chuva] [--mp3]
    python3 musica/gerar_musica.py --listar

Batida binaural: o ouvido esquerdo recebe uma frequência e o direito outra, um pouco diferente; a diferença
(ex.: 14 Hz no foco) é o "pulso" que se percebe com fone de ouvido. Música para concentração e relaxamento,
não é tratamento médico.

A saída termina emendando no começo (loop sem corte): o app pode repetir a faixa sem você ouvir a emenda.
"""
import argparse
import os
import subprocess
import sys
import wave

import numpy as np

TAXA = 44100

CLIMAS = {
    #        portadora  batida  acordes (Hz da nota base de cada acorde)            pulso do pad (s)  volume chuva
    "foco":    dict(portadora=200.0, batida=14.0, acordes=[(220.0, 277.18, 329.63), (196.0, 246.94, 293.66),
                                                            (174.61, 220.0, 261.63), (196.0, 246.94, 329.63)], pad=8.0, chuva=0.10),
    "relaxar": dict(portadora=180.0, batida=10.0, acordes=[(174.61, 220.0, 261.63), (164.81, 207.65, 246.94),
                                                            (146.83, 185.0, 220.0), (164.81, 220.0, 261.63)], pad=12.0, chuva=0.14),
    "dormir":  dict(portadora=150.0, batida=4.0,  acordes=[(130.81, 164.81, 196.0), (123.47, 155.56, 185.0),
                                                            (110.0, 138.59, 164.81), (123.47, 164.81, 196.0)], pad=16.0, chuva=0.18),
}


def ruido_rosa(n, rng):
    """Ruído rosa (som de chuva fina) pelo método de Voss simplificado no domínio da frequência."""
    branco = rng.standard_normal(n)
    f = np.fft.rfft(branco)
    k = np.arange(len(f)); k[0] = 1
    rosa = np.fft.irfft(f / np.sqrt(k), n)
    return rosa / (np.max(np.abs(rosa)) + 1e-9)


PERIODO_CHUVA = 20 * TAXA      # a chuva é um trecho de 20 s que se repete sem emenda (a FFT inversa é circular)
BLOCO = 10 * TAXA              # grava em blocos de 10 s: a memória não cresce com a duração


def _sinal(c, i0, n, chuva):
    """Amostras [i0, i0+n) do clima, antes do loop e do ganho. Cada pedaço é calculável sozinho."""
    t = (i0 + np.arange(n)) / TAXA
    esq = 0.18 * np.sin(2 * np.pi * c["portadora"] * t)                       # batida binaural
    dir_ = 0.18 * np.sin(2 * np.pi * (c["portadora"] + c["batida"]) * t)
    pad = np.zeros(n)
    dur, nacordes = c["pad"], len(c["acordes"])
    for i, notas in enumerate(c["acordes"]):
        fase = (t / dur - i) % nacordes
        env = np.where(fase < 2, np.sin(np.pi * fase / 2) ** 2, 0.0)
        for f in notas:
            pad += env * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t + 0.5))
    pad *= 0.06 * (1 + 0.15 * np.sin(2 * np.pi * t / 23.0))                 # respiração lenta do volume
    L, R = esq + pad, dir_ + pad
    if chuva is not None:
        idx = i0 + np.arange(n)
        atraso = int(0.013 * TAXA)                                             # chuva "em volta"
        L = L + chuva[idx % PERIODO_CHUVA] * c["chuva"]
        R = R + chuva[(idx - atraso) % PERIODO_CHUVA] * c["chuva"]
    return np.stack([L, R], axis=1)


def _blocos(clima, segundos, chuva=False, semente=7):
    """Gera a faixa em blocos já com o loop sem corte: os últimos 2 s se fundem no começo."""
    c = CLIMAS[clima]
    total = int(segundos * TAXA)
    cf = min(int(2 * TAXA), total // 4)
    saida = total - cf
    ruido = ruido_rosa(PERIODO_CHUVA, np.random.default_rng(semente)) if chuva else None
    rampa = np.linspace(0, 1, cf)[:, None]
    for i0 in range(0, saida, BLOCO):
        n = min(BLOCO, saida - i0)
        b = _sinal(c, i0, n, ruido)
        if i0 < cf:                                         # começo: mistura com o fim da faixa
            k = min(cf - i0, n)
            cauda = _sinal(c, total - cf + i0, k, ruido)
            b[:k] = b[:k] * rampa[i0:i0 + k] + cauda * (1 - rampa[i0:i0 + k])
        yield b


def gerar(clima, segundos, chuva=False, semente=7):
    """Faixa inteira na memória (para testes e prévias curtas). Para faixa longa, use gerar_arquivo."""
    s = np.concatenate(list(_blocos(clima, segundos, chuva, semente)))
    return s * (0.89 / np.max(np.abs(s)))                    # ~ -1 dBFS, nunca distorce


def gerar_arquivo(caminho, clima, segundos, chuva=False, semente=7):
    """Grava a faixa em WAV bloco a bloco: 1ª passada acha o pico, 2ª grava com o ganho. Memória fixa (~50 MB)."""
    pico = max(np.max(np.abs(b)) for b in _blocos(clima, segundos, chuva, semente))
    ganho = 0.89 / pico
    os.makedirs(os.path.dirname(os.path.abspath(caminho)), exist_ok=True)
    with wave.open(caminho, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(TAXA)
        for b in _blocos(clima, segundos, chuva, semente):
            w.writeframes((b * ganho * 32767).astype("<i2").tobytes())


def salvar_wav(caminho, estereo):
    os.makedirs(os.path.dirname(os.path.abspath(caminho)), exist_ok=True)
    dados = (estereo * 32767).astype("<i2")
    with wave.open(caminho, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(TAXA); w.writeframes(dados.tobytes())


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("clima", nargs="?", choices=sorted(CLIMAS))
    p.add_argument("--minutos", type=float, default=1.0)
    p.add_argument("--saida")
    p.add_argument("--chuva", action="store_true")
    p.add_argument("--mp3", action="store_true", help="também grava .mp3 ao lado (precisa do ffmpeg)")
    p.add_argument("--listar", action="store_true")
    a = p.parse_args(argv)
    if a.listar or not a.clima:
        for k, c in CLIMAS.items():
            print(f"{k:8s} batida {c['batida']:>4} Hz · portadora {c['portadora']} Hz · acorde a cada {c['pad']} s")
        return 0
    if not (0.05 <= a.minutos <= 120):
        print("minutos entre 0,05 e 120", file=sys.stderr); return 2
    saida = a.saida or f"saida/{a.clima}.wav"
    gerar_arquivo(saida, a.clima, a.minutos * 60 + 2, chuva=a.chuva)   # +2 s comidos pelo loop
    print(f"ok {saida}")
    if a.mp3:
        mp3 = os.path.splitext(saida)[0] + ".mp3"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", saida, "-b:a", "160k", mp3], check=True)
        print(f"ok {mp3}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
