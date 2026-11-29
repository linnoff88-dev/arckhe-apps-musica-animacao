"""Testes do gerador de música. Rodar: python3 -m unittest discover -s musica -v"""
import os
import sys
import tempfile
import unittest
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import gerar_musica as g  # noqa: E402


def freq_dominante(x, taxa=g.TAXA, faixa=(100, 400)):
    f = np.abs(np.fft.rfft(x * np.hanning(len(x))))
    hz = np.fft.rfftfreq(len(x), 1 / taxa)
    m = (hz > faixa[0]) & (hz < faixa[1])
    return hz[m][np.argmax(f[m])]


class TestMusica(unittest.TestCase):
    def test_estereo_duracao_e_sem_distorcer(self):
        s = g.gerar("foco", 12)
        self.assertEqual(s.shape[1], 2)
        self.assertAlmostEqual(len(s) / g.TAXA, 10, delta=0.05)     # 12 s - 2 s do loop
        self.assertLessEqual(np.max(np.abs(s)), 0.9)

    def test_batida_binaural_e_a_diferenca_entre_os_ouvidos(self):
        for clima in ("foco", "relaxar", "dormir"):
            c = g.CLIMAS[clima]
            s = g.gerar(clima, 22)
            # sem o pad: a portadora domina na faixa estreita em volta dela
            fe = freq_dominante(s[:, 0], faixa=(c["portadora"] - 3, c["portadora"] + 3))
            fd = freq_dominante(s[:, 1], faixa=(c["portadora"] + c["batida"] - 3, c["portadora"] + c["batida"] + 3))
            self.assertAlmostEqual(fd - fe, c["batida"], delta=0.3, msg=clima)

    def test_loop_sem_corte(self):
        s = g.gerar("relaxar", 20)
        salto = np.abs(s[0] - s[-1]).max()
        passo_normal = np.abs(np.diff(s[:2000], axis=0)).max()
        self.assertLess(salto, passo_normal * 4)

    def test_chuva_muda_o_som(self):
        a, b = g.gerar("dormir", 6), g.gerar("dormir", 6, chuva=True)
        self.assertGreater(np.abs(a - b).mean(), 0.001)

    def test_grava_wav_valido(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.wav")
            self.assertEqual(g.main(["foco", "--minutos", "0.1", "--saida", p]), 0)
            with wave.open(p) as w:
                self.assertEqual((w.getnchannels(), w.getframerate()), (2, g.TAXA))

    def test_arquivo_em_blocos_igual_ao_da_memoria(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.wav")
            g.gerar_arquivo(p, "relaxar", 25, chuva=True)       # 25 s: atravessa 3 blocos de 10 s
            with wave.open(p) as w:
                arq = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").reshape(-1, 2) / 32767
        mem = g.gerar("relaxar", 25, chuva=True)
        self.assertEqual(arq.shape, mem.shape)
        self.assertLess(np.abs(arq - mem).max(), 2 / 32767)

    def test_minutos_fora_do_limite(self):
        self.assertEqual(g.main(["foco", "--minutos", "500"]), 2)


if __name__ == "__main__":
    unittest.main()
